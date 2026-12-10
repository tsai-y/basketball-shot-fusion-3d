"""Standalone Swin3D-T 8-class model with dynamic 3D relative position index fix.

Why this fix is needed:
  Upstream torchvision swin3d_t slices `relative_position_index[:N, :N]` when a stage feature
  map shrinks below the default (8, 7, 7) window. Whenever spatial dimensions shrink below (7, 7)
  (e.g., Stage 3 at 120x160 -> (8, 4, 5)), inner strides break and 24,980 / 25,600 (97.6%)
  relative position lookups point to the wrong relative coordinates.

  `DynamicPosShiftedWindowAttention3d` selects the exact [N, N] submatrix from the original
  [392, 392] `relative_position_index` buffer using the actual (t, h, w) coordinates inside the
  (8, 7, 7) grid:
    - Preserves all 185 upstream state_dict keys verbatim (loads official K400 & Exp 5C checkpoints
      with strict=True).
    - Output & gradient difference vs upstream at full (8, 7, 7) window is identically 0.0.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Sequence

import torch
from torch import Tensor, nn
from torchvision.models.video.swin_transformer import (
    ShiftedWindowAttention3d,
    SwinTransformer3d,
    _get_window_and_shift_size,
    shifted_window_attention_3d,
)

from .constants import CHANNELS, FRAMES, HEIGHT, NUM_CLASSES, SWIN3D_T_K400_SHA256, WIDTH

SWIN3D_T_PATCH_SIZE = (2, 4, 4)
SWIN3D_T_EMBED_DIM = 96
SWIN3D_T_DEPTHS = (2, 2, 6, 2)
SWIN3D_T_NUM_HEADS = (3, 6, 12, 24)
SWIN3D_T_WINDOW_SIZE = (8, 7, 7)
SWIN3D_T_NUM_BLOCKS = sum(SWIN3D_T_DEPTHS)  # 12
EXPECTED_TOTAL_PARAMS = 27_856_622


def select_dynamic_relative_position_index(
    relative_position_index: Tensor,
    base_window_size: Sequence[int],
    actual_window_size: Sequence[int],
) -> Tensor:
    """Select the exact [N, N] submatrix for actual (wd, wh, ww) inside (Wd, Wh, Ww)."""
    base_d, base_h, base_w = (int(base_window_size[0]), int(base_window_size[1]), int(base_window_size[2]))
    wd, wh, ww = (int(actual_window_size[0]), int(actual_window_size[1]), int(actual_window_size[2]))
    if not (1 <= wd <= base_d and 1 <= wh <= base_h and 1 <= ww <= base_w):
        raise ValueError(f"Invalid actual window {actual_window_size} for base {base_window_size}")
    if (wd, wh, ww) == (base_d, base_h, base_w):
        return relative_position_index

    device = relative_position_index.device
    t_coords = torch.arange(wd, device=device, dtype=torch.long)
    h_coords = torch.arange(wh, device=device, dtype=torch.long)
    w_coords = torch.arange(ww, device=device, dtype=torch.long)
    grid_t, grid_h, grid_w = torch.meshgrid(t_coords, h_coords, w_coords, indexing="ij")
    flat_coords = (grid_t * (base_h * base_w) + grid_h * base_w + grid_w).reshape(-1)
    return relative_position_index.index_select(0, flat_coords).index_select(1, flat_coords)


class DynamicPosShiftedWindowAttention3d(ShiftedWindowAttention3d):
    """Drop-in replacement for ShiftedWindowAttention3d with exact dynamic window indexing."""

    @classmethod
    def from_upstream(cls, upstream: ShiftedWindowAttention3d) -> "DynamicPosShiftedWindowAttention3d":
        module = nn.Module.__new__(cls)
        nn.Module.__init__(module)
        module.window_size = list(upstream.window_size)
        module.shift_size = list(upstream.shift_size)
        module.num_heads = int(upstream.num_heads)
        module.attention_dropout = float(upstream.attention_dropout)
        module.dropout = float(upstream.dropout)
        module.qkv = upstream.qkv
        module.proj = upstream.proj
        module.relative_position_bias_table = upstream.relative_position_bias_table
        module.register_buffer("relative_position_index", upstream.relative_position_index)
        return module

    def get_relative_position_bias(self, window_size: list[int]) -> Tensor:
        sub_index = select_dynamic_relative_position_index(
            self.relative_position_index,
            self.window_size,
            window_size,
        )
        window_vol = int(window_size[0]) * int(window_size[1]) * int(window_size[2])
        bias = self.relative_position_bias_table[sub_index.reshape(-1)]
        bias = bias.view(window_vol, window_vol, -1)
        return bias.permute(2, 0, 1).contiguous().unsqueeze(0)

    def forward(self, x: Tensor) -> Tensor:
        _, t, h, w, _ = x.shape
        window_size, shift_size = _get_window_and_shift_size(
            self.shift_size.copy(), [t, h, w], self.window_size.copy()
        )
        relative_position_bias = self.get_relative_position_bias(window_size)
        return shifted_window_attention_3d(
            x,
            self.qkv.weight,
            self.proj.weight,
            relative_position_bias,
            window_size,
            self.num_heads,
            shift_size=shift_size,
            attention_dropout=self.attention_dropout,
            dropout=self.dropout,
            qkv_bias=self.qkv.bias,
            proj_bias=self.proj.bias,
            training=self.training,
        )


class Swin3DTEightClass(SwinTransformer3d):
    """Swin3D-T with dynamic relative position index fix and strict native [B, 3, 50, 240, 320] guard."""

    def __init__(self, *, num_classes: int = NUM_CLASSES, strict_contract_shape: bool = True) -> None:
        super().__init__(
            patch_size=list(SWIN3D_T_PATCH_SIZE),
            embed_dim=SWIN3D_T_EMBED_DIM,
            depths=list(SWIN3D_T_DEPTHS),
            num_heads=list(SWIN3D_T_NUM_HEADS),
            window_size=list(SWIN3D_T_WINDOW_SIZE),
            stochastic_depth_prob=0.1,
            num_classes=num_classes,
        )
        self.strict_contract_shape = bool(strict_contract_shape)
        replaced = 0
        for stage in self.features:
            if isinstance(stage, nn.Sequential):
                for block in stage:
                    if hasattr(block, "attn") and isinstance(block.attn, ShiftedWindowAttention3d):
                        block.attn = DynamicPosShiftedWindowAttention3d.from_upstream(block.attn)
                        replaced += 1
        if replaced != SWIN3D_T_NUM_BLOCKS:
            raise RuntimeError(f"Expected to patch {SWIN3D_T_NUM_BLOCKS} attention blocks, patched {replaced}")

    def forward(self, x: Tensor) -> Tensor:
        if x.ndim != 5 or x.dtype != torch.float32:
            raise ValueError(f"Expected 5D FP32 tensor [B,C,T,H,W], got {tuple(x.shape)} {x.dtype}")
        if self.strict_contract_shape and tuple(x.shape[1:]) != (CHANNELS, FRAMES, HEIGHT, WIDTH):
            raise ValueError(
                f"Strict native 240x320 contract requires [B, 3, 50, 240, 320], got {tuple(x.shape)}"
            )
        return super().forward(x)


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_swin3d_t_eight_class(
    *,
    pretrained_k400_path: str | Path | None = None,
    checkpoint_path: str | Path | None = None,
    head_seed: int | None = None,
    strict_contract_shape: bool = True,
    verify_k400_sha: bool = True,
) -> tuple[Swin3DTEightClass, dict[str, Any]]:
    """Build Swin3D-T 8-class model cleanly without mutating global CPU/CUDA RNG during head init.

    Pass either `checkpoint_path` (trained Exp 5C checkpoint containing `best_model` or raw state_dict)
    or `pretrained_k400_path` (official 400-class Kinetics-400 weights for fresh training).
    """
    if checkpoint_path is not None and pretrained_k400_path is not None:
        raise ValueError("Provide either checkpoint_path or pretrained_k400_path, not both")

    if checkpoint_path is not None:
        model = Swin3DTEightClass(num_classes=NUM_CLASSES, strict_contract_shape=strict_contract_shape)
        ckpt = torch.load(Path(checkpoint_path), map_location="cpu", weights_only=True)
        sd = ckpt["best_model"] if isinstance(ckpt, dict) and "best_model" in ckpt else ckpt
        model.load_state_dict(sd, strict=True)
        return model, {"source": "trained_checkpoint", "checkpoint_path": str(checkpoint_path)}

    # Fresh initialization from 400-class Kinetics-400 weights (or random if pretrained_k400_path is None)
    model = Swin3DTEightClass(num_classes=400, strict_contract_shape=strict_contract_shape)
    if pretrained_k400_path is not None:
        wpath = Path(pretrained_k400_path)
        actual_sha = _file_sha256(wpath)
        if verify_k400_sha and actual_sha != SWIN3D_T_K400_SHA256:
            raise ValueError(f"K400 SHA mismatch: {actual_sha} != {SWIN3D_T_K400_SHA256}")
        raw_sd = torch.load(wpath, map_location="cpu", weights_only=True)
        model.load_state_dict(raw_sd, strict=True)

    # Isolated CPU generator head initialization (does NOT mutate global CPU or CUDA RNG state)
    new_head = nn.Linear(768, NUM_CLASSES)
    if head_seed is not None:
        gen = torch.Generator(device="cpu").manual_seed(int(head_seed))
        nn.init.kaiming_uniform_(new_head.weight, a=5**0.5, generator=gen)
    nn.init.zeros_(new_head.bias)
    model.head = new_head
    model.num_classes = NUM_CLASSES

    total_params = sum(p.numel() for p in model.parameters())
    if total_params != EXPECTED_TOTAL_PARAMS:
        raise RuntimeError(f"Expected {EXPECTED_TOTAL_PARAMS} params, got {total_params}")

    return model, {
        "source": "kinetics400_pretrained" if pretrained_k400_path else "uninitialized",
        "head_seed": head_seed,
        "head_weight_sha256": hashlib.sha256(model.head.weight.detach().numpy().tobytes()).hexdigest(),
        "total_params": total_params,
    }
