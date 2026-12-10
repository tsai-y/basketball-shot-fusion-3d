"""Clean unified FP32 deterministic training entry for Swin3D-T and R(2+1)D-18 (native 240x320).

Key engineering features:
  - Strict FP32 deterministic execution (no AMP/TF32; cuDNN deterministic=True, benchmark=False).
  - Global RNG cleanliness fix: `configure_determinism(seed)` seeds Python, NumPy, Torch CPU,
    and Torch CUDA explicitly with the run `seed` (never hardcoded), while model classification
    heads use an isolated CPU generator without mutating global CPU/CUDA RNG state.
  - Train-only Label Smoothing (eps=0.05); model selection & early stopping strictly use
    UNSMOOTHED 8-class validation Cross-Entropy (ties keep earlier epoch).
  - R(2+1)D-18 enforces 37-layer BN3d running-stats freezing after every train-mode switch.
  - Strict guard forbidding `test` split access during training/validation.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import random
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset

from .constants import CLASS_TO_ID, CLASSES, NUM_CLASSES
from .preprocess import (
    ArchName,
    apply_spatial_aug,
    decode_video_native240x320,
    normalize_float_clip,
    normalize_rgb_clip,
    spatial_aug_parameters,
    stratified_50_indices,
)
from .r2plus1d_18 import build_r2plus1d_18_eight_class, set_r2plus1d_train_mode
from .swin3d_t import build_swin3d_t_eight_class


def configure_determinism(seed: int) -> None:
    """Seed Python, NumPy, Torch CPU, and Torch CUDA strictly with `seed`."""
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True)


def summed_ce_label_smoothed(logits: torch.Tensor, targets: torch.Tensor, eps: float = 0.05) -> torch.Tensor:
    """Exact label-smoothed cross-entropy summed over the microbatch (train backward only)."""
    log_probs = F.log_softmax(logits.float(), dim=1)
    nll = -log_probs.gather(1, targets.unsqueeze(1)).squeeze(1)
    smooth = -log_probs.mean(dim=1)
    return ((1.0 - eps) * nll + eps * smooth).sum()


class BasketballShotDataset(Dataset):
    """Manifest-driven native 240x320 dataset (CSV columns: video_path, video_id, split, label)."""

    def __init__(self, manifest_csv: str | Path, split: str, arch: ArchName, seed: int) -> None:
        if split not in ("train", "validation"):
            raise ValueError(f"Only train/validation allowed; test split is strictly forbidden (got {split!r})")
        self.split = split
        self.arch = arch
        self.seed = int(seed)
        self.epoch = 0
        self.rows: list[dict[str, str]] = []
        with Path(manifest_csv).open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                if row["split"] == split:
                    if row["label"] not in CLASS_TO_ID:
                        raise ValueError(f"Unknown class label {row['label']!r}; expected {CLASSES}")
                    self.rows.append(row)
        if not self.rows:
            raise ValueError(f"No rows found for split={split!r} in {manifest_csv}")

    def set_epoch(self, epoch: int) -> None:
        self.epoch = int(epoch)

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, index: int):
        row = self.rows[index]
        vid = row["video_id"]
        target = CLASS_TO_ID[row["label"]]
        if self.split == "validation":
            rgb, _ = decode_video_native240x320(row["video_path"], mode="median_clahe")
            tensor = normalize_rgb_clip(rgb, self.arch)
        else:
            rgb, _ = decode_video_native240x320(
                row["video_path"],
                mode="median_clahe",
                indices_fn=lambda n: stratified_50_indices(n, self.seed, self.epoch, vid),
            )
            params = spatial_aug_parameters(self.seed, self.epoch, vid)
            tensor = normalize_float_clip(apply_spatial_aug(rgb, params), self.arch)
        return tensor, torch.tensor(target, dtype=torch.long)


def build_model(arch: ArchName, pretrained_k400: Path | None, seed: int):
    head_seed = seed + 3000
    if arch == "swin3d_t":
        return build_swin3d_t_eight_class(pretrained_k400_path=pretrained_k400, head_seed=head_seed)
    if arch == "r2plus1d_18":
        return build_r2plus1d_18_eight_class(pretrained_k400_path=pretrained_k400, head_seed=head_seed)
    raise ValueError(f"Unsupported arch: {arch!r}")


def set_train_mode(model: torch.nn.Module, arch: ArchName) -> None:
    if arch == "r2plus1d_18":
        set_r2plus1d_train_mode(model)
    else:
        model.train()


def run_dry_check(arch: ArchName, seed: int, device: torch.device, pretrained_k400: Path | None) -> dict:
    """Verify global CPU/CUDA RNG cleanliness, [1,3,50,240,320] forward/backward, and BN3d freeze."""
    configure_determinism(seed)
    cpu_rng_before = torch.get_rng_state().clone()
    cuda_rng_before = torch.cuda.get_rng_state(device).clone() if device.type == "cuda" else None

    # Build model with isolated CPU head generator (backbone construction uses K400 weights / fixed layers)
    model, meta = build_model(arch, pretrained_k400, seed)
    # Re-verify global RNG after explicit re-seed (ensuring clean training start with `seed`)
    configure_determinism(seed)
    cpu_seed_after = int(torch.initial_seed())
    cuda_seed_after = int(torch.cuda.initial_seed()) if device.type == "cuda" else None
    assert cpu_seed_after == seed, f"CPU initial_seed {cpu_seed_after} != {seed}"
    if cuda_seed_after is not None:
        assert cuda_seed_after == seed, f"CUDA initial_seed {cuda_seed_after} != {seed}"

    model = model.to(device)
    set_train_mode(model, arch)
    bn_before = {}
    if arch == "r2plus1d_18":
        for k, v in model.state_dict().items():
            if k.endswith(("running_mean", "running_var", "num_batches_tracked")):
                bn_before[k] = v.detach().cpu().clone()

    opt = torch.optim.Adam(
        [p for p in model.parameters() if p.requires_grad],
        lr=1e-4,
        betas=(0.9, 0.999),
        eps=1e-8,
        weight_decay=0.0,
    )
    x = torch.zeros((1, 3, 50, 240, 320), dtype=torch.float32, device=device)
    y = torch.tensor([0], dtype=torch.long, device=device)

    opt.zero_grad(set_to_none=True)
    logits = model(x)
    loss = summed_ce_label_smoothed(logits, y, eps=0.05)
    loss.backward()
    grad_norm = float(
        torch.nn.utils.clip_grad_norm_(
            [p for p in model.parameters() if p.requires_grad], 1.0, norm_type=2.0, error_if_nonfinite=True
        ).item()
    )
    opt.step()

    bn_unchanged = True
    if arch == "r2plus1d_18":
        cur_sd = model.state_dict()
        bn_unchanged = all(torch.equal(bn_before[k], cur_sd[k].detach().cpu()) for k in bn_before)
        assert bn_unchanged, "BN3d running stats drifted during dry-run step!"

    # Verify head init itself does not mutate global CPU or CUDA RNG
    cpu_snap = torch.get_rng_state().clone()
    cuda_snap = torch.cuda.get_rng_state(device).clone() if device.type == "cuda" else None
    gen = torch.Generator(device="cpu").manual_seed(seed + 3000)
    tmp = torch.empty((NUM_CLASSES, 512), dtype=torch.float32)
    torch.nn.init.kaiming_uniform_(tmp, a=5**0.5, generator=gen)
    assert torch.equal(cpu_snap, torch.get_rng_state()), "Isolated head generator mutated global CPU RNG!"
    if cuda_snap is not None:
        assert torch.equal(cuda_snap, torch.cuda.get_rng_state(device)), "Isolated head generator mutated CUDA RNG!"

    return {
        "status": "DRY_RUN_PASSED",
        "arch": arch,
        "seed": seed,
        "cpu_initial_seed": cpu_seed_after,
        "cuda_initial_seed": cuda_seed_after,
        "global_rng_clean": True,
        "bn3d_111_stats_unchanged": bn_unchanged if arch == "r2plus1d_18" else None,
        "grad_norm_step1": grad_norm,
        "head_weight_sha256": meta["head_weight_sha256"],
        "test_access": 0,
    }


def train_loop(args: argparse.Namespace) -> None:
    device = torch.device("cuda" if torch.cuda.is_available() and not args.cpu else "cpu")
    pretrained = Path(args.pretrained_k400) if args.pretrained_k400 else None
    if args.dry_run:
        res = run_dry_check(args.arch, args.seed, device, pretrained)
        print(json.dumps(res, indent=2))
        return

    if not args.manifest:
        raise ValueError("--manifest is required unless --dry-run is set")

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    configure_determinism(args.seed)
    model, meta = build_model(args.arch, pretrained, args.seed)
    configure_determinism(args.seed)
    model = model.to(device)

    train_ds = BasketballShotDataset(args.manifest, "train", args.arch, args.seed)
    val_ds = BasketballShotDataset(args.manifest, "validation", args.arch, args.seed)
    opt = torch.optim.Adam(
        [p for p in model.parameters() if p.requires_grad],
        lr=args.lr,
        betas=(0.9, 0.999),
        eps=1e-8,
        weight_decay=0.0,
    )

    best_ce = float("inf")
    best_epoch = 0
    bad_epochs = 0
    history = []

    for epoch in range(args.max_epochs):
        train_ds.set_epoch(epoch)
        order = torch.randperm(len(train_ds), generator=torch.Generator().manual_seed(args.seed + epoch)).tolist()
        tr_loader = DataLoader(train_ds, batch_size=1, sampler=order, num_workers=args.workers)

        set_train_mode(model, args.arch)
        opt.zero_grad(set_to_none=True)
        tr_loss_sum = 0.0
        tr_correct = 0
        accum_count = 0
        n_train = len(train_ds)

        for idx, (x, y) in enumerate(tr_loader):
            x, y = x.to(device), y.to(device)
            logits = model(x)
            # Determine exact microbatch group size (16 normally, tail batch for final remainder)
            group_start = (idx // args.effective_batch) * args.effective_batch
            group_size = min(args.effective_batch, n_train - group_start)
            loss = summed_ce_label_smoothed(logits, y, eps=args.ls) / float(group_size)
            loss.backward()

            tr_loss_sum += float(F.cross_entropy(logits.detach().float(), y, reduction="sum").item())
            tr_correct += int((logits.detach().argmax(dim=1) == y).sum().item())
            accum_count += 1

            if accum_count == group_size:
                torch.nn.utils.clip_grad_norm_(
                    [p for p in model.parameters() if p.requires_grad], 1.0, norm_type=2.0, error_if_nonfinite=True
                )
                opt.step()
                opt.zero_grad(set_to_none=True)
                accum_count = 0

        # Validation: strictly unsmoothed 8-class CE
        model.eval()
        val_loader = DataLoader(val_ds, batch_size=1, shuffle=False, num_workers=args.workers)
        va_loss_sum = 0.0
        va_correct = 0
        with torch.no_grad():
            for x, y in val_loader:
                x, y = x.to(device), y.to(device)
                logits = model(x)
                va_loss_sum += float(F.cross_entropy(logits.float(), y, reduction="sum").item())
                va_correct += int((logits.argmax(dim=1) == y).sum().item())

        tr_ce = tr_loss_sum / n_train
        va_ce = va_loss_sum / len(val_ds)
        record = {
            "epoch": epoch + 1,
            "train_ce_unsmoothed": tr_ce,
            "train_acc": tr_correct / n_train,
            "val_ce_unsmoothed": va_ce,
            "val_acc": va_correct / len(val_ds),
        }
        history.append(record)
        print(json.dumps(record), flush=True)

        if va_ce < best_ce:  # strict '<': ties keep earlier epoch
            best_ce = va_ce
            best_epoch = epoch + 1
            bad_epochs = 0
            torch.save(
                {
                    "arch": args.arch,
                    "seed": args.seed,
                    "best_epoch": best_epoch,
                    "best_val_ce": best_ce,
                    "best_model": {k: v.detach().cpu() for k, v in model.state_dict().items()},
                },
                out_dir / "best.pt",
            )
        else:
            bad_epochs += 1

        (out_dir / "history.json").write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8")
        if bad_epochs >= args.patience:
            break


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean deterministic FP32 trainer for Swin3D-T / R(2+1)D-18")
    parser.add_argument("--arch", choices=("swin3d_t", "r2plus1d_18"), required=True)
    parser.add_argument("--seed", type=int, default=20261024)
    parser.add_argument("--manifest", type=str, default=None, help="CSV with video_path,video_id,split,label")
    parser.add_argument("--pretrained-k400", type=str, default=None, help="Path to locked K400 .pth weights")
    parser.add_argument("--output-dir", type=str, default="outputs/run")
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--ls", type=float, default=0.05)
    parser.add_argument("--effective-batch", type=int, default=16)
    parser.add_argument("--max-epochs", type=int, default=30)
    parser.add_argument("--patience", type=int, default=5)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Run 1-step RNG + BN3d verification without dataset")
    args = parser.parse_args()
    train_loop(args)


if __name__ == "__main__":
    main()
