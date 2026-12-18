"""Isolated localhost single-clip recognition prototype v1.1.1 (Offline Demo & Live Inference).

Zero third-party web dependencies (Python stdlib ThreadingHTTPServer + self-contained HTML/CSS/JS).
Strictly restricted to the 1,547 archived validation clips (no test split access, no retraining).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import threading
import time
import traceback
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import torch

from src.common.constants import CLASS_TO_BINARY, CLASSES, MAKE_INDICES
from src.r2plus1d_18.model import build_r2plus1d_18_eight_class
from src.swin3d_plus_r2plus1d.infer import infer_single_video
from src.swin3d_t.model import build_swin3d_t_eight_class

APP_VERSION = "1.1.1"

# Unified fixed-message safe error catalog (never exposes paths, filenames, labels, or raw exceptions)
SAFE_ERROR_CATALOG: dict[str, tuple[int, str]] = {
    "CATALOG_LOAD_FAILED": (
        int(HTTPStatus.INTERNAL_SERVER_ERROR),
        "Unable to load the anonymized validation clip catalog. Please retry.",
    ),
    "VIDEO_UNAVAILABLE": (
        int(HTTPStatus.SERVICE_UNAVAILABLE),
        "Video stream is currently unavailable for this clip. Please retry or select another clip.",
    ),
    "VIDEO_DECODE_FAILED": (
        int(HTTPStatus.INTERNAL_SERVER_ERROR),
        "Unable to decode video frames for inference. Please select another clip.",
    ),
    "CHECKPOINT_UNAVAILABLE": (
        int(HTTPStatus.SERVICE_UNAVAILABLE),
        "Model checkpoints are currently unavailable for live inference.",
    ),
    "CHECKPOINT_VERIFY_FAILED": (
        int(HTTPStatus.INTERNAL_SERVER_ERROR),
        "Model checkpoint integrity verification failed. Live inference halted.",
    ),
    "INFERENCE_FAILED": (
        int(HTTPStatus.INTERNAL_SERVER_ERROR),
        "Inference failed. Please retry or select another clip.",
    ),
    "INFERENCE_TIMEOUT": (
        int(HTTPStatus.GATEWAY_TIMEOUT),
        "Inference request timed out. Please retry.",
    ),
    "INVALID_CLIP_ID": (
        int(HTTPStatus.NOT_FOUND),
        "Requested clip identifier is not in the validation whitelist.",
    ),
    "INVALID_REQUEST": (
        int(HTTPStatus.BAD_REQUEST),
        "Invalid request parameters.",
    ),
}


class DemoAppError(Exception):
    """Internal exception carrying a fixed safe error code for public responses."""

    def __init__(
        self,
        error_code: str,
        status: int | None = None,
        public_message: str | None = None,
        internal_detail: str = "",
    ) -> None:
        super().__init__(internal_detail or error_code)
        default_status, default_msg = SAFE_ERROR_CATALOG.get(
            error_code,
            SAFE_ERROR_CATALOG["INFERENCE_FAILED"],
        )
        self.error_code = error_code if error_code in SAFE_ERROR_CATALOG else "INFERENCE_FAILED"
        self.status = int(status) if status is not None else default_status
        self.public_message = public_message if public_message is not None else default_msg
        self.internal_detail = internal_detail


def build_safe_error_payload(
    error_code: str,
    *,
    clip_id: str | None = None,
    valid_clip_ids: dict[str, Any] | set[str] | None = None,
    message: str | None = None,
) -> dict[str, Any]:
    """Build strictly anonymized public error JSON. Never echoes invalid input or raw exceptions."""
    code = error_code if error_code in SAFE_ERROR_CATALOG else "INFERENCE_FAILED"
    _, default_msg = SAFE_ERROR_CATALOG[code]
    safe_clip_id = (
        clip_id
        if (isinstance(clip_id, str) and valid_clip_ids is not None and clip_id in valid_clip_ids)
        else None
    )
    return {
        "status": "error",
        "error_code": code,
        "clip_id": safe_clip_id,
        "message": message if message is not None else default_msg,
    }


def classify_exception(exc: BaseException, *, context: str = "inference") -> tuple[str, int, str]:
    """Map any internal exception to a fixed (error_code, http_status, safe_message) tuple."""
    if isinstance(exc, DemoAppError):
        return exc.error_code, exc.status, exc.public_message

    if context == "catalog":
        status, msg = SAFE_ERROR_CATALOG["CATALOG_LOAD_FAILED"]
        return "CATALOG_LOAD_FAILED", status, msg

    if context == "request":
        status, msg = SAFE_ERROR_CATALOG["INVALID_REQUEST"]
        return "INVALID_REQUEST", status, msg

    if isinstance(exc, KeyError):
        status, msg = SAFE_ERROR_CATALOG["INVALID_CLIP_ID"]
        return "INVALID_CLIP_ID", status, msg

    if isinstance(exc, PermissionError):
        return (
            "INVALID_REQUEST",
            int(HTTPStatus.BAD_REQUEST),
            "Live inference is disabled in offline-only mode.",
        )

    if isinstance(exc, TimeoutError):
        status, msg = SAFE_ERROR_CATALOG["INFERENCE_TIMEOUT"]
        return "INFERENCE_TIMEOUT", status, msg

    if isinstance(exc, (json.JSONDecodeError, UnicodeDecodeError)):
        status, msg = SAFE_ERROR_CATALOG["INVALID_REQUEST"]
        return "INVALID_REQUEST", status, msg

    # Internal classification only — raw exception text is never returned to clients.
    low = f"{type(exc).__name__}: {exc}".lower()

    if "checkpoint" in low or "ckpt" in low or "sha-256" in low or "sha256" in low:
        if isinstance(exc, FileNotFoundError) or "not found" in low or "missing" in low or "no such file" in low:
            status, msg = SAFE_ERROR_CATALOG["CHECKPOINT_UNAVAILABLE"]
            return "CHECKPOINT_UNAVAILABLE", status, msg
        status, msg = SAFE_ERROR_CATALOG["CHECKPOINT_VERIFY_FAILED"]
        return "CHECKPOINT_VERIFY_FAILED", status, msg

    if isinstance(exc, FileNotFoundError) or "no such file" in low:
        if context in {"video", "inference"}:
            status, msg = SAFE_ERROR_CATALOG["VIDEO_UNAVAILABLE"]
            return "VIDEO_UNAVAILABLE", status, msg

    if any(
        tok in low
        for tok in (
            "failed to open video",
            "decodable frame",
            "no frame",
            "insufficient frame",
            "frame count",
            "frame shape",
            "unexpected shape",
            "video dimensions",
            "video size",
            "resolution",
            "decode",
            "cv2",
            "opencv",
        )
    ):
        status, msg = SAFE_ERROR_CATALOG["VIDEO_DECODE_FAILED"]
        return "VIDEO_DECODE_FAILED", status, msg

    cuda_oom_cls = getattr(getattr(torch, "cuda", None), "OutOfMemoryError", None)
    if (cuda_oom_cls is not None and isinstance(exc, cuda_oom_cls)) or "out of memory" in low:
        return (
            "INFERENCE_FAILED",
            int(HTTPStatus.SERVICE_UNAVAILABLE),
            "Inference failed due to device memory limits. Please retry or switch to Offline Demo.",
        )

    if context == "video":
        status, msg = SAFE_ERROR_CATALOG["VIDEO_UNAVAILABLE"]
        return "VIDEO_UNAVAILABLE", status, msg

    status, msg = SAFE_ERROR_CATALOG["INFERENCE_FAILED"]
    return "INFERENCE_FAILED", status, msg

# Locked s24 artifact paths & SHA-256 digests (from original locked research outputs)
DEFAULT_VIDEO_ROOT = Path("/home/tsai/projects/basketball/archive/Basketball_51 dataset")
DEFAULT_SWIN_LOGITS = Path(
    "/home/tsai/projects/basketball/outputs/01_current/"
    "swin3d_t_eight_class_preproc31_exp5c_native240x320_ls005_seed20261024_val_diagnostic_20261206_v1/"
    "per_clip_logits.jsonl"
)
DEFAULT_CNN_LOGITS = Path(
    "/home/tsai/projects/basketball/outputs/01_current/"
    "r2plus1d_18_eight_class_preproc31_exp7a_native240x320_ls005_seed20261024_val_diagnostic_20261209_v1/"
    "per_clip_logits.jsonl"
)
DEFAULT_SWIN_CKPT = Path(
    "/home/tsai/projects/basketball/outputs/01_current/"
    "swin3d_t_eight_class_preproc31_exp5c_native240x320_ls005_seed20261024_labelrev1_v1/last.pt"
)
DEFAULT_CNN_CKPT = Path(
    "/home/tsai/projects/basketball/outputs/01_current/"
    "r2plus1d_18_eight_class_preproc31_exp7a_native240x320_ls005_seed20261024_labelrev1_v1/last.pt"
)

EXPECTED_SWIN_LOGITS_SHA256 = "06baa7df7094c7f040c584c4de2ad64d062ff951a1301fd5ef84596400e4c498"
EXPECTED_CNN_LOGITS_SHA256 = "4bffa465a32236cd5f960cd6e40acb7e80b6847b47a739dd7e69a98cf2ac27b2"
EXPECTED_SWIN_CKPT_SHA256 = "efa4384979a7fbc99e2474e27c6e76e0feec7c50f08fa5acf38b7971692541bd"
EXPECTED_CNN_CKPT_SHA256 = "dea1cde796401259efe12f745a96d1b52398a7692194e6f84594af7b436a0dbc"
EXPECTED_VAL_COUNT = 1547

CLASS_META: dict[str, dict[str, str]] = {
    "2p0": {"shot_type": "Other Two-Pointer (2p)", "outcome": "Miss", "short": "Other 2pt Miss"},
    "2p1": {"shot_type": "Other Two-Pointer (2p)", "outcome": "Make", "short": "Other 2pt Make"},
    "3p0": {"shot_type": "Three-Pointer (3p)", "outcome": "Miss", "short": "Missed Three"},
    "3p1": {"shot_type": "Three-Pointer (3p)", "outcome": "Make", "short": "Made Three"},
    "ft0": {"shot_type": "Free Throw (ft)", "outcome": "Miss", "short": "Missed Free Throw"},
    "ft1": {"shot_type": "Free Throw (ft)", "outcome": "Make", "short": "Made Free Throw"},
    "mp0": {"shot_type": "Mid-Range Shot (mp)", "outcome": "Miss", "short": "Mid-Range Miss"},
    "mp1": {"shot_type": "Mid-Range Shot (mp)", "outcome": "Make", "short": "Made Mid-Range"},
}

# Curated neutral preset keys (order only; labels never leak before Reveal Ground Truth)
CURATED_PRESET_VIDEOS: list[tuple[str, str]] = [
    ("Case 01", "3p0/3p0_v113_000359_x264.mp4"),  # Representative missed three (correct)
    ("Case 02", "mp1/mp1_v165_004917_x264.mp4"),  # P22 / B3 dual-wrong rescue case (correct)
    ("Case 03", "mp0/mp0_v113_000315_x264.mp4"),  # v113 mp0 -> 2p0 error case
    ("Case 04", "3p0/3p0_v113_003752_x264.mp4"),  # 3p0 -> 3p1 disagreement error case
    ("Case 05", "ft1/ft1_v113_000500_x264.mp4"),  # Free throw make (correct)
    ("Case 06", "2p1/2p1_v123_001501_x264.mp4"),  # Other two-pointer make (correct)
]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _softmax(logits: list[float]) -> list[float]:
    m = max(logits)
    ex = [math.exp(v - m) for v in logits]
    s = sum(ex)
    return [v / s for v in ex]


def _summarize_probs(probs: list[float]) -> dict[str, Any]:
    pred_id = max(range(len(CLASSES)), key=lambda i: probs[i])
    pred_cls = CLASSES[pred_id]
    meta = CLASS_META[pred_cls]
    prob_make_sum = float(sum(probs[i] for i in MAKE_INDICES))
    pred_binary = "Make" if CLASS_TO_BINARY[pred_id] == 1 else "Miss"
    prob_sum_binary = "Make" if prob_make_sum >= 0.5 else "Miss"
    return {
        "pred_class_id": pred_id,
        "pred_class": pred_cls,
        "pred_shot_type": meta["shot_type"],
        "pred_outcome": meta["outcome"],
        "pred_short_label": meta["short"],
        "pred_binary": pred_binary,
        "top_class_prob": round(float(probs[pred_id]), 6),
        "prob_make_sum": round(prob_make_sum, 6),
        "argmax_vs_probsum_conflict": (pred_binary != prob_sum_binary),
        "probs": {CLASSES[i]: round(float(probs[i]), 6) for i in range(len(CLASSES))},
    }


def _reformat_infer_branch(branch: dict[str, Any]) -> dict[str, Any]:
    probs = [float(branch["probs"][c]) for c in CLASSES]
    return _summarize_probs(probs)


class ValidationDemoStore:
    """Thread-safe validation whitelist catalog + lazy single-load live inference engine."""

    def __init__(
        self,
        *,
        video_root: Path,
        swin_logits_path: Path,
        cnn_logits_path: Path,
        swin_ckpt_path: Path,
        cnn_ckpt_path: Path,
        offline_only: bool = False,
        force_cpu: bool = False,
        verify_hashes: bool = True,
    ) -> None:
        self.video_root = video_root
        self.swin_logits_path = swin_logits_path
        self.cnn_logits_path = cnn_logits_path
        self.swin_ckpt_path = swin_ckpt_path
        self.cnn_ckpt_path = cnn_ckpt_path
        self.offline_only = offline_only
        self.force_cpu = force_cpu
        self.verify_hashes = verify_hashes

        if verify_hashes:
            sw_sha = _sha256_file(swin_logits_path)
            cn_sha = _sha256_file(cnn_logits_path)
            if sw_sha != EXPECTED_SWIN_LOGITS_SHA256:
                raise RuntimeError(f"Swin validation logits SHA-256 mismatch: {sw_sha}")
            if cn_sha != EXPECTED_CNN_LOGITS_SHA256:
                raise RuntimeError(f"CNN validation logits SHA-256 mismatch: {cn_sha}")

        sw_rows = {
            r["video_id"]: r
            for r in (json.loads(l) for l in swin_logits_path.read_text(encoding="utf-8").splitlines() if l.strip())
        }
        cn_rows = {
            r["video_id"]: r
            for r in (json.loads(l) for l in cnn_logits_path.read_text(encoding="utf-8").splitlines() if l.strip())
        }
        if set(sw_rows.keys()) != set(cn_rows.keys()) or len(sw_rows) != EXPECTED_VAL_COUNT:
            raise RuntimeError(f"Validation logits alignment failed: swin={len(sw_rows)}, cnn={len(cn_rows)}")

        # Assign opaque CLIP-0001..CLIP-1547 IDs sorted by salted SHA-256 so index order never leaks class/source
        ordered_vids = sorted(
            sw_rows.keys(),
            key=lambda vid: hashlib.sha256(f"val-anon-v1:{vid}".encode("utf-8")).hexdigest(),
        )

        self.by_clip_id: dict[str, dict[str, Any]] = {}
        self.vid_to_clip_id: dict[str, str] = {}
        self.catalog_public: list[dict[str, Any]] = []

        for idx, vid in enumerate(ordered_vids, 1):
            r_sw = sw_rows[vid]
            r_cn = cn_rows[vid]
            if r_sw["true_class"] != r_cn["true_class"] or r_sw["source_group"] != r_cn["source_group"]:
                raise RuntimeError(f"Metadata mismatch for {vid}")

            clip_path = (video_root / vid).resolve()
            if not clip_path.is_file():
                raise FileNotFoundError(f"Whitelisted validation video missing: {clip_path}")

            clip_id = f"CLIP-{idx:04d}"
            p_sw = _softmax(r_sw["logits"])
            p_cn = _softmax(r_cn["logits"])
            p_het = [0.5 * (a + b) for a, b in zip(p_sw, p_cn)]

            self.vid_to_clip_id[vid] = clip_id
            self.by_clip_id[clip_id] = {
                "clip_id": clip_id,
                "video_id": vid,
                "video_path": clip_path,
                "source_group": r_sw["source_group"],
                "true_class": r_sw["true_class"],
                "true_class_id": int(r_sw["true_class_id"]),
                "true_binary": "Make" if int(r_sw["true_binary"]) == 1 else "Miss",
                "offline_prediction": {
                    "swin3d_t": _summarize_probs(p_sw),
                    "r2plus1d_18": _summarize_probs(p_cn),
                    "fusion_50_50": _summarize_probs(p_het),
                },
            }

        self.presets_public: list[dict[str, str]] = []
        preset_map: dict[str, str] = {}
        for label, vid in CURATED_PRESET_VIDEOS:
            if vid in self.vid_to_clip_id:
                cid = self.vid_to_clip_id[vid]
                preset_map[cid] = label
                self.presets_public.append({"preset": label, "clip_id": cid})

        for idx in range(1, len(ordered_vids) + 1):
            cid = f"CLIP-{idx:04d}"
            self.catalog_public.append({"clip_id": cid, "preset": preset_map.get(cid, "")})

        # Lazy single-instance model cache + serialization lock for live inference
        self._live_lock = threading.Lock()
        self._models_loaded = False
        self._model_load_count = 0
        self._one_time_load_seconds: float | None = None
        self._swin_model: torch.nn.Module | None = None
        self._cnn_model: torch.nn.Module | None = None
        self._device: torch.device | None = None
        self._ckpt_meta: dict[str, str] = {}
        self._live_runs: list[dict[str, Any]] = []

    def get_public_catalog(self) -> dict[str, Any]:
        return {
            "app_version": APP_VERSION,
            "total_clips": len(self.catalog_public),
            "default_clip_id": self.presets_public[0]["clip_id"] if self.presets_public else "CLIP-0001",
            "live_inference_enabled": not self.offline_only,
            "presets": self.presets_public,
            "clips": self.catalog_public,
        }

    def get_video_path(self, clip_id: str) -> Path | None:
        rec = self.by_clip_id.get(clip_id)
        return rec["video_path"] if rec else None

    def get_offline_prediction(self, clip_id: str) -> dict[str, Any]:
        rec = self.by_clip_id.get(clip_id)
        if rec is None:
            raise KeyError(f"Unknown clip_id: {clip_id}")
        return {
            "clip_id": clip_id,
            "mode": "offline_demo",
            "mode_label": "Offline Demo (Saved Validation Predictions)",
            "model_run": "Exp 5C Swin3D-T s24 + Exp 7A R(2+1)D-18 s24 (best_model)",
            "notice": "Saved Prediction: displaying archived s24 validation outputs. No live inference performed.",
            "live_inference_performed": False,
            "runtime_status": "Saved Prediction",
            "device": None,
            "inference_seconds": None,
            "one_time_model_load_seconds": None,
            "models": rec["offline_prediction"],
        }

    def _ensure_models_loaded(self) -> float:
        if self._models_loaded:
            return 0.0
        t0 = time.perf_counter()
        if not self.swin_ckpt_path.is_file() or not self.cnn_ckpt_path.is_file():
            raise DemoAppError(
                "CHECKPOINT_UNAVAILABLE",
                HTTPStatus.SERVICE_UNAVAILABLE,
                internal_detail="Trained s24 checkpoint files not found for Live Inference.",
            )
        if self.verify_hashes:
            sw_sha = _sha256_file(self.swin_ckpt_path)
            cn_sha = _sha256_file(self.cnn_ckpt_path)
            if sw_sha != EXPECTED_SWIN_CKPT_SHA256:
                raise DemoAppError(
                    "CHECKPOINT_VERIFY_FAILED",
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                    internal_detail=f"Swin s24 checkpoint SHA-256 mismatch: {sw_sha}",
                )
            if cn_sha != EXPECTED_CNN_CKPT_SHA256:
                raise DemoAppError(
                    "CHECKPOINT_VERIFY_FAILED",
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                    internal_detail=f"CNN s24 checkpoint SHA-256 mismatch: {cn_sha}",
                )

        os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
        torch.use_deterministic_algorithms(True)

        device = torch.device("cuda" if torch.cuda.is_available() and not self.force_cpu else "cpu")
        if device.type == "cuda":
            torch.cuda.reset_peak_memory_stats()

        swin_model, _ = build_swin3d_t_eight_class(checkpoint_path=self.swin_ckpt_path)
        cnn_model, _ = build_r2plus1d_18_eight_class(checkpoint_path=self.cnn_ckpt_path)
        swin_model.to(device).eval()
        cnn_model.to(device).eval()

        elapsed = round(time.perf_counter() - t0, 3)
        self._swin_model = swin_model
        self._cnn_model = cnn_model
        self._device = device
        self._model_load_count += 1
        self._one_time_load_seconds = elapsed
        self._ckpt_meta = {
            "swin_sha256_prefix": EXPECTED_SWIN_CKPT_SHA256[:12],
            "cnn_sha256_prefix": EXPECTED_CNN_CKPT_SHA256[:12],
            "device_name": torch.cuda.get_device_name(0) if device.type == "cuda" else "CPU (FP32)",
        }
        self._models_loaded = True
        return elapsed

    def run_live_inference(self, clip_id: str) -> dict[str, Any]:
        if self.offline_only:
            raise DemoAppError(
                "INVALID_REQUEST",
                HTTPStatus.BAD_REQUEST,
                public_message="Live inference is disabled in offline-only mode.",
                internal_detail="Server started with --offline-only.",
            )
        rec = self.by_clip_id.get(clip_id)
        if rec is None:
            raise DemoAppError("INVALID_CLIP_ID", HTTPStatus.NOT_FOUND, internal_detail="Unknown clip_id")
        if not rec["video_path"].is_file():
            raise DemoAppError(
                "VIDEO_UNAVAILABLE",
                HTTPStatus.SERVICE_UNAVAILABLE,
                internal_detail=f"Video file missing for {clip_id}",
            )

        with self._live_lock:
            call_load_sec = self._ensure_models_loaded()
            assert self._swin_model is not None and self._cnn_model is not None and self._device is not None
            if self._device.type == "cuda":
                torch.cuda.synchronize()
            t_inf0 = time.perf_counter()
            raw = infer_single_video(rec["video_path"], self._swin_model, self._cnn_model, self._device)
            if self._device.type == "cuda":
                torch.cuda.synchronize()
            t_inf1 = time.perf_counter()

            live_models = {
                "swin3d_t": _reformat_infer_branch(raw["swin3d_t"]),
                "r2plus1d_18": _reformat_infer_branch(raw["r2plus1d_18"]),
                "fusion_50_50": _reformat_infer_branch(raw["fusion_50_50"]),
            }
            inf_sec = round(t_inf1 - t_inf0, 3)

            # Record sanitized runtime telemetry for bounded verification (no filenames or labels)
            off_models = rec["offline_prediction"]
            max_diffs: dict[str, float] = {}
            agrees: dict[str, bool] = {}
            for b in ("swin3d_t", "r2plus1d_18", "fusion_50_50"):
                max_diffs[b] = round(
                    max(abs(live_models[b]["probs"][c] - off_models[b]["probs"][c]) for c in CLASSES), 8
                )
                agrees[b] = live_models[b]["pred_class"] == off_models[b]["pred_class"]

            self._live_runs.append(
                {
                    "run_index": len(self._live_runs) + 1,
                    "clip_id": clip_id,
                    "inference_seconds": inf_sec,
                    "call_load_seconds": call_load_sec,
                    "argmax_matches_archived": agrees,
                    "max_abs_prob_diff_vs_archived": max_diffs,
                }
            )

        # Strictly sanitized payload: never includes video_path, filename, source_group, or ground truth
        return {
            "clip_id": clip_id,
            "mode": "live_inference",
            "mode_label": "Live Inference (Swin3D-T + R(2+1)D-18)",
            "model_run": "Exp 5C Swin3D-T s24 + Exp 7A R(2+1)D-18 s24 (best_model, FP32 eval)",
            "notice": "Live Inference: executed real 50-frame native 240x320 Median3+CLAHE FP32 forward pass.",
            "live_inference_performed": True,
            "runtime_status": f"{inf_sec:.3f} s (live)",
            "device": self._ckpt_meta.get("device_name", str(self._device)),
            "checkpoint_verified": True,
            "checkpoint_sha256_prefix": {
                "swin3d_t": self._ckpt_meta.get("swin_sha256_prefix", ""),
                "r2plus1d_18": self._ckpt_meta.get("cnn_sha256_prefix", ""),
            },
            "inference_seconds": inf_sec,
            "one_time_model_load_seconds": self._one_time_load_seconds,
            "model_load_count": self._model_load_count,
            "frame_meta": {
                "frames_sampled": raw["video_meta"].get("sampled_frames", 50),
                "height": raw["video_meta"].get("height", 240),
                "width": raw["video_meta"].get("width", 320),
            },
            "models": live_models,
        }

    def get_sanitized_telemetry(self) -> dict[str, Any]:
        """Read-only runtime telemetry (zero filenames, zero ground truth)."""
        vram = None
        if self._device is not None and self._device.type == "cuda":
            vram = {
                "allocated": round(torch.cuda.max_memory_allocated() / (1024**3), 4),
                "reserved": round(torch.cuda.max_memory_reserved() / (1024**3), 4),
            }
        return {
            "app_version": APP_VERSION,
            "models_loaded": self._models_loaded,
            "model_load_count": self._model_load_count,
            "one_time_model_load_seconds": self._one_time_load_seconds,
            "device": self._ckpt_meta.get("device_name") if self._models_loaded else None,
            "gpu_peak_memory_gib": vram,
            "live_run_count": len(self._live_runs),
            "live_runs": list(self._live_runs),
        }

    def reveal_ground_truth(self, clip_id: str) -> dict[str, Any]:
        rec = self.by_clip_id.get(clip_id)
        if rec is None:
            raise KeyError(f"Unknown clip_id: {clip_id}")
        tc = rec["true_class"]
        meta = CLASS_META[tc]
        return {
            "clip_id": clip_id,
            "original_filename": Path(rec["video_id"]).name,
            "source_group": rec["source_group"],
            "true_class": tc,
            "true_shot_type": meta["shot_type"],
            "true_outcome": meta["outcome"],
            "true_short_label": meta["short"],
            "true_binary": rec["true_binary"],
        }


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Basketball Shot Recognition</title>
<style>
  :root {
    --navy: #142030;
    --teal: #26657C;
    --teal-bg: #EAF2F6;
    --orange: #D9621E;
    --orange-bg: #FDF1E8;
    --green: #008958;
    --green-dark: #145A3A;
    --green-bg: #EAF6F0;
    --red: #DC2626;
    --red-dark: #991B1B;
    --red-bg: #FEF2F2;
    --slate-bg: #F5F7F9;
    --white: #FFFFFF;
    --border: #D5DFE8;
    --text: #142030;
    --muted: #526578;
    --sans: "DejaVu Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
    --mono: "DejaVu Sans Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    background: var(--slate-bg);
    color: var(--text);
    font-family: var(--sans);
    line-height: 1.35;
    overflow-x: hidden;
  }

  /* Compact single-line header */
  .topbar {
    background: var(--navy);
    color: var(--white);
    padding: 9px 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    border-bottom: 3px solid var(--orange);
  }
  .brand {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }
  .brand-kicker {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: #F9B283;
    text-transform: uppercase;
    white-space: nowrap;
  }
  .brand-title {
    font-size: 20px;
    font-weight: 700;
    white-space: nowrap;
    margin-top: 1px;
  }
  .topbar-right {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
  }
  .mode-banner {
    font-size: 11.5px;
    font-weight: 700;
    padding: 5px 11px;
    border-radius: 999px;
    letter-spacing: 0.03em;
    border: 1px solid transparent;
    white-space: nowrap;
  }
  .mode-banner.offline {
    background: #24394F;
    color: #BFE3F2;
    border-color: #4D88A3;
  }
  .mode-banner.live {
    background: #103F2E;
    color: #86EFAC;
    border-color: var(--green);
  }
  .mode-switch {
    display: inline-flex;
    background: #0D1622;
    border-radius: 7px;
    padding: 3px;
    border: 1px solid #2D4057;
  }
  .mode-switch button {
    border: none;
    background: transparent;
    color: #B6C6D6;
    font-family: var(--sans);
    font-size: 12px;
    font-weight: 700;
    padding: 5px 11px;
    border-radius: 5px;
    cursor: pointer;
    white-space: nowrap;
  }
  .mode-switch button.active {
    background: var(--teal);
    color: var(--white);
  }
  .mode-switch button.active.live-btn {
    background: var(--green);
  }
  .mode-switch button:disabled {
    opacity: 0.45;
    cursor: not-allowed;
  }

  /* Responsive 16:9 container */
  .container {
    max-width: 1480px;
    margin: 10px auto 12px;
    padding: 0 18px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .top-grid {
    display: grid;
    grid-template-columns: 1fr 1.05fr;
    gap: 12px;
    align-items: stretch;
  }
  .card {
    background: var(--white);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 11px 14px;
    box-shadow: 0 1px 2px rgba(20, 32, 48, 0.05);
    min-width: 0;
  }
  .card-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 8px;
    flex-wrap: nowrap;
  }
  .card-head-text { min-width: 0; }
  .card-eyebrow {
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: var(--orange);
    text-transform: uppercase;
    white-space: nowrap;
  }
  .card-title {
    font-size: 15px;
    font-weight: 700;
    color: var(--navy);
    white-space: nowrap;
  }

  /* Controls */
  .preset-row {
    display: flex;
    align-items: center;
    gap: 5px;
    flex-wrap: wrap;
    margin-bottom: 7px;
  }
  .preset-btn {
    border: 1px solid var(--border);
    background: var(--slate-bg);
    color: var(--navy);
    font-family: var(--sans);
    font-size: 12px;
    font-weight: 700;
    padding: 4px 9px;
    border-radius: 5px;
    cursor: pointer;
    white-space: nowrap;
  }
  .preset-btn:hover:not(:disabled) { background: var(--teal-bg); border-color: var(--teal); }
  .preset-btn.active { background: var(--navy); color: var(--white); border-color: var(--navy); }
  .preset-btn:disabled { opacity: 0.45; cursor: not-allowed; }

  .selector-row {
    display: flex;
    gap: 6px;
    align-items: center;
    margin-bottom: 8px;
  }
  select {
    flex: 1;
    min-width: 0;
    padding: 5px 8px;
    border: 1px solid var(--border);
    border-radius: 6px;
    font-family: var(--mono);
    font-size: 12.5px;
    background: var(--white);
    color: var(--navy);
  }
  select:disabled { opacity: 0.55; cursor: not-allowed; }
  .btn {
    border: 1px solid var(--border);
    background: var(--white);
    color: var(--navy);
    font-family: var(--sans);
    font-size: 12px;
    font-weight: 700;
    padding: 5px 11px;
    border-radius: 6px;
    cursor: pointer;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .btn:hover:not(:disabled) { background: var(--teal-bg); border-color: var(--teal); }
  .btn.primary { background: var(--teal); color: var(--white); border-color: var(--teal); }
  .btn.primary:hover:not(:disabled) { background: #1E5266; }
  .btn.live-run { background: var(--green); color: var(--white); border-color: var(--green); }
  .btn.live-run:hover:not(:disabled) { background: #006E46; }
  .btn.orange { background: var(--orange); color: var(--white); border-color: var(--orange); }
  .btn.orange:hover:not(:disabled) { background: #B84F14; }
  .btn.danger { background: var(--red); color: var(--white); border-color: var(--red); }
  .btn.danger:hover:not(:disabled) { background: var(--red-dark); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; }

  /* Native 4:3 video container scaled cleanly across 1366x768, 1440x810, 1920x1080 */
  .video-shell {
    background: #0B111A;
    border-radius: 7px;
    height: 248px;
    aspect-ratio: 4 / 3;
    max-width: 100%;
    margin: 0 auto;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid #1E2D3D;
    position: relative;
  }
  video {
    width: 100%;
    height: 100%;
    object-fit: contain;
    background: #0B111A;
  }
  .video-error-box {
    display: none;
    margin-top: 7px;
    padding: 7px 10px;
    border-radius: 6px;
    background: var(--red-bg);
    border: 1px solid var(--red);
    color: var(--red-dark);
    font-size: 12px;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .video-actions {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 8px;
    gap: 8px;
    flex-wrap: nowrap;
  }
  .video-actions-left { display: flex; gap: 6px; }
  .clip-tag {
    font-family: var(--mono);
    font-size: 11.5px;
    color: var(--muted);
    background: var(--slate-bg);
    padding: 3px 8px;
    border-radius: 5px;
    border: 1px solid var(--border);
    white-space: nowrap;
  }

  /* Single-line model tabs */
  .model-tabs {
    display: inline-flex;
    background: var(--slate-bg);
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 2px;
    gap: 2px;
    flex-shrink: 0;
  }
  .model-tabs button {
    border: none;
    background: transparent;
    color: var(--muted);
    font-family: var(--sans);
    font-size: 12px;
    font-weight: 700;
    padding: 5px 10px;
    border-radius: 5px;
    cursor: pointer;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .model-tabs button.active {
    background: var(--navy);
    color: var(--white);
  }
  .model-tabs button:disabled {
    opacity: 0.45;
    cursor: not-allowed;
  }

  /* State & Error banners */
  .notice-bar {
    font-size: 12px;
    color: var(--muted);
    background: var(--slate-bg);
    border-left: 3px solid var(--teal);
    padding: 6px 10px;
    border-radius: 0 6px 6px 0;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .notice-bar.live-notice {
    border-left-color: var(--green);
    background: var(--green-bg);
    color: var(--green-dark);
  }
  .notice-bar.loading-notice {
    border-left-color: var(--orange);
    background: var(--orange-bg);
    color: #8A390B;
    font-weight: 700;
  }
  .error-banner {
    display: none;
    margin-bottom: 8px;
    padding: 8px 10px;
    border-radius: 6px;
    background: var(--red-bg);
    border: 1px solid var(--red);
    color: var(--red-dark);
    font-size: 12.5px;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .error-banner strong { font-weight: 700; }

  /* Prediction KPI boxes */
  .pred-hero {
    display: grid;
    grid-template-columns: 1.3fr 0.7fr;
    gap: 8px;
    margin-bottom: 8px;
  }
  .kpi-box {
    border-radius: 7px;
    padding: 9px 12px;
    border: 1px solid var(--border);
    background: var(--teal-bg);
  }
  .kpi-box.outcome-make {
    background: var(--green-bg);
    border-color: var(--green);
  }
  .kpi-box.outcome-miss {
    background: var(--orange-bg);
    border-color: var(--orange);
  }
  .kpi-box.pending-box {
    background: var(--slate-bg);
    border-color: var(--border);
  }
  .kpi-label {
    font-size: 10.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--muted);
  }
  .kpi-value {
    font-size: 20px;
    font-weight: 700;
    color: var(--navy);
    margin-top: 2px;
  }
  .kpi-box.outcome-make .kpi-value { color: var(--green-dark); }
  .kpi-box.outcome-miss .kpi-value { color: #AF480F; }
  .kpi-sub {
    font-size: 11.5px;
    color: var(--muted);
    margin-top: 2px;
  }

  .ref-row {
    display: grid;
    grid-template-columns: 0.9fr 1.1fr;
    gap: 8px;
    margin-bottom: 8px;
  }
  .ref-box {
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 8px 11px;
    background: var(--slate-bg);
  }
  .ref-val {
    font-size: 16.5px;
    font-weight: 700;
    color: var(--teal);
    font-family: var(--mono);
    margin-top: 2px;
  }
  .conflict-note {
    display: none;
    margin-bottom: 8px;
    padding: 6px 10px;
    border-radius: 6px;
    background: var(--orange-bg);
    border: 1px solid var(--orange);
    color: #8A390B;
    font-size: 11.5px;
  }

  /* Reveal box */
  .reveal-area {
    border-top: 1px solid var(--border);
    padding-top: 8px;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .reveal-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .reveal-panel {
    display: none;
    background: #F8FAFC;
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 8px 11px;
    font-size: 12.5px;
  }
  .reveal-grid {
    display: grid;
    grid-template-columns: 1fr 0.7fr 1.3fr;
    gap: 8px;
  }
  .reveal-k { font-size: 10.5px; color: var(--muted); text-transform: uppercase; font-weight: 700; }
  .reveal-v { font-family: var(--mono); font-size: 12px; color: var(--navy); font-weight: 700; margin-top: 2px; word-break: break-all; }
  .match-pill {
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 700;
  }
  .match-pill.correct { background: var(--green-bg); color: var(--green-dark); border: 1px solid var(--green); }
  .match-pill.wrong { background: var(--orange-bg); color: #AF480F; border: 1px solid var(--orange); }

  /* 8-class bar chart */
  .bars-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 6px 24px;
  }
  .bars-placeholder {
    padding: 22px 12px;
    text-align: center;
    color: var(--muted);
    font-size: 13px;
    background: var(--slate-bg);
    border: 1px dashed var(--border);
    border-radius: 7px;
  }
  .bar-row {
    display: grid;
    grid-template-columns: 162px 1fr 56px;
    align-items: center;
    gap: 10px;
    font-size: 12.5px;
  }
  .bar-name {
    display: flex;
    align-items: center;
    gap: 6px;
    color: var(--navy);
    white-space: nowrap;
  }
  .bar-code {
    font-family: var(--mono);
    font-weight: 700;
    font-size: 11.5px;
    background: var(--slate-bg);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 1px 5px;
    min-width: 34px;
    text-align: center;
  }
  .bar-row.is-top .bar-code {
    background: var(--navy);
    color: var(--white);
    border-color: var(--navy);
  }
  .bar-row.is-top .bar-name { font-weight: 700; }
  .bar-track {
    height: 15px;
    background: #EDF2F7;
    border-radius: 4px;
    overflow: hidden;
  }
  .bar-fill {
    height: 100%;
    background: var(--teal);
    border-radius: 4px;
    transition: width 0.2s ease;
  }
  .bar-row.is-top .bar-fill { background: var(--green); }
  .bar-row.is-swin.is-top .bar-fill { background: var(--teal); }
  .bar-row.is-cnn.is-top .bar-fill { background: var(--orange); }
  .bar-pct {
    font-family: var(--mono);
    font-size: 12.5px;
    text-align: right;
    color: var(--navy);
  }
  .bar-row.is-top .bar-pct { font-weight: 700; color: var(--green-dark); }

  /* Raw JSON collapsible */
  details {
    margin-top: 8px;
    border-top: 1px solid var(--border);
    padding-top: 6px;
  }
  summary {
    cursor: pointer;
    font-size: 12px;
    font-weight: 700;
    color: var(--teal);
    user-select: none;
  }
  pre {
    margin: 7px 0 0;
    background: var(--navy);
    color: #E2E8F0;
    padding: 10px 12px;
    border-radius: 6px;
    font-family: var(--mono);
    font-size: 11.5px;
    overflow-x: auto;
    max-height: 200px;
  }
  .status-line {
    font-size: 11px;
    color: var(--muted);
    display: flex;
    justify-content: space-between;
    gap: 12px;
    padding: 0 2px;
  }
  .spinner {
    display: inline-block;
    width: 11px;
    height: 11px;
    border: 2px solid rgba(255,255,255,0.4);
    border-top-color: #fff;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    vertical-align: -1px;
    margin-right: 5px;
  }
  .spinner.dark {
    border-color: rgba(138, 57, 11, 0.28);
    border-top-color: #8A390B;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  /* Generous scaling on 1440x810 and 1920x1080 while keeping 1366x768 single-screen */
  @media (min-height: 800px) {
    .video-shell { height: 274px; }
    .container { gap: 12px; margin: 12px auto 14px; }
  }
  @media (min-height: 940px) and (min-width: 1600px) {
    .topbar { padding: 13px 28px; }
    .brand-title { font-size: 22px; }
    .container { max-width: 1580px; margin: 18px auto 22px; gap: 16px; }
    .card { padding: 16px 20px; }
    .video-shell { height: 375px; }
    .kpi-value { font-size: 23px; }
    .ref-val { font-size: 19px; }
    .bar-row { font-size: 13.5px; grid-template-columns: 178px 1fr 62px; }
    .bar-track { height: 19px; }
    .bars-grid { gap: 10px 30px; }
  }
  @media (max-width: 1024px) {
    .topbar { flex-wrap: wrap; }
    .top-grid { grid-template-columns: 1fr; }
    .bars-grid { grid-template-columns: 1fr; }
    .card-head { flex-wrap: wrap; }
  }
</style>
</head>
<body data-ui-state="IDLE">
  <header class="topbar">
    <div class="brand">
      <div class="brand-kicker">Capstone I · Single-Clip Recognition Prototype</div>
      <div class="brand-title">Basketball Shot Recognition</div>
    </div>
    <div class="topbar-right">
      <div id="modeBanner" class="mode-banner offline">OFFLINE DEMO · SAVED VALIDATION PREDICTIONS</div>
      <div class="mode-switch" role="group" aria-label="Inference mode">
        <button id="btnModeOffline" class="active" type="button">Offline Demo</button>
        <button id="btnModeLive" class="live-btn" type="button">Live Inference</button>
      </div>
    </div>
  </header>

  <main class="container">
    <section class="top-grid">
      <!-- Left: Video Selection & Native 4:3 Playback -->
      <div class="card">
        <div class="card-head">
          <div class="card-head-text">
            <div class="card-eyebrow">VALIDATION CLIPS ONLY · N = 1,547</div>
            <div class="card-title">Clip Selection &amp; Native 4:3 Playback</div>
          </div>
          <span id="clipTag" class="clip-tag">CLIP-0001</span>
        </div>

        <div id="presetRow" class="preset-row"></div>

        <div class="selector-row">
          <select id="clipSelect" aria-label="Select anonymized validation clip"></select>
          <button id="btnRandom" class="btn" type="button">Random</button>
          <button id="btnRun" class="btn primary" type="button">Load Clip</button>
        </div>

        <div id="videoShell" class="video-shell">
          <video id="videoPlayer" preload="metadata" playsinline></video>
        </div>
        <div id="videoErrorBox" class="video-error-box">
          <span id="videoErrorText">Unable to load video stream.</span>
          <button id="btnRetryVideo" class="btn danger" type="button">Retry Video</button>
        </div>

        <div class="video-actions">
          <div class="video-actions-left">
            <button id="btnPlayPause" class="btn" type="button">Play / Pause</button>
            <button id="btnReplay" class="btn" type="button">Replay</button>
          </div>
          <span class="clip-tag">Native 240 × 320 (4:3) · Anonymized Stream</span>
        </div>
      </div>

      <!-- Right: Model Prediction & Ground Truth -->
      <div class="card">
        <div class="card-head">
          <div class="card-head-text">
            <div class="card-eyebrow">Single-Clip Prediction Output</div>
            <div class="card-title">Shot Type &amp; Outcome</div>
          </div>
          <div class="model-tabs" role="tablist">
            <button id="tabFusion" class="active" data-model="fusion_50_50" type="button">Fusion 50:50</button>
            <button id="tabSwin" data-model="swin3d_t" type="button">Swin3D-T</button>
            <button id="tabCnn" data-model="r2plus1d_18" type="button">R(2+1)D-18</button>
          </div>
        </div>

        <div id="modeNotice" class="notice-bar">
          <span id="modeNoticeText">Initializing prototype...</span>
        </div>

        <div id="errorBanner" class="error-banner" role="alert">
          <span><strong>Error:</strong> <span id="errorText">Prediction failed.</span></span>
          <button id="btnRetryPred" class="btn danger" type="button">Retry</button>
        </div>

        <div class="pred-hero">
          <div id="typeBox" class="kpi-box pending-box">
            <div class="kpi-label">Predicted Shot Type (8-Class Argmax)</div>
            <div id="predShotType" class="kpi-value">—</div>
            <div id="predTopLabel" class="kpi-sub">Waiting for prediction</div>
          </div>
          <div id="outcomeBox" class="kpi-box pending-box">
            <div class="kpi-label">Predicted Outcome</div>
            <div id="predOutcome" class="kpi-value">—</div>
            <div id="predTopProb" class="kpi-sub">Class prob: —</div>
          </div>
        </div>

        <div class="ref-row">
          <div class="ref-box">
            <div class="kpi-label">Derived Make Probability P(Make)</div>
            <div id="probMakeSum" class="ref-val">—</div>
            <div class="kpi-sub">Reference only (sum of 4 make classes)</div>
          </div>
          <div class="ref-box">
            <div class="kpi-label">Execution / Runtime</div>
            <div id="runtimeVal" class="ref-val" style="font-size:14.5px; color:var(--navy);">—</div>
            <div id="deviceSub" class="kpi-sub">—</div>
          </div>
        </div>

        <div id="conflictNote" class="conflict-note">
          Note: The top eight-class label and the P(Make) &ge; 50% threshold disagree on this clip. Primary decision follows eight-class argmax.
        </div>

        <div class="reveal-area">
          <div class="reveal-header">
            <span id="revealHint" class="kpi-sub" style="margin:0;">Filename and ground truth remain hidden until revealed.</span>
            <button id="btnReveal" class="btn orange" type="button" disabled>Reveal Ground Truth</button>
          </div>
          <div id="revealPanel" class="reveal-panel">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
              <strong style="font-size:12.5px; color:var(--navy);">Validation Ground Truth</strong>
              <span id="matchPill" class="match-pill">—</span>
            </div>
            <div class="reveal-grid">
              <div>
                <div class="reveal-k">True Label</div>
                <div id="gtLabel" class="reveal-v">—</div>
              </div>
              <div>
                <div class="reveal-k">Source Group</div>
                <div id="gtGroup" class="reveal-v">—</div>
              </div>
              <div>
                <div class="reveal-k">Original Clip</div>
                <div id="gtFilename" class="reveal-v">—</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Bottom: Full 8-Class Probability Distribution & Collapsed Raw JSON -->
    <section class="card">
      <div class="card-head">
        <div class="card-head-text">
          <div class="card-eyebrow">Full Eight-Class Softmax Distribution</div>
          <div id="barsTitle" class="card-title">Class Probabilities — Fusion 50:50</div>
        </div>
        <span class="kpi-sub" style="margin:0;">Primary rule: 8-class argmax determines shot type &amp; outcome</span>
      </div>

      <div id="barsContainer"></div>

      <details id="jsonDetails">
        <summary>Raw Prediction JSON (collapsed by default · anonymized prior to reveal)</summary>
        <pre id="rawJson">{}</pre>
      </details>
    </section>

    <div class="status-line">
      <span>Localhost offline prototype v1.1.1 · Exp 5C Swin3D-T s24 + Exp 7A R(2+1)D-18 s24 (best_model, FP32)</span>
      <span>Scope: Single-clip recognition prototype (batch search &amp; coach study reserved for Capstone II)</span>
    </div>
  </main>

<script>
const CLASS_ORDER = ["2p0", "2p1", "3p0", "3p1", "ft0", "ft1", "mp0", "mp1"];
const CLASS_NAMES = {
  "2p0": "Other 2pt Miss",
  "2p1": "Other 2pt Make",
  "3p0": "Missed Three",
  "3p1": "Made Three",
  "ft0": "Missed Free Throw",
  "ft1": "Made Free Throw",
  "mp0": "Mid-Range Miss",
  "mp1": "Mid-Range Make"
};
const MODEL_LABELS = {
  "fusion_50_50": "Fusion 50:50",
  "swin3d_t": "Swin3D-T",
  "r2plus1d_18": "R(2+1)D-18"
};

const state = {
  uiState: "IDLE", // IDLE | LOADING | RUNNING_INFERENCE | READY | ERROR
  mode: "offline", // offline | live
  activeModel: "fusion_50_50",
  clipId: null,
  prediction: null,
  revealed: null,
  requestSeq: 0,
  revealSeq: 0,
  catalogSeq: 0,
  abortController: null,
  catalogAbortController: null,
  catalog: null,
  errorScope: null, // "catalog" | "prediction" | null
  staticListenersBound: false
};

const el = (id) => document.getElementById(id);

function setNoticeLoading(message) {
  const notice = el("modeNotice");
  const target = el("modeNoticeText");
  notice.className = "notice-bar loading-notice";
  target.textContent = "";
  const sp = document.createElement("span");
  sp.className = "spinner dark";
  target.appendChild(sp);
  target.appendChild(document.createTextNode(message || "Loading..."));
}

function setBarsPlaceholder(message) {
  const container = el("barsContainer");
  container.textContent = "";
  const div = document.createElement("div");
  div.className = "bars-placeholder";
  div.textContent = message || "Loading prediction...";
  container.appendChild(div);
}

function setUiState(nextState) {
  state.uiState = nextState;
  document.body.setAttribute("data-ui-state", nextState);
  const busy = nextState === "LOADING" || nextState === "RUNNING_INFERENCE";
  const catalogReady = Boolean(state.catalog);
  const controlsLocked = busy || !catalogReady;

  // Disable all unready or non-playback controls during LOADING / RUNNING_INFERENCE
  el("btnRun").disabled = controlsLocked;
  el("btnRandom").disabled = controlsLocked;
  el("clipSelect").disabled = controlsLocked;
  el("btnModeOffline").disabled = controlsLocked;
  el("btnModeLive").disabled = controlsLocked || !state.catalog.live_inference_enabled;
  document.querySelectorAll(".preset-btn").forEach((b) => { b.disabled = controlsLocked; });
  document.querySelectorAll(".model-tabs button").forEach((b) => { b.disabled = controlsLocked; });
  el("btnReveal").disabled = controlsLocked || nextState !== "READY" || !state.prediction;

  // Playback buttons disabled until catalog is ready; remain enabled during prediction loading
  el("btnPlayPause").disabled = !catalogReady;
  el("btnReplay").disabled = !catalogReady;

  // Keep retry button clickable in ERROR state and locked while actively retrying
  el("btnRetryPred").disabled = busy;

  if (busy) {
    const lbl = nextState === "RUNNING_INFERENCE" ? "Running Live..." : "Loading...";
    const btn = el("btnRun");
    btn.textContent = "";
    const sp = document.createElement("span");
    sp.className = "spinner";
    btn.appendChild(sp);
    btn.appendChild(document.createTextNode(lbl));
  } else {
    refreshModeButtons();
  }
}

function refreshModeButtons() {
  const banner = el("modeBanner");
  const btnOff = el("btnModeOffline");
  const btnLive = el("btnModeLive");
  const btnRun = el("btnRun");

  if (state.mode === "live") {
    banner.textContent = "LIVE INFERENCE · SWIN3D-T + R(2+1)D-18 (FP32)";
    banner.className = "mode-banner live";
    btnOff.classList.remove("active");
    btnLive.classList.add("active");
    btnRun.textContent = "Run Live Inference";
    btnRun.className = "btn live-run";
  } else {
    banner.textContent = "OFFLINE DEMO · SAVED VALIDATION PREDICTIONS";
    banner.className = "mode-banner offline";
    btnOff.classList.add("active");
    btnLive.classList.remove("active");
    btnRun.textContent = "Load Clip";
    btnRun.className = "btn primary";
  }
}

function clearReveal() {
  state.revealSeq += 1;
  state.revealed = null;
  el("revealPanel").style.display = "none";
  el("btnReveal").textContent = "Reveal Ground Truth";
  el("revealHint").textContent = "Filename and ground truth remain hidden until revealed.";
  el("revealHint").style.color = "";
}

function clearPredictionView(statusMsg, isLivePending) {
  state.prediction = null;
  state.errorScope = null;
  clearReveal();

  el("errorBanner").style.display = "none";
  el("conflictNote").style.display = "none";

  el("typeBox").className = "kpi-box pending-box";
  el("outcomeBox").className = "kpi-box pending-box";
  el("predShotType").textContent = "—";
  el("predTopLabel").textContent = statusMsg || "Clearing previous result...";
  el("predOutcome").textContent = "—";
  el("predTopProb").textContent = "Class prob: —";
  el("probMakeSum").textContent = "—";
  el("runtimeVal").textContent = isLivePending ? "Running..." : "Loading...";
  el("deviceSub").textContent = isLivePending
    ? "Executing FP32 dual-model forward pass"
    : "Fetching saved validation data";

  setNoticeLoading(statusMsg || "Loading...");

  el("barsTitle").textContent = "Class Probabilities — " + MODEL_LABELS[state.activeModel];
  setBarsPlaceholder(statusMsg || "Loading prediction...");
  el("rawJson").textContent = "{}";
}

function showErrorState(errorCode, message, scope) {
  const safeCode = errorCode || "INFERENCE_FAILED";
  const safeMessage = message || "Request failed. Please retry.";
  const resolvedScope = scope || (state.catalog ? "prediction" : "catalog");

  state.prediction = null;
  state.errorScope = resolvedScope;
  clearReveal();
  setUiState("ERROR");

  el("typeBox").className = "kpi-box pending-box";
  el("outcomeBox").className = "kpi-box pending-box";
  el("predShotType").textContent = "—";
  el("predTopLabel").textContent = resolvedScope === "catalog"
    ? "Catalog not loaded"
    : "No valid prediction available";
  el("predOutcome").textContent = "—";
  el("predTopProb").textContent = "Class prob: —";
  el("probMakeSum").textContent = "—";
  el("runtimeVal").textContent = "Error";
  el("deviceSub").textContent = resolvedScope === "catalog"
    ? "Retry loading the clip catalog"
    : "Previous results cleared";
  el("conflictNote").style.display = "none";

  el("modeNotice").className = "notice-bar";
  el("modeNoticeText").textContent = resolvedScope === "catalog"
    ? "Unable to load validation clip catalog. Click Retry Loading below."
    : "Request did not complete. Click Retry below or select another clip.";

  el("errorText").textContent = safeMessage;
  el("btnRetryPred").textContent = resolvedScope === "catalog" ? "Retry Loading" : "Retry";
  el("errorBanner").style.display = "flex";

  setBarsPlaceholder(
    resolvedScope === "catalog"
      ? "Clip catalog unavailable. Use Retry Loading to initialize."
      : "Prediction unavailable due to error. Use Retry to run again."
  );
  el("rawJson").textContent = JSON.stringify(
    {
      status: "error",
      error_code: safeCode,
      clip_id: resolvedScope === "catalog" ? null : state.clipId,
      mode: state.mode,
      message: safeMessage
    },
    null,
    2
  );
}

function updateRevealMatch() {
  if (!state.revealed || !state.prediction) return;
  const cur = state.prediction.models[state.activeModel];
  const isRight = cur.pred_class === state.revealed.true_class;
  const pill = el("matchPill");
  pill.textContent = isRight ? "Match (Correct)" : "Mismatch (Error)";
  pill.className = "match-pill " + (isRight ? "correct" : "wrong");
}

function renderPrediction() {
  if (!state.prediction || state.uiState !== "READY") return;
  const data = state.prediction;
  const m = data.models[state.activeModel];

  el("clipTag").textContent = data.clip_id;
  el("errorBanner").style.display = "none";

  el("typeBox").className = "kpi-box";
  el("predShotType").textContent = m.pred_shot_type;
  el("predTopLabel").textContent = "Top class: " + m.pred_class + " (" + m.pred_short_label + ")";
  el("predOutcome").textContent = m.pred_outcome;
  el("predTopProb").textContent = "Top class prob: " + (m.top_class_prob * 100).toFixed(1) + "%";
  el("outcomeBox").className = "kpi-box " + (m.pred_outcome === "Make" ? "outcome-make" : "outcome-miss");

  el("probMakeSum").textContent = (m.prob_make_sum * 100).toFixed(1) + "%";
  el("conflictNote").style.display = m.argmax_vs_probsum_conflict ? "block" : "none";

  const notice = el("modeNotice");
  if (data.mode === "live_inference") {
    notice.className = "notice-bar live-notice";
    el("modeNoticeText").textContent = "Live Inference: executed 50-frame FP32 forward pass with verified s24 best_model weights.";
    el("runtimeVal").textContent = data.inference_seconds.toFixed(3) + " s (live)";
    const loadNote = (data.one_time_model_load_seconds !== null && data.one_time_model_load_seconds !== undefined)
      ? (" · Init load: " + data.one_time_model_load_seconds.toFixed(2) + " s")
      : "";
    el("deviceSub").textContent = data.device + " · SHA verified" + loadNote;
  } else {
    notice.className = "notice-bar";
    el("modeNoticeText").textContent = "Offline Demo: showing archived s24 validation outputs (not live inference).";
    el("runtimeVal").textContent = "Saved Prediction";
    el("deviceSub").textContent = "No live inference performed";
  }

  // Render 8-class horizontal bars
  el("barsTitle").textContent = "Class Probabilities — " + MODEL_LABELS[state.activeModel];
  const grid = document.createElement("div");
  grid.className = "bars-grid";
  const modelClass = state.activeModel === "swin3d_t" ? "is-swin" : (state.activeModel === "r2plus1d_18" ? "is-cnn" : "is-fusion");
  for (const cls of CLASS_ORDER) {
    const p = m.probs[cls] || 0;
    const pct = (p * 100).toFixed(1);
    const isTop = cls === m.pred_class;
    const row = document.createElement("div");
    row.className = "bar-row " + modelClass + (isTop ? " is-top" : "");
    row.innerHTML =
      '<div class="bar-name"><span class="bar-code">' + cls + '</span><span>' + CLASS_NAMES[cls] + '</span></div>' +
      '<div class="bar-track"><div class="bar-fill" style="width:' + Math.max(0.5, p * 100).toFixed(2) + '%"></div></div>' +
      '<div class="bar-pct">' + pct + '%</div>';
    grid.appendChild(row);
  }
  const container = el("barsContainer");
  container.innerHTML = "";
  container.appendChild(grid);

  el("rawJson").textContent = JSON.stringify(data, null, 2);
  updateRevealMatch();
}

function loadVideoStream(clipId, forceReload) {
  const video = el("videoPlayer");
  el("videoErrorBox").style.display = "none";
  const targetSrc = "/api/video/" + encodeURIComponent(clipId);
  if (forceReload || video.getAttribute("src") !== targetSrc) {
    video.pause();
    video.setAttribute("src", forceReload ? (targetSrc + "?r=" + Date.now()) : targetSrc);
    video.load();
  }
}

function highlightActivePreset(clipId) {
  document.querySelectorAll(".preset-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.clipId === clipId);
  });
}

async function fetchPrediction(clipId, mode) {
  // Abort any in-flight request & bump request sequence immediately
  if (state.abortController) {
    state.abortController.abort();
  }
  const reqId = ++state.requestSeq;
  const controller = new AbortController();
  state.abortController = controller;

  state.clipId = clipId;
  state.mode = mode;
  el("clipTag").textContent = clipId;
  el("clipSelect").value = clipId;
  highlightActivePreset(clipId);
  loadVideoStream(clipId, false);

  const isLive = mode === "live";
  const pendingMsg = isLive
    ? "Running live FP32 inference (Swin3D-T + R(2+1)D-18)..."
    : "Loading saved validation prediction...";
  clearPredictionView(pendingMsg, isLive);
  refreshModeButtons();
  setUiState(isLive ? "RUNNING_INFERENCE" : "LOADING");

  const timeoutMs = (typeof window.__DEMO_TIMEOUT_MS__ === "number" && window.__DEMO_TIMEOUT_MS__ > 0)
    ? window.__DEMO_TIMEOUT_MS__
    : (isLive ? 45000 : 12000);
  const timer = setTimeout(() => controller.abort("timeout"), timeoutMs);

  try {
    let resp;
    if (isLive) {
      resp = await fetch("/api/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ clip_id: clipId, mode: "live", request_id: reqId }),
        signal: controller.signal
      });
    } else {
      resp = await fetch(
        "/api/predict?clip_id=" + encodeURIComponent(clipId) + "&mode=offline&req=" + reqId,
        { signal: controller.signal }
      );
    }

    let payload = null;
    try {
      payload = await resp.json();
    } catch (_) {
      payload = null;
    }

    // Drop stale response if clip, mode, or request version changed
    if (reqId !== state.requestSeq || clipId !== state.clipId || mode !== state.mode) {
      return;
    }

    if (!resp.ok || !payload) {
      const errCode = (payload && payload.error_code) ? payload.error_code : "INFERENCE_FAILED";
      const errMsg = (payload && payload.message)
        ? payload.message
        : ("Request failed (HTTP " + resp.status + "). Please retry or select another clip.");
      showErrorState(errCode, errMsg, "prediction");
      return;
    }

    // Strict mode & clip identity check: never accept offline payload in live mode or mismatched clip_id
    const expectedServerMode = isLive ? "live_inference" : "offline_demo";
    if (payload.mode !== expectedServerMode || payload.clip_id !== clipId) {
      showErrorState("INFERENCE_FAILED", "Response identity mismatch. Please retry.", "prediction");
      return;
    }

    state.prediction = payload;
    state.errorScope = null;
    setUiState("READY");
    renderPrediction();
  } catch (err) {
    if (reqId !== state.requestSeq) {
      return; // Superseded by a newer clip/mode request
    }
    const timedOut = controller.signal.reason === "timeout" || (err && err.name === "AbortError");
    const errCode = timedOut ? "INFERENCE_TIMEOUT" : "INFERENCE_FAILED";
    const msg = timedOut
      ? ("Request timed out after " + (timeoutMs / 1000).toFixed(1) + " s. Please retry.")
      : "Unable to complete prediction request. Please retry or select another clip.";
    showErrorState(errCode, msg, "prediction");
  } finally {
    clearTimeout(timer);
    if (state.abortController === controller) {
      state.abortController = null;
    }
  }
}

function bindStaticListeners() {
  if (state.staticListenersBound) return;
  state.staticListenersBound = true;

  // Video error handler (keeps playback failure explicit and recoverable)
  const video = el("videoPlayer");
  video.addEventListener("error", () => {
    el("videoErrorText").textContent = "Video stream failed to load for " + (state.clipId || "current clip") + ".";
    el("videoErrorBox").style.display = "flex";
  });

  // Auto-fade native video controls when not hovered/focused so player & rim remain unobstructed
  const videoShell = el("videoShell");
  let controlsHideTimer = null;
  if (videoShell) {
    videoShell.addEventListener("mouseenter", () => {
      if (controlsHideTimer) { clearTimeout(controlsHideTimer); controlsHideTimer = null; }
      video.controls = true;
    });
    videoShell.addEventListener("mouseleave", () => {
      if (controlsHideTimer) clearTimeout(controlsHideTimer);
      controlsHideTimer = setTimeout(() => {
        if (document.activeElement !== video) {
          video.controls = false;
        }
      }, 900);
    });
    video.addEventListener("focus", () => {
      if (controlsHideTimer) { clearTimeout(controlsHideTimer); controlsHideTimer = null; }
      video.controls = true;
    });
    video.addEventListener("blur", () => {
      video.controls = false;
    });
  }

  // Three distinct Retry handlers: Video | Catalog | Prediction
  el("btnRetryVideo").addEventListener("click", () => {
    if (state.clipId) loadVideoStream(state.clipId, true);
  });
  el("btnRetryPred").addEventListener("click", () => {
    if (state.errorScope === "catalog" || !state.catalog) {
      loadCatalog();
    } else if (state.clipId) {
      fetchPrediction(state.clipId, state.mode);
    }
  });

  // Mode switching immediately triggers a clean state transition
  el("btnModeOffline").addEventListener("click", () => {
    if (!state.catalog || state.mode === "offline") return;
    if (state.clipId) fetchPrediction(state.clipId, "offline");
  });
  el("btnModeLive").addEventListener("click", () => {
    if (!state.catalog || state.mode === "live" || !state.catalog.live_inference_enabled) return;
    if (state.clipId) fetchPrediction(state.clipId, "live");
  });
  el("clipSelect").addEventListener("change", (e) => {
    if (!state.catalog || !e.target.value) return;
    fetchPrediction(e.target.value, state.mode);
  });
  el("btnRun").addEventListener("click", () => {
    if (!state.catalog) return;
    const chosen = el("clipSelect").value || state.clipId;
    if (chosen) fetchPrediction(chosen, state.mode);
  });
  el("btnRandom").addEventListener("click", () => {
    if (!state.catalog || !state.catalog.clips || !state.catalog.clips.length) return;
    const arr = state.catalog.clips;
    const pick = arr[Math.floor(Math.random() * arr.length)].clip_id;
    fetchPrediction(pick, state.mode);
  });

  // Playback buttons (remain usable during prediction loading once catalog is ready)
  el("btnPlayPause").addEventListener("click", () => {
    if (!state.catalog) return;
    const v = el("videoPlayer");
    if (v.paused) { v.play().catch(() => {}); } else { v.pause(); }
  });
  el("btnReplay").addEventListener("click", () => {
    if (!state.catalog) return;
    const v = el("videoPlayer");
    v.currentTime = 0;
    v.play().catch(() => {});
  });

  // Model tabs reuse current prediction without re-running inference
  document.querySelectorAll(".model-tabs button").forEach((b) => {
    b.addEventListener("click", () => {
      if (state.uiState !== "READY" || !state.prediction) return;
      document.querySelectorAll(".model-tabs button").forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      state.activeModel = b.dataset.model;
      renderPrediction();
    });
  });

  // Reveal Ground Truth with strict clip identity, request version guard, and non-polluting retry hint
  el("btnReveal").addEventListener("click", async () => {
    if (state.uiState !== "READY" || !state.clipId) return;
    if (state.revealed) {
      clearReveal();
      return;
    }
    const targetClip = state.clipId;
    const revId = ++state.revealSeq;
    try {
      const r = await fetch("/api/reveal?clip_id=" + encodeURIComponent(targetClip));
      let gt = null;
      try {
        gt = await r.json();
      } catch (_) {
        gt = null;
      }
      if (revId !== state.revealSeq || targetClip !== state.clipId) {
        return;
      }
      if (!r.ok || !gt || gt.clip_id !== state.clipId || gt.status === "error") {
        el("revealHint").textContent = "Unable to load ground truth. Click Reveal Ground Truth to retry.";
        el("revealHint").style.color = "var(--red-dark)";
        return;
      }
      state.revealed = gt;
      el("gtLabel").textContent = gt.true_class + " (" + gt.true_short_label + ")";
      el("gtGroup").textContent = gt.source_group;
      el("gtFilename").textContent = gt.original_filename;
      el("revealPanel").style.display = "block";
      el("btnReveal").textContent = "Hide Ground Truth";
      el("revealHint").textContent = "Ground truth revealed for this clip (resets on clip switch).";
      el("revealHint").style.color = "";
      updateRevealMatch();
    } catch (_) {
      if (revId !== state.revealSeq || targetClip !== state.clipId) {
        return;
      }
      el("revealHint").textContent = "Unable to load ground truth. Click Reveal Ground Truth to retry.";
      el("revealHint").style.color = "var(--red-dark)";
    }
  });
}

async function loadCatalog() {
  if (state.catalogAbortController) {
    state.catalogAbortController.abort();
  }
  const catReqId = ++state.catalogSeq;
  const controller = new AbortController();
  state.catalogAbortController = controller;

  state.catalog = null;
  state.clipId = null;
  state.mode = "offline";
  state.activeModel = "fusion_50_50";
  el("clipTag").textContent = "Loading...";
  el("jsonDetails").open = false;

  clearPredictionView("Loading anonymized validation clip catalog...", false);
  refreshModeButtons();
  setUiState("LOADING");

  const timeoutMs = (typeof window.__DEMO_CATALOG_TIMEOUT_MS__ === "number" && window.__DEMO_CATALOG_TIMEOUT_MS__ > 0)
    ? window.__DEMO_CATALOG_TIMEOUT_MS__
    : 10000;
  const timer = setTimeout(() => controller.abort("timeout"), timeoutMs);

  try {
    const resp = await fetch("/api/catalog", { signal: controller.signal });
    let cat = null;
    try {
      cat = await resp.json();
    } catch (_) {
      cat = null;
    }

    if (catReqId !== state.catalogSeq) {
      return;
    }

    if (!resp.ok || !cat || !Array.isArray(cat.clips) || !cat.clips.length || !cat.default_clip_id) {
      const errCode = (cat && cat.error_code) ? cat.error_code : "CATALOG_LOAD_FAILED";
      const errMsg = (cat && cat.message)
        ? cat.message
        : "Unable to load the anonymized validation clip catalog. Please retry.";
      showErrorState(errCode, errMsg, "catalog");
      return;
    }

    state.catalog = cat;
    state.mode = "offline";
    state.activeModel = "fusion_50_50";

    // Reset model tabs to Fusion 50:50
    document.querySelectorAll(".model-tabs button").forEach((b) => {
      b.classList.toggle("active", b.dataset.model === "fusion_50_50");
    });

    el("btnModeLive").title = cat.live_inference_enabled
      ? ""
      : "Live Inference disabled (--offline-only)";

    // Rebuild neutral presets (Case 01..Case 06) cleanly with zero duplicates
    const pRow = el("presetRow");
    pRow.innerHTML = "";
    for (const item of cat.presets) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "preset-btn";
      b.dataset.clipId = item.clip_id;
      b.textContent = item.preset;
      b.addEventListener("click", () => {
        if (!state.catalog) return;
        fetchPrediction(item.clip_id, state.mode);
      });
      pRow.appendChild(b);
    }

    // Rebuild dropdown of all 1,547 anonymized clips cleanly with zero duplicates
    const sel = el("clipSelect");
    sel.innerHTML = "";
    for (const c of cat.clips) {
      const opt = document.createElement("option");
      opt.value = c.clip_id;
      opt.textContent = c.preset ? (c.clip_id + " (" + c.preset + ")") : c.clip_id;
      sel.appendChild(opt);
    }

    el("jsonDetails").open = false;
    refreshModeButtons();
    await fetchPrediction(cat.default_clip_id, "offline");
  } catch (err) {
    if (catReqId !== state.catalogSeq) {
      return;
    }
    const timedOut = controller.signal.reason === "timeout" || (err && err.name === "AbortError");
    const errCode = timedOut ? "INFERENCE_TIMEOUT" : "CATALOG_LOAD_FAILED";
    const errMsg = timedOut
      ? ("Catalog request timed out after " + (timeoutMs / 1000).toFixed(1) + " s. Please retry.")
      : "Unable to load the anonymized validation clip catalog. Please retry.";
    showErrorState(errCode, errMsg, "catalog");
  } finally {
    clearTimeout(timer);
    if (state.catalogAbortController === controller) {
      state.catalogAbortController = null;
    }
  }
}

async function init() {
  bindStaticListeners();
  await loadCatalog();
}

init();
</script>
</body>
</html>
"""


def make_handler(store: ValidationDemoStore):
    class DemoRequestHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            pass

        def _send_json(self, obj: Any, status: int = HTTPStatus.OK) -> None:
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _send_safe_error(
            self,
            error_code: str,
            *,
            status: int | None = None,
            clip_id: str | None = None,
            message: str | None = None,
            exc: BaseException | None = None,
        ) -> None:
            if exc is not None:
                # Detailed diagnostics stay strictly on local backend stderr — never returned to clients.
                sys.stderr.write(
                    f"[demo_app v{APP_VERSION}] internal error ({error_code}): "
                    f"{type(exc).__name__}: {exc}\n"
                )
                traceback.print_exc(file=sys.stderr)
                sys.stderr.flush()
            default_status, default_msg = SAFE_ERROR_CATALOG.get(
                error_code,
                SAFE_ERROR_CATALOG["INFERENCE_FAILED"],
            )
            payload = build_safe_error_payload(
                error_code,
                clip_id=clip_id,
                valid_clip_ids=store.by_clip_id,
                message=message if message is not None else default_msg,
            )
            self._send_json(payload, int(status) if status is not None else default_status)

        def _send_exception_error(
            self,
            exc: BaseException,
            *,
            context: str = "inference",
            clip_id: str | None = None,
        ) -> None:
            code, status, msg = classify_exception(exc, context=context)
            self._send_safe_error(code, status=status, clip_id=clip_id, message=msg, exc=exc)

        def _send_html(self, html: str) -> None:
            body = html.encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _stream_video(self, clip_id: str) -> None:
            video_path = store.get_video_path(clip_id)
            if video_path is None:
                self._send_safe_error("INVALID_CLIP_ID", status=HTTPStatus.NOT_FOUND, clip_id=None)
                return
            if not video_path.is_file():
                self._send_safe_error("VIDEO_UNAVAILABLE", status=HTTPStatus.SERVICE_UNAVAILABLE, clip_id=clip_id)
                return
            try:
                file_size = video_path.stat().st_size
            except OSError as exc:
                self._send_exception_error(exc, context="video", clip_id=clip_id)
                return
            range_hdr = self.headers.get("Range")
            start = 0
            end = file_size - 1
            status = HTTPStatus.OK
            if range_hdr:
                m = re.match(r"bytes=(\d+)-(\d*)", range_hdr.strip())
                if m:
                    start = int(m.group(1))
                    if m.group(2):
                        end = min(int(m.group(2)), file_size - 1)
                    if start >= file_size or start > end:
                        self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                        self.send_header("Content-Range", f"bytes */{file_size}")
                        self.end_headers()
                        return
                    status = HTTPStatus.PARTIAL_CONTENT

            length = end - start + 1
            self.send_response(status)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(length))
            self.send_header("Content-Disposition", f'inline; filename="{clip_id}.mp4"')
            self.send_header("Cache-Control", "no-store")
            if status == HTTPStatus.PARTIAL_CONTENT:
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
            self.end_headers()

            with video_path.open("rb") as fh:
                fh.seek(start)
                remaining = length
                while remaining > 0:
                    chunk = fh.read(min(65536, remaining))
                    if not chunk:
                        break
                    try:
                        self.wfile.write(chunk)
                    except (BrokenPipeError, ConnectionResetError):
                        break
                    remaining -= len(chunk)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)

            if path == "/" or path == "/index.html":
                self._send_html(HTML_PAGE)
                return
            if path == "/api/catalog":
                try:
                    self._send_json(store.get_public_catalog())
                except Exception as exc:
                    self._send_exception_error(exc, context="catalog", clip_id=None)
                return
            if path == "/api/telemetry":
                try:
                    self._send_json(store.get_sanitized_telemetry())
                except Exception as exc:
                    self._send_exception_error(exc, context="inference", clip_id=None)
                return
            if path.startswith("/api/video/"):
                clip_id = path[len("/api/video/"):].strip("/")
                self._stream_video(clip_id)
                return
            if path == "/api/predict":
                clip_id = (qs.get("clip_id") or [""])[0]
                mode = (qs.get("mode") or ["offline"])[0]
                if mode != "offline":
                    self._send_safe_error(
                        "INVALID_REQUEST",
                        status=HTTPStatus.BAD_REQUEST,
                        clip_id=clip_id,
                        message="Use POST /api/predict for live inference.",
                    )
                    return
                if clip_id not in store.by_clip_id:
                    self._send_safe_error("INVALID_CLIP_ID", status=HTTPStatus.NOT_FOUND, clip_id=None)
                    return
                try:
                    self._send_json(store.get_offline_prediction(clip_id))
                except Exception as exc:
                    self._send_exception_error(exc, context="inference", clip_id=clip_id)
                return
            if path == "/api/reveal":
                clip_id = (qs.get("clip_id") or [""])[0]
                if clip_id not in store.by_clip_id:
                    self._send_safe_error("INVALID_CLIP_ID", status=HTTPStatus.NOT_FOUND, clip_id=None)
                    return
                try:
                    self._send_json(store.reveal_ground_truth(clip_id))
                except Exception as exc:
                    self._send_exception_error(exc, context="inference", clip_id=clip_id)
                return

            self._send_safe_error("INVALID_REQUEST", status=HTTPStatus.NOT_FOUND, clip_id=None, message="Endpoint not found.")

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path != "/api/predict":
                self._send_safe_error("INVALID_REQUEST", status=HTTPStatus.NOT_FOUND, clip_id=None, message="Endpoint not found.")
                return
            clip_id: str | None = None
            try:
                raw_len = self.headers.get("Content-Length", "0")
                content_len = int(raw_len)
                if content_len < 0 or content_len > 65536:
                    self._send_safe_error("INVALID_REQUEST", status=HTTPStatus.BAD_REQUEST, clip_id=None)
                    return
                raw_body = self.rfile.read(content_len) if content_len > 0 else b"{}"
                req = json.loads(raw_body.decode("utf-8"))
                if not isinstance(req, dict):
                    self._send_safe_error("INVALID_REQUEST", status=HTTPStatus.BAD_REQUEST, clip_id=None)
                    return
                raw_clip_id = req.get("clip_id", "")
                mode = req.get("mode", "offline")
                if not isinstance(raw_clip_id, str) or raw_clip_id not in store.by_clip_id:
                    self._send_safe_error("INVALID_CLIP_ID", status=HTTPStatus.NOT_FOUND, clip_id=None)
                    return
                clip_id = raw_clip_id
                if mode == "live":
                    self._send_json(store.run_live_inference(clip_id))
                elif mode == "offline":
                    self._send_json(store.get_offline_prediction(clip_id))
                else:
                    self._send_safe_error("INVALID_REQUEST", status=HTTPStatus.BAD_REQUEST, clip_id=clip_id)
            except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as exc:
                self._send_exception_error(exc, context="request" if clip_id is None else "inference", clip_id=clip_id)
            except Exception as exc:
                self._send_exception_error(exc, context="inference", clip_id=clip_id)

    return DemoRequestHandler


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Localhost single-clip recognition prototype v1.1.1 (Offline Demo & Live Inference)"
    )
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Bind host (localhost only)")
    parser.add_argument("--port", type=int, default=8765, help="Localhost port")
    parser.add_argument("--video-root", type=Path, default=DEFAULT_VIDEO_ROOT)
    parser.add_argument("--swin-logits", type=Path, default=DEFAULT_SWIN_LOGITS)
    parser.add_argument("--cnn-logits", type=Path, default=DEFAULT_CNN_LOGITS)
    parser.add_argument("--swin-ckpt", type=Path, default=DEFAULT_SWIN_CKPT)
    parser.add_argument("--cnn-ckpt", type=Path, default=DEFAULT_CNN_CKPT)
    parser.add_argument("--offline-only", action="store_true", help="Disable Live Inference mode")
    parser.add_argument("--cpu", action="store_true", help="Force CPU for Live Inference")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.host not in {"127.0.0.1", "localhost"}:
        raise ValueError("Demo prototype is restricted to localhost (127.0.0.1) only.")

    store = ValidationDemoStore(
        video_root=args.video_root,
        swin_logits_path=args.swin_logits,
        cnn_logits_path=args.cnn_logits,
        swin_ckpt_path=args.swin_ckpt,
        cnn_ckpt_path=args.cnn_ckpt,
        offline_only=args.offline_only,
        force_cpu=args.cpu,
        verify_hashes=True,
    )
    server = ThreadingHTTPServer((args.host, args.port), make_handler(store))
    print(f"Basketball Shot Recognition Prototype v{APP_VERSION} running at http://{args.host}:{args.port}/")
    print(f"Whitelisted validation clips: {len(store.by_clip_id)} | Live Inference enabled: {not args.offline_only}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down prototype server...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
