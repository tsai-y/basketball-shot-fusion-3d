"""Standalone R(2+1)D-18 8-class model with 37-layer BN3d running-stats freezing."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import torch
from torch import Tensor, nn
from torchvision.models.video import r2plus1d_18

from src.common.constants import CHANNELS, FRAMES, HEIGHT, NUM_CLASSES, R2PLUS1D_18_K400_SHA256, WIDTH

EXPECTED_BN3D_COUNT = 37
EXPECTED_TOTAL_PARAMS = 31_304_229


class R2Plus1D18EightClass(nn.Module):
    """R(2+1)D-18 8-class wrapper enforcing strict [B, 3, 50, 240, 320] FP32 input contract."""

    def __init__(self, *, num_classes: int = NUM_CLASSES, strict_contract_shape: bool = True) -> None:
        super().__init__()
        self.strict_contract_shape = bool(strict_contract_shape)
        self.backbone = r2plus1d_18(weights=None)
        if num_classes != 400:
            self.backbone.fc = nn.Linear(512, num_classes)

    def forward(self, x: Tensor) -> Tensor:
        if x.ndim != 5 or x.dtype != torch.float32:
            raise ValueError(f"Expected 5D FP32 tensor [B,C,T,H,W], got {tuple(x.shape)} {x.dtype}")
        if self.strict_contract_shape and tuple(x.shape[1:]) != (CHANNELS, FRAMES, HEIGHT, WIDTH):
            raise ValueError(
                f"Strict native 240x320 contract requires [B, 3, 50, 240, 320], got {tuple(x.shape)}"
            )
        return self.backbone(x)


def bn3d_modules(model: nn.Module) -> list[nn.BatchNorm3d]:
    return [m for m in model.modules() if isinstance(m, nn.BatchNorm3d)]


def freeze_bn3d_running_stats(model: nn.Module) -> None:
    """Freeze all 37 BN3d running stats (eval mode) while keeping affine weight/bias trainable."""
    bns = bn3d_modules(model)
    if len(bns) != EXPECTED_BN3D_COUNT:
        raise RuntimeError(f"Expected {EXPECTED_BN3D_COUNT} BatchNorm3d layers, found {len(bns)}")
    for m in bns:
        m.eval()
        if m.weight is None or not m.weight.requires_grad or m.bias is None or not m.bias.requires_grad:
            raise RuntimeError("BN3d affine weight/bias must remain trainable")


def set_r2plus1d_train_mode(model: nn.Module) -> None:
    """Enter train mode and immediately re-freeze all 37 BN3d running statistics."""
    model.train()
    freeze_bn3d_running_stats(model)


def verify_bn3d_stats_unchanged(
    model_state_dict: dict[str, Tensor],
    reference_k400_state_dict: dict[str, Tensor],
) -> tuple[bool, int]:
    """Verify all 37 BN3d layers (111 tensors) match the reference K400 checkpoint bitwise."""
    bn_keys = sorted(
        k for k in reference_k400_state_dict if k.endswith(("running_mean", "running_var", "num_batches_tracked"))
    )
    if len(bn_keys) != EXPECTED_BN3D_COUNT * 3:
        raise ValueError(f"Expected {EXPECTED_BN3D_COUNT * 3} BN stat keys, found {len(bn_keys)}")
    mismatches = [
        k for k in bn_keys if not torch.equal(reference_k400_state_dict[k].cpu(), model_state_dict[f"backbone.{k}"].cpu())
    ]
    return len(mismatches) == 0, len(mismatches)


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_r2plus1d_18_eight_class(
    *,
    pretrained_k400_path: str | Path | None = None,
    checkpoint_path: str | Path | None = None,
    head_seed: int | None = None,
    strict_contract_shape: bool = True,
    verify_k400_sha: bool = True,
) -> tuple[R2Plus1D18EightClass, dict[str, Any]]:
    if checkpoint_path is not None and pretrained_k400_path is not None:
        raise ValueError("Provide either checkpoint_path or pretrained_k400_path, not both")

    if checkpoint_path is not None:
        model = R2Plus1D18EightClass(num_classes=NUM_CLASSES, strict_contract_shape=strict_contract_shape)
        ckpt = torch.load(Path(checkpoint_path), map_location="cpu", weights_only=True)
        sd = ckpt["best_model"] if isinstance(ckpt, dict) and "best_model" in ckpt else ckpt
        model.load_state_dict(sd, strict=True)
        freeze_bn3d_running_stats(model)
        return model, {"source": "trained_checkpoint", "checkpoint_path": str(checkpoint_path)}

    model = R2Plus1D18EightClass(num_classes=400, strict_contract_shape=strict_contract_shape)
    if pretrained_k400_path is not None:
        wpath = Path(pretrained_k400_path)
        actual_sha = _file_sha256(wpath)
        if verify_k400_sha and actual_sha != R2PLUS1D_18_K400_SHA256:
            raise ValueError(f"K400 SHA mismatch: {actual_sha} != {R2PLUS1D_18_K400_SHA256}")
        raw_sd = torch.load(wpath, map_location="cpu", weights_only=True)
        model.backbone.load_state_dict(raw_sd, strict=True)

    new_fc = nn.Linear(512, NUM_CLASSES)
    if head_seed is not None:
        gen = torch.Generator(device="cpu").manual_seed(int(head_seed))
        nn.init.kaiming_uniform_(new_fc.weight, a=5**0.5, generator=gen)
    nn.init.zeros_(new_fc.bias)
    model.backbone.fc = new_fc

    freeze_bn3d_running_stats(model)
    total_params = sum(p.numel() for p in model.parameters())
    if total_params != EXPECTED_TOTAL_PARAMS:
        raise RuntimeError(f"Expected {EXPECTED_TOTAL_PARAMS} params, got {total_params}")

    return model, {
        "source": "kinetics400_pretrained" if pretrained_k400_path else "uninitialized",
        "head_seed": head_seed,
        "head_weight_sha256": hashlib.sha256(model.backbone.fc.weight.detach().numpy().tobytes()).hexdigest(),
        "bn3d_count": EXPECTED_BN3D_COUNT,
        "total_params": total_params,
    }
