# Swin3D-T 八類單頭模型（Exp 5C：原生 `240×320`＋動態位置索引修正）

本資料夾包含 **`Swin3D-T` 3D Transformer 單模** 的獨立實作、訓練入口、完整超參數配置、完訓檢查點雜湊與三階解析度實驗結果。

---

## 1. 檔案導覽與核心修正視覺化
- [`model.py`](model.py)：基於 Video Swin Transformer *(Liu et al., CVPR 2022)*，內建 `DynamicPosShiftedWindowAttention3d`（修正 `torchvision` 非預設空間視窗下 `24,980 / 25,600 (97.6%)` 相對位置索引錯位；原 400 類模型可嚴格載入 `185` 鍵，換頭後 `183` 個非頭張量逐值保留）、嚴格 `[B, 3, 50, 240, 320]` FP32 防呆與隔離 CPU generator 分類頭初始化。
- [`train.py`](train.py)：獨立 FP32 確定性訓練入口（含 `--dry-run` 驗收）。

![Swin3D-T Dynamic Relative Position Index Fix](../../assets/figures/fig3_swin3d_dynamic_relpos_fix.png)

---

## 2. 模型規格與訓練超參數（Exp 5C 正式定案設定）

| 項目 | 鎖定設定 |
| :--- | :--- |
| **骨幹架構** | `torchvision.models.video.swin3d_t`（`DynamicPosShiftedWindowAttention3d` 替換 12 個區塊） |
| **參數量 / 正規化** | `27,856,622`（全可訓練）、`29` 層 `LayerNorm`、`0` 層 `BatchNorm`、`12` 層 `StochasticDepth (0→0.1)` |
| **預訓練權重** | `Swin3D_T_Weights.KINETICS400_V1`（`swin3d_t-7615ae03.pth`，SHA-256 `7615ae03...6b3130`） |
| **分類頭** | `Linear(768, 8)`（零 bias，獨立 `head_seed = seed + 3000`） |
| **輸入與前處理** | 原生 `320×240` → Section 3.1（`Median3 + LAB L CLAHE(3×3, 0.8)`）→ 零縮放 `[B, 3, 50, 240, 320]` |
| **正規化統計量** | ImageNet `mean=(0.485, 0.456, 0.406)`、`std=(0.229, 0.224, 0.225)` |
| **最佳化器與精度** | 嚴格 FP32（AMP/TF32 關閉）、`Adam(lr=1e-4, betas=(0.9,0.999), eps=1e-8, wd=0)`、無 scheduler、梯度裁切 `1.0` |
| **批次與損失** | `micro=1`、`effective=16`（尾批 8，450 updates/epoch）；僅訓練 backward 使用 `LS=0.05` |
| **選模與早停** | 最多 30 輪、`patience=5`；以**最低完整未平滑八類 Val CE** 選模（同分取較早輪） |

---

## 3. 完訓結果與三階解析度突破（嚴格跨 8 場 Validation，`N = 1,547`）

### 3.1 Exp 5C 雙種子單模明細與同質雙 Swin 基準

| 種子／系統 | 最佳輪 / 總輪 | 8 類 Val CE ↓ | 4 類 / 條件 CE ↓ | 8 類 Acc ↑ | Macro-F1 ↑ | `mp` 區 (/214) | 衍生二元 Acc ↑ | Make AUC ↑ | Brier ↓ | Make ECE ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`s24`（`20261024`）** | Ep 12 / 17 | 0.691696 | 0.4478 / 0.2439 | 79.31% | 0.7301 | 92 | 91.92% | 0.9651 | 0.0647 | 0.0314 |
| **`s25`（`20261025`）** | Ep 8 / 13 | 0.733040 | 0.4753 / 0.2577 | 75.95% | 0.7061 | 116 | 90.11% | 0.9618 | 0.0745 | 0.0324 |
| **描述性兩 seed 平均** | — | **0.712368** | 0.4615 / 0.2508 | **77.63%** | **0.7181** | **104.0** | **91.01%** | **0.9635** | **0.0696** | **0.0319** |
| **同質雙 Swin 50:50（`s24+s25`）** | — | **0.634025** | 0.4178 / 0.2162 | **79.38%** | **0.7390** | 108 | **92.05%** | **0.9712** | **0.0611** | **0.0188** |

### 3.2 三階解析度演進總表（雙種子描述性平均）
![Exp 5C Three-Stage Resolution Upgrade](../../assets/figures/fig1_resolution_upgrade.png)

| 階段（`Swin3D-T` ＋ Section 3.1） | 8 類 CE ↓ | 8 類 Acc ↑ | Macro-F1 ↑ | `mp` 區域 (/214) | 衍生二元 Acc ↑ | Make AUC ↑ | Make ECE ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `120×160`（舊冠軍） | 0.8064 | 71.07% | 0.5932 | 38.0 | 86.97% | 0.9468 | 0.0469 |
| `224×224`＋`LS=0.05`（Exp 5A-2A） | 0.7804 | 74.56% | 0.6632 | 92.0 | 88.40% | 0.9515 | 0.0471 |
| **原生 `240×320`＋`LS=0.05`（Exp 5C）** | **0.7124** | **77.63%** | **0.7181** | **104.0** | **91.01%** | **0.9635** | **0.0319** |

- 單因子消融摘要（於 `120×160` 基準 `s24`）：`Exp 9`（條件雙頭 CE `0.8796`）、`Exp 3A`（LS `0.8440`，降 ECE 至 `0.0362` 但 Brier 略升）、`Exp 3B`（Cosine Arm 1 第 10 輪 train CE `0.2434`，兩臂最低 val CE `0.8747/0.8850`）、`Exp 4`（Stage 4 `LSTA+TSCI` 條件 CE `0.2884` 但 4 類 CE `0.5688`）；兩個替代池化方案（`Exp 5B` 測 224 空間殘差、`Exp 6A` 測原生時間注意力，各僅測 `s24`）均未達晉級門檻，因此保留平均池化。另 224→原生之 `mp` 命中平均 `+12` 支，兩 seed 方向不同（`s24 112→92`、`s25 72→116`）。

---

## 4. 封存權重與驗證 Logits SHA-256（原研究倉稽核對應）
- **`s24` checkpoint (`last.pt`)**：`efa4384979a7fbc99e2474e27c6e76e0feec7c50f08fa5acf38b7971692541bd`
  - `per_clip_logits.jsonl`：`06baa7df7094c7f040c584c4de2ad64d062ff951a1301fd5ef84596400e4c498`
- **`s25` checkpoint (`last.pt`)**：`10b34bec6e084350e5dc8541796a5351efffa50f1721d0dd5b05b235215b079a`
  - `per_clip_logits.jsonl`：`d9249888239c9668c4de275d64b73a1b45fd8f014cb6ba22a64644dc4493dbde`

---

## 5. 快速指令
```bash
# 單步確定性與全域 RNG 檢核（無需資料集）
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.swin3d_t.train --seed 20261025 --dry-run
```
