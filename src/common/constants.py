"""Shared constants, class definitions, and verified audit lineage metadata."""
from __future__ import annotations

CLASSES: tuple[str, ...] = ("2p0", "2p1", "3p0", "3p1", "ft0", "ft1", "mp0", "mp1")
NUM_CLASSES: int = len(CLASSES)
CLASS_TO_ID: dict[str, int] = {name: idx for idx, name in enumerate(CLASSES)}
CLASS_TO_BINARY: dict[int, int] = {idx: idx % 2 for idx in range(NUM_CLASSES)}

MAKE_INDICES: tuple[int, ...] = (1, 3, 5, 7)
MISS_INDICES: tuple[int, ...] = (0, 2, 4, 6)
SHOT_TYPE_NAMES: tuple[str, ...] = ("2p", "3p", "ft", "mp")

# Native broadcast input contract (zero resize, zero crop)
FRAMES: int = 50
HEIGHT: int = 240
WIDTH: int = 320
CHANNELS: int = 3

# Architecture-specific Kinetics-400 / ImageNet normalization (applied once after [0, 1] scaling)
MEAN_SWIN3D: tuple[float, float, float] = (0.485, 0.456, 0.406)
STD_SWIN3D: tuple[float, float, float] = (0.229, 0.224, 0.225)

MEAN_R2PLUS1D: tuple[float, float, float] = (0.43216, 0.394666, 0.37645)
STD_R2PLUS1D: tuple[float, float, float] = (0.22803, 0.22145, 0.216989)

# Locked official torchvision Kinetics-400 pretrained weight references
SWIN3D_T_K400_URL: str = "https://download.pytorch.org/models/swin3d_t-7615ae03.pth"
SWIN3D_T_K400_SHA256: str = "7615ae035996b65eb38dad437ae533d2dfcd36f9f89d28c0f0fa7bfb8e6b3130"

R2PLUS1D_18_K400_URL: str = "https://download.pytorch.org/models/r2plus1d_18-91a641e6.pth"
R2PLUS1D_18_K400_SHA256: str = "91a641e6c2ab531d1aca5f4321b4d802ec5c3babc15df855cdb6e39c6a1107c8"

# Pre-registered validation gate thresholds (from Exp 7A cross-seed confirmation contract)
DUAL_SWIN_FULL_VAL_CE: float = 0.6340251956690773
DUAL_SWIN_FULL_MACRO_F1: float = 0.7390067492342894
GATE_B_VAL_CE_LT: float = 0.634025
GATE_B_MACRO_F1_GE: float = 0.7390
