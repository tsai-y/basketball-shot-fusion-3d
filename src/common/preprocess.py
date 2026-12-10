"""Native 240x320 Section 3.1 preprocessing, Temporal50 sampling, spatial aug, and normalization.

Pipeline order (locked across Exp 5C Swin3D-T and Exp 7A R(2+1)D-18):
  1. Decode native 320x240 BGR frames sequentially via OpenCV FFMPEG.
  2. Select 50 frames:
       - Validation / Inference: deterministic uniform sampling floor(i * (N - 1) / 49).
       - Train: endpoint-preserving stratified Temporal50 (deterministic SHA-256 rejection sampling).
  3. Apply Section 3.1 enhancement at native 320x240 BGR:
       cv2.medianBlur(ksize=3) -> BGR2LAB -> CLAHE on L only (tileGrid=(3,3), clipLimit=0.8) -> LAB2BGR.
  4. Convert BGR -> RGB with ZERO resize and ZERO crop (native 240x320 4:3 geometry preserved).
  5. Train only: clip-consistent horizontal flip (p=0.5) + light brightness/contrast/saturation [0.95, 1.05].
  6. Scale to FP32 [0, 1] and apply architecture-specific normalization ONCE (Swin3D-T or R(2+1)D-18).
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Literal

import cv2
import numpy as np
import torch

from .constants import (
    CHANNELS,
    FRAMES,
    HEIGHT,
    MEAN_R2PLUS1D,
    MEAN_SWIN3D,
    STD_R2PLUS1D,
    STD_SWIN3D,
    WIDTH,
)

PreprocMode = Literal["bypass", "median_only", "clahe_only", "median_clahe"]
ArchName = Literal["swin3d_t", "r2plus1d_18"]

TEMPORAL_VERSION = "endpoint_stratified50_train_v1"
SPATIAL_DRAW_VERSION = "clip_flip_color_light_v1"
GRAY_WEIGHTS = (0.2989, 0.5870, 0.1140)
MEDIAN_KSIZE = 3
CLAHE_TILE_GRID = (3, 3)
CLAHE_CLIP_LIMIT = 0.8


def make_clahe(clip_limit: float = CLAHE_CLIP_LIMIT, tile_grid: tuple[int, int] = CLAHE_TILE_GRID):
    if clip_limit <= 0.0:
        raise ValueError("CLAHE clipLimit must be > 0; use mode='bypass' for unenhanced frames")
    return cv2.createCLAHE(clipLimit=float(clip_limit), tileGridSize=tile_grid)


def apply_section_3_1_bgr_frame(
    bgr: np.ndarray,
    mode: PreprocMode = "median_clahe",
    *,
    clahe=None,
) -> np.ndarray:
    """Apply Section 3.1 preprocessing to one native (240, 320, 3) uint8 BGR frame."""
    if mode not in ("bypass", "median_only", "clahe_only", "median_clahe"):
        raise ValueError(f"Unsupported preprocessing mode: {mode!r}")
    if not (isinstance(bgr, np.ndarray) and bgr.dtype == np.uint8 and bgr.shape == (HEIGHT, WIDTH, 3)):
        raise ValueError(f"Expected uint8 BGR frame shape {(HEIGHT, WIDTH, 3)}, got {getattr(bgr, 'shape', None)}")
    if mode == "bypass":
        return bgr.copy()
    out = bgr
    if mode in ("median_only", "median_clahe"):
        out = cv2.medianBlur(out, MEDIAN_KSIZE)
    if mode in ("clahe_only", "median_clahe"):
        enhancer = make_clahe() if clahe is None else clahe
        lab = cv2.cvtColor(out, cv2.COLOR_BGR2LAB)
        l_ch, a_ch, b_ch = cv2.split(lab)
        l_eq = enhancer.apply(l_ch)
        out = cv2.cvtColor(cv2.merge((l_eq, a_ch, b_ch)), cv2.COLOR_LAB2BGR)
    return out


def uniform_50_indices(num_frames: int) -> tuple[int, ...]:
    """Deterministic uniform 50-frame indices used for validation and inference."""
    if not (isinstance(num_frames, int) and num_frames >= FRAMES):
        raise ValueError(f"Video must have at least {FRAMES} frames, got {num_frames}")
    return tuple((i * (num_frames - 1)) // (FRAMES - 1) for i in range(FRAMES))


def stratified_50_indices(num_frames: int, seed: int, epoch: int, video_id: str) -> tuple[int, ...]:
    """Endpoint-preserving stratified Temporal50 sampling (SHA-256 rejection draw per interior bin)."""
    if not (isinstance(num_frames, int) and num_frames >= FRAMES and isinstance(seed, int) and 0 <= epoch < 30):
        raise ValueError("Invalid Temporal50 arguments")
    result = [0]
    for j in range(48):
        lo = 1 + j * (num_frames - 2) // 48
        hi = 1 + (j + 1) * (num_frames - 2) // 48
        width = hi - lo
        limit = (1 << 256) - ((1 << 256) % width)
        counter = 0
        while True:
            key = json.dumps([TEMPORAL_VERSION, seed, epoch, video_id, j, counter], separators=(",", ":")).encode()
            val = int.from_bytes(hashlib.sha256(key).digest(), "big")
            if val < limit:
                result.append(lo + (val % width))
                break
            counter += 1
    result.append(num_frames - 1)
    return tuple(result)


def spatial_aug_parameters(seed: int, epoch: int, video_id: str) -> dict[str, bool | float]:
    """Deterministic clip-consistent spatial/color augmentation parameters per (seed, epoch, video_id)."""
    def _draw(field: str) -> float:
        raw = json.dumps(
            [SPATIAL_DRAW_VERSION, seed, epoch, video_id, field],
            ensure_ascii=True,
            separators=(",", ":"),
        ).encode()
        return (int.from_bytes(hashlib.sha256(raw).digest()[:8], "big") >> 11) / (2**53)

    return {
        "flip": _draw("flip") < 0.5,
        "brightness": 0.95 + 0.1 * _draw("brightness"),
        "contrast": 0.95 + 0.1 * _draw("contrast"),
        "saturation": 0.95 + 0.1 * _draw("saturation"),
    }


def apply_spatial_aug(rgb: np.ndarray, params: dict[str, bool | float]) -> torch.Tensor:
    """Apply clip-consistent flip + light brightness/contrast/saturation in fixed order; returns [3,50,240,320] in [0,1]."""
    if not (isinstance(rgb, np.ndarray) and rgb.dtype == np.uint8 and rgb.shape == (FRAMES, HEIGHT, WIDTH, 3)):
        raise ValueError(f"Expected (50, 240, 320, 3) uint8 RGB clip, got {getattr(rgb, 'shape', None)}")
    x = torch.from_numpy(np.ascontiguousarray(rgb)).permute(3, 0, 1, 2).float() / 255.0
    if params["flip"]:
        x = x.flip(-1)
    if params["brightness"] != 1.0:
        x = x * float(params["brightness"])
    gray_w = x.new_tensor(GRAY_WEIGHTS)[:, None, None, None]
    if params["contrast"] != 1.0:
        center = x.new_tensor(float((x * gray_w).sum(0).numpy().mean(dtype=np.float64)))
        x = x * float(params["contrast"]) + center * (1.0 - float(params["contrast"]))
    if params["saturation"] != 1.0:
        gray = (x * gray_w).sum(0, keepdim=True)
        x = x * float(params["saturation"]) + gray * (1.0 - float(params["saturation"]))
    return x.clamp(0.0, 1.0).contiguous()


def normalize_float_clip(x: torch.Tensor, arch: ArchName) -> torch.Tensor:
    """Normalize FP32 [3, 50, 240, 320] tensor in [0, 1] using architecture-specific mean/std."""
    if not (isinstance(x, torch.Tensor) and x.dtype == torch.float32 and tuple(x.shape) == (CHANNELS, FRAMES, HEIGHT, WIDTH)):
        raise ValueError(f"Expected FP32 tensor {(CHANNELS, FRAMES, HEIGHT, WIDTH)}, got {getattr(x, 'shape', None)}")
    if arch == "swin3d_t":
        mean, std = MEAN_SWIN3D, STD_SWIN3D
    elif arch == "r2plus1d_18":
        mean, std = MEAN_R2PLUS1D, STD_R2PLUS1D
    else:
        raise ValueError(f"Unsupported arch: {arch!r}")
    mean_t = x.new_tensor(mean)[:, None, None, None]
    std_t = x.new_tensor(std)[:, None, None, None]
    out = ((x - mean_t) / std_t).contiguous()
    if not torch.isfinite(out).all().item():
        raise ValueError("Normalized clip contains non-finite values")
    return out


def normalize_rgb_clip(rgb: np.ndarray, arch: ArchName) -> torch.Tensor:
    """Scale uint8 RGB clip (50, 240, 320, 3) to [0, 1] and normalize once for `arch`."""
    if not (isinstance(rgb, np.ndarray) and rgb.dtype == np.uint8 and rgb.shape == (FRAMES, HEIGHT, WIDTH, 3)):
        raise ValueError(f"Expected (50, 240, 320, 3) uint8 RGB clip, got {getattr(rgb, 'shape', None)}")
    x = torch.from_numpy(np.ascontiguousarray(rgb)).permute(3, 0, 1, 2).float() / 255.0
    return normalize_float_clip(x, arch)


def decode_video_native240x320(
    video_path: str | Path,
    *,
    mode: PreprocMode = "median_clahe",
    indices_fn=None,
) -> tuple[np.ndarray, dict]:
    """Decode video sequentially at native 320x240, select 50 frames, and apply Section 3.1.

    Returns:
      rgb_clip: uint8 numpy array of shape (50, 240, 320, 3)
      meta: frame count, fps, selected indices
    """
    path = Path(video_path)
    if not path.is_file():
        raise FileNotFoundError(f"Video file not found: {path}")
    cap = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG)
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video with OpenCV FFMPEG: {path}")
    clahe = make_clahe() if mode in ("clahe_only", "median_clahe") else None
    try:
        raw_count = float(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        if not (math.isfinite(raw_count) and raw_count >= FRAMES):
            raise ValueError(f"Video has invalid/short frame count ({raw_count}): {path}")
        n = int(round(raw_count))
        indices = list(uniform_50_indices(n) if indices_fn is None else indices_fn(n))
        wanted = set(indices)
        retained = []
        for idx in range(n):
            ok, bgr = cap.read()
            if not ok:
                raise RuntimeError(f"Truncated video stream at frame {idx}/{n}: {path}")
            if bgr.shape != (HEIGHT, WIDTH, 3):
                raise ValueError(f"Expected native (240, 320, 3) frame, got {bgr.shape} in {path}")
            if idx in wanted:
                proc_bgr = apply_section_3_1_bgr_frame(bgr, mode=mode, clahe=clahe)
                retained.append(cv2.cvtColor(proc_bgr, cv2.COLOR_BGR2RGB))
        if len(retained) != FRAMES:
            raise RuntimeError(f"Expected {FRAMES} selected frames, decoded {len(retained)}")
        return np.stack(retained), {"frame_count": n, "fps": fps, "selected_indices": indices, "mode": mode}
    finally:
        cap.release()
