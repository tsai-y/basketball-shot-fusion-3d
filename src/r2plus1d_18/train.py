"""Standalone FP32 deterministic training entry for R(2+1)D-18 (Exp 7A, native 240x320, frozen BN3d)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from src.common.trainer_utils import run_dry_check, run_training_loop
from .model import build_r2plus1d_18_eight_class, set_r2plus1d_train_mode


def main() -> None:
    parser = argparse.ArgumentParser(description="Train R(2+1)D-18 8-class model (native 240x320, frozen BN3d)")
    parser.add_argument("--seed", type=int, default=20261025)
    parser.add_argument("--manifest", type=str, default=None, help="CSV with video_path,video_id,split,label")
    parser.add_argument("--pretrained-k400", type=str, default=None, help="Path to locked r2plus1d_18-91a641e6.pth")
    parser.add_argument("--output-dir", type=str, default="outputs/r2plus1d_18")
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--ls", type=float, default=0.05)
    parser.add_argument("--effective-batch", type=int, default=16)
    parser.add_argument("--max-epochs", type=int, default=30)
    parser.add_argument("--patience", type=int, default=5)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Verify RNG cleanliness, BN3d freeze, and 1-step grad")
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() and not args.cpu else "cpu")
    pretrained = Path(args.pretrained_k400) if args.pretrained_k400 else None
    build_fn = lambda: build_r2plus1d_18_eight_class(pretrained_k400_path=pretrained, head_seed=args.seed + 3000)

    if args.dry_run:
        res = run_dry_check(
            arch="r2plus1d_18",
            seed=args.seed,
            device=device,
            build_fn=build_fn,
            set_train_fn=set_r2plus1d_train_mode,
            check_bn3d_frozen=True,
        )
        print(json.dumps(res, indent=2))
        return

    if not args.manifest:
        raise ValueError("--manifest is required unless --dry-run is set")

    run_training_loop(
        arch="r2plus1d_18",
        seed=args.seed,
        manifest=args.manifest,
        output_dir=args.output_dir,
        device=device,
        build_fn=build_fn,
        set_train_fn=set_r2plus1d_train_mode,
        lr=args.lr,
        ls=args.ls,
        effective_batch=args.effective_batch,
        max_epochs=args.max_epochs,
        patience=args.patience,
        workers=args.workers,
    )


if __name__ == "__main__":
    main()
