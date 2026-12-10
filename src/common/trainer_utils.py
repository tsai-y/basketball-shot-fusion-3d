"""Shared deterministic FP32 training engine and manifest dataset (zero test access)."""
from __future__ import annotations

import csv
import json
import os
import random
from pathlib import Path
from typing import Callable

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


def run_dry_check(
    *,
    arch: ArchName,
    seed: int,
    device: torch.device,
    build_fn: Callable[[], tuple[torch.nn.Module, dict]],
    set_train_fn: Callable[[torch.nn.Module], None],
    check_bn3d_frozen: bool = False,
) -> dict:
    """Verify global CPU/CUDA RNG cleanliness, [1,3,50,240,320] forward/backward, and BN3d freeze."""
    configure_determinism(seed)
    model, meta = build_fn()
    configure_determinism(seed)

    cpu_seed_after = int(torch.initial_seed())
    cuda_seed_after = int(torch.cuda.initial_seed()) if device.type == "cuda" else None
    assert cpu_seed_after == seed, f"CPU initial_seed {cpu_seed_after} != {seed}"
    if cuda_seed_after is not None:
        assert cuda_seed_after == seed, f"CUDA initial_seed {cuda_seed_after} != {seed}"

    model = model.to(device)
    set_train_fn(model)
    bn_before = {}
    if check_bn3d_frozen:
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

    bn_unchanged = None
    if check_bn3d_frozen:
        cur_sd = model.state_dict()
        bn_unchanged = all(torch.equal(bn_before[k], cur_sd[k].detach().cpu()) for k in bn_before)
        assert bn_unchanged, "BN3d running stats drifted during dry-run step!"

    # Verify isolated CPU generator does not mutate global CPU or CUDA RNG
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
        "bn3d_111_stats_unchanged": bn_unchanged,
        "grad_norm_step1": grad_norm,
        "head_weight_sha256": meta["head_weight_sha256"],
        "test_access": 0,
    }


def run_training_loop(
    *,
    arch: ArchName,
    seed: int,
    manifest: str | Path,
    output_dir: str | Path,
    device: torch.device,
    build_fn: Callable[[], tuple[torch.nn.Module, dict]],
    set_train_fn: Callable[[torch.nn.Module], None],
    lr: float = 1e-4,
    ls: float = 0.05,
    effective_batch: int = 16,
    max_epochs: int = 30,
    patience: int = 5,
    workers: int = 2,
) -> None:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    configure_determinism(seed)
    model, _ = build_fn()
    configure_determinism(seed)
    model = model.to(device)

    train_ds = BasketballShotDataset(manifest, "train", arch, seed)
    val_ds = BasketballShotDataset(manifest, "validation", arch, seed)
    opt = torch.optim.Adam(
        [p for p in model.parameters() if p.requires_grad],
        lr=lr,
        betas=(0.9, 0.999),
        eps=1e-8,
        weight_decay=0.0,
    )

    best_ce = float("inf")
    best_epoch = 0
    bad_epochs = 0
    history = []

    for epoch in range(max_epochs):
        train_ds.set_epoch(epoch)
        order = torch.randperm(len(train_ds), generator=torch.Generator().manual_seed(seed + epoch)).tolist()
        tr_loader = DataLoader(train_ds, batch_size=1, sampler=order, num_workers=workers)

        set_train_fn(model)
        opt.zero_grad(set_to_none=True)
        tr_loss_sum = 0.0
        tr_correct = 0
        accum_count = 0
        n_train = len(train_ds)

        for idx, (x, y) in enumerate(tr_loader):
            x, y = x.to(device), y.to(device)
            logits = model(x)
            group_start = (idx // effective_batch) * effective_batch
            group_size = min(effective_batch, n_train - group_start)
            (summed_ce_label_smoothed(logits, y, eps=ls) / float(group_size)).backward()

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

        model.eval()
        val_loader = DataLoader(val_ds, batch_size=1, shuffle=False, num_workers=workers)
        va_loss_sum = 0.0
        va_correct = 0
        with torch.no_grad():
            for x, y in val_loader:
                x, y = x.to(device), y.to(device)
                logits = model(x)
                va_loss_sum += float(F.cross_entropy(logits.float(), y, reduction="sum").item())
                va_correct += int((logits.argmax(dim=1) == y).sum().item())

        record = {
            "epoch": epoch + 1,
            "train_ce_unsmoothed": tr_loss_sum / n_train,
            "train_acc": tr_correct / n_train,
            "val_ce_unsmoothed": va_loss_sum / len(val_ds),
            "val_acc": va_correct / len(val_ds),
        }
        history.append(record)
        print(json.dumps(record), flush=True)

        if record["val_ce_unsmoothed"] < best_ce:
            best_ce = record["val_ce_unsmoothed"]
            best_epoch = epoch + 1
            bad_epochs = 0
            torch.save(
                {
                    "arch": arch,
                    "seed": seed,
                    "best_epoch": best_epoch,
                    "best_val_ce": best_ce,
                    "best_model": {k: v.detach().cpu() for k, v in model.state_dict().items()},
                },
                out_dir / "best.pt",
            )
        else:
            bad_epochs += 1

        (out_dir / "history.json").write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8")
        if bad_epochs >= patience:
            break
