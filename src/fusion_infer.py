"""Read-only 50:50 heterogeneous probability fusion inference CLI (Swin3D-T + R(2+1)D-18).

Pipeline:
  1. Decode native 320x240 video -> deterministic uniform 50 frames -> Section 3.1 (Median3 + LAB CLAHE).
  2. Normalize separately for Swin3D-T (ImageNet mean/std) and R(2+1)D-18 (K400 mean/std).
  3. Compute 8-class logits with each frozen best checkpoint, apply softmax per model, then average 50:50:
       p_het = 0.5 * softmax(z_swin) + 0.5 * softmax(z_r2plus1d)
  4. Report 8-class prediction (argmax), derived binary Make/Miss, and Make probability sum.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
import torch.nn.functional as F

from .constants import CLASS_TO_BINARY, CLASSES, MAKE_INDICES
from .preprocess import decode_video_native240x320, normalize_rgb_clip
from .r2plus1d_18 import build_r2plus1d_18_eight_class
from .swin3d_t import build_swin3d_t_eight_class


def infer_single_video(
    video_path: str | Path,
    swin_model: torch.nn.Module,
    cnn_model: torch.nn.Module,
    device: torch.device,
) -> dict:
    rgb, meta = decode_video_native240x320(video_path, mode="median_clahe")
    x_swin = normalize_rgb_clip(rgb, "swin3d_t").unsqueeze(0).to(device)
    x_cnn = normalize_rgb_clip(rgb, "r2plus1d_18").unsqueeze(0).to(device)

    with torch.no_grad():
        z_swin = swin_model(x_swin).float().cpu()[0]
        z_cnn = cnn_model(x_cnn).float().cpu()[0]
        p_swin = F.softmax(z_swin, dim=0)
        p_cnn = F.softmax(z_cnn, dim=0)
        p_het = 0.5 * p_swin + 0.5 * p_cnn

    def _summarize(probs: torch.Tensor, logits: torch.Tensor | None = None) -> dict:
        pred_id = int(probs.argmax().item())
        out = {
            "pred_class_id": pred_id,
            "pred_class": CLASSES[pred_id],
            "pred_binary": "Make" if CLASS_TO_BINARY[pred_id] == 1 else "Miss",
            "prob_make_sum": float(probs[list(MAKE_INDICES)].sum().item()),
            "probs": {CLASSES[i]: round(float(probs[i].item()), 6) for i in range(len(CLASSES))},
        }
        if logits is not None:
            out["logits"] = [float(v) for v in logits.tolist()]
        return out

    return {
        "video_path": str(video_path),
        "video_meta": meta,
        "swin3d_t": _summarize(p_swin, z_swin),
        "r2plus1d_18": _summarize(p_cnn, z_cnn),
        "fusion_50_50": _summarize(p_het),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="50:50 heterogeneous fusion inference (Swin3D-T + R(2+1)D-18)")
    parser.add_argument("--video", type=str, required=True, help="Path to a 320x240 basketball shot clip (.mp4)")
    parser.add_argument("--swin-ckpt", type=str, required=True, help="Trained Exp 5C Swin3D-T checkpoint (.pt)")
    parser.add_argument("--cnn-ckpt", type=str, required=True, help="Trained Exp 7A R(2+1)D-18 checkpoint (.pt)")
    parser.add_argument("--cpu", action="store_true", help="Force CPU inference")
    parser.add_argument("--out-json", type=str, default=None, help="Optional path to save JSON output")
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() and not args.cpu else "cpu")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True)

    swin_model, _ = build_swin3d_t_eight_class(checkpoint_path=args.swin_ckpt)
    cnn_model, _ = build_r2plus1d_18_eight_class(checkpoint_path=args.cnn_ckpt)
    swin_model.to(device).eval()
    cnn_model.to(device).eval()

    result = infer_single_video(args.video, swin_model, cnn_model, device)
    payload = json.dumps(result, indent=2, ensure_ascii=False)
    if args.out_json:
        Path(args.out_json).write_text(payload + "\n", encoding="utf-8")
    print(payload)


if __name__ == "__main__":
    main()
