"""Read-only 4-row validation logits evaluator & Comparison A / B gate adjudicator."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.common.constants import GATE_B_MACRO_F1_GE, GATE_B_VAL_CE_LT
from src.common.metrics import evaluate_probs, load_logits_jsonl, rescued_broken, softmax_probs


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only 4-row fusion evaluator on aligned validation logits")
    parser.add_argument("--swin-primary", type=Path, required=True, help="Same-seed Swin3D-T logits JSONL")
    parser.add_argument("--cnn-primary", type=Path, required=True, help="Same-seed R(2+1)D-18 logits JSONL")
    parser.add_argument("--swin-other", type=Path, required=True, help="Second-seed Swin3D-T logits JSONL (dual-Swin control)")
    args = parser.parse_args()

    swin_p_rows, swin_p_sha = load_logits_jsonl(args.swin_primary)
    cnn_p_rows, cnn_p_sha = load_logits_jsonl(args.cnn_primary)
    swin_o_rows, swin_o_sha = load_logits_jsonl(args.swin_other)

    swin_p_map = {r["video_id"]: r for r in swin_p_rows}
    swin_o_map = {r["video_id"]: r for r in swin_o_rows}
    aligned_swin_p, aligned_swin_o = [], []
    for r in cnn_p_rows:
        vid = r["video_id"]
        sp, so = swin_p_map[vid], swin_o_map[vid]
        for other in (sp, so):
            assert other["true_class_id"] == r["true_class_id"]
            assert other["true_binary"] == r["true_binary"]
            assert other["source_group"] == r["source_group"]
        aligned_swin_p.append(sp)
        aligned_swin_o.append(so)

    p_swin_p = softmax_probs(aligned_swin_p)
    p_cnn_p = softmax_probs(cnn_p_rows)
    p_swin_o = softmax_probs(aligned_swin_o)

    m_swin, pred_swin = evaluate_probs(p_swin_p, cnn_p_rows)
    m_cnn, pred_cnn = evaluate_probs(p_cnn_p, cnn_p_rows)
    m_het, pred_het = evaluate_probs(0.5 * p_swin_p + 0.5 * p_cnn_p, cnn_p_rows)
    m_hom, pred_hom = evaluate_probs(0.5 * p_swin_p + 0.5 * p_swin_o, cnn_p_rows)

    y_true = [int(r["true_class_id"]) for r in cnn_p_rows]
    report = {
        "aligned_clips": len(cnn_p_rows),
        "input_sha256": {"swin_primary": swin_p_sha, "cnn_primary": cnn_p_sha, "swin_other": swin_o_sha},
        "four_row_results": {
            "swin_single": m_swin,
            "cnn_single": m_cnn,
            "het_50_50": m_het,
            "hom_dual_swin_50_50": m_hom,
        },
        "gates": {
            "comparison_A_cnn_beats_same_seed_swin": bool(
                m_cnn["ce"] < m_swin["ce"] and m_cnn["macro_f1"] >= m_swin["macro_f1"]
            ),
            "comparison_B_het_beats_dual_swin_registered": bool(
                m_het["ce"] < GATE_B_VAL_CE_LT and m_het["macro_f1"] >= GATE_B_MACRO_F1_GE
            ),
        },
        "rescued_vs_broken_8c": {
            "het_vs_swin": rescued_broken(pred_het, pred_swin, y_true),
            "het_vs_cnn": rescued_broken(pred_het, pred_cnn, y_true),
            "het_vs_dual_swin": rescued_broken(pred_het, pred_hom, y_true),
        },
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
