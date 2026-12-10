"""Read-only evaluation metrics (8c CE decomposition, Macro-F1, ties-aware AUC/AP, Brier, 10-bin ECE)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from scipy.stats import rankdata

from .constants import CLASS_TO_BINARY, MAKE_INDICES


def _ap_ties(labels: np.ndarray, scores: np.ndarray) -> float:
    order = np.argsort(-scores, kind="mergesort")
    s = scores[order]
    l = labels[order]
    distinct = np.where(np.diff(s))[0]
    thresh = np.r_[distinct, len(s) - 1]
    tps = np.cumsum(l)[thresh]
    fps = (1 + thresh) - tps
    prec = tps / (tps + fps)
    rec = tps / tps[-1]
    rec_prev = np.r_[0.0, rec[:-1]]
    return float(np.sum((rec - rec_prev) * prec))


def binary_ranking_calibration(y_bin: list[int], p_make: list[float]) -> dict[str, float]:
    y = np.asarray(y_bin, dtype=np.int64)
    p = np.asarray(p_make, dtype=np.float64)
    ranks = rankdata(p, method="average")
    n_pos = int(y.sum())
    n_neg = len(y) - n_pos
    roc_auc = float((ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))
    brier = float(np.mean((p - y) ** 2))
    ece = 0.0
    for b in range(10):
        lo, hi = b / 10.0, (b + 1) / 10.0
        mask = (p >= lo) & (p <= hi) if b == 9 else (p >= lo) & (p < hi)
        if mask.any():
            ece += float(mask.sum() / len(y)) * float(abs(y[mask].mean() - p[mask].mean()))
    return {
        "roc_auc": roc_auc,
        "ap_make": _ap_ties(y, p),
        "ap_miss": _ap_ties(1 - y, 1 - p),
        "brier_score": brier,
        "ece_10bin": ece,
    }


def macro_f1(cm: list[list[int]]) -> tuple[float, list[float]]:
    k = len(cm)
    f1s = []
    for c in range(k):
        tp = cm[c][c]
        fp = sum(cm[r][c] for r in range(k)) - tp
        fn = sum(cm[c][j] for j in range(k)) - tp
        denom = 2 * tp + fp + fn
        f1s.append((2 * tp / denom) if denom > 0 else 0.0)
    return float(sum(f1s) / k), f1s


def load_logits_jsonl(path: Path) -> tuple[list[dict], str]:
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    ids = [r["video_id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Duplicate video_ids detected in {path}")
    return rows, sha


def softmax_probs(rows: list[dict]) -> np.ndarray:
    logits = torch.tensor([r["logits"] for r in rows], dtype=torch.float64)
    return F.softmax(logits, dim=1).numpy()


def evaluate_probs(probs: np.ndarray, meta_rows: list[dict]) -> tuple[dict, list[int]]:
    n = len(meta_rows)
    probs_c = np.clip(probs, 1e-12, 1.0)
    cm8 = [[0] * 8 for _ in range(8)]
    loss_sum = 0.0
    t4_loss_sum = 0.0
    preds8, preds_bin, p_make_list, y_bin_list = [], [], [], []

    for i, r in enumerate(meta_rows):
        y8 = int(r["true_class_id"])
        yb = int(r["true_binary"])
        yt = y8 // 2
        p = probs_c[i]
        loss_sum += float(-np.log(p[y8]))
        tp = np.clip(np.array([p[2 * t] + p[2 * t + 1] for t in range(4)], dtype=np.float64), 1e-12, 1.0)
        t4_loss_sum += float(-np.log(tp[yt]))
        pred8 = int(np.argmax(probs[i]))
        cm8[y8][pred8] += 1
        preds8.append(pred8)
        preds_bin.append(CLASS_TO_BINARY[pred8])
        p_make_list.append(float(sum(probs[i][idx] for idx in MAKE_INDICES)))
        y_bin_list.append(yb)

    ce = loss_sum / n
    t4_ce = t4_loss_sum / n
    mf1, f1_per_class = macro_f1(cm8)
    metrics = {
        "n": n,
        "ce": ce,
        "t4_ce": t4_ce,
        "cond_ce": ce - t4_ce,
        "acc8": sum(p == r["true_class_id"] for p, r in zip(preds8, meta_rows)) / n,
        "macro_f1": mf1,
        "f1_per_class": f1_per_class,
        "mp_zone": sum(r["true_class_id"] in (6, 7) and p in (6, 7) for p, r in zip(preds8, meta_rows)),
        "mp0": sum(r["true_class_id"] == 6 and p == 6 for p, r in zip(preds8, meta_rows)),
        "mp1": sum(r["true_class_id"] == 7 and p == 7 for p, r in zip(preds8, meta_rows)),
        "mp_to_2p": sum(r["true_class_id"] in (6, 7) and p in (0, 1) for p, r in zip(preds8, meta_rows)),
        "2p_to_mp": sum(r["true_class_id"] in (0, 1) and p in (6, 7) for p, r in zip(preds8, meta_rows)),
        "bin_acc": sum(pb == tb for pb, tb in zip(preds_bin, y_bin_list)) / n,
        "cal": binary_ranking_calibration(y_bin_list, p_make_list),
    }
    return metrics, preds8


def rescued_broken(pred_a: list[int], pred_b: list[int], y_true: list[int]) -> dict[str, int]:
    ok_a = [a == y for a, y in zip(pred_a, y_true)]
    ok_b = [b == y for b, y in zip(pred_b, y_true)]
    rescued = sum(a and not b for a, b in zip(ok_a, ok_b))
    broken = sum(not a and b for a, b in zip(ok_a, ok_b))
    return {"rescued": rescued, "broken": broken, "net": rescued - broken}
