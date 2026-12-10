"""R(2+1)D-18 8-class model (Exp 7A, native 240x320, 37-layer BN3d running stats frozen)."""
from .model import (
    R2Plus1D18EightClass,
    build_r2plus1d_18_eight_class,
    freeze_bn3d_running_stats,
    set_r2plus1d_train_mode,
    verify_bn3d_stats_unchanged,
)

__all__ = [
    "R2Plus1D18EightClass",
    "build_r2plus1d_18_eight_class",
    "freeze_bn3d_running_stats",
    "set_r2plus1d_train_mode",
    "verify_bn3d_stats_unchanged",
]
