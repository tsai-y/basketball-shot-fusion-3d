# Basketball Shot Recognition via 3D Transformer × 3D CNN Heterogeneous Fusion (`basketball-shot-fusion-3d`)

淡江大學人工智慧學系 畢業專題實驗（一）定案候選系統精簡倉。  
本倉收錄經完整跨場次雙種子確認與獨立唯讀複查定案之 **原生 `240×320` Section 3.1 前處理＋`Swin3D-T`（動態相對位置索引修正）× `R(2+1)D-18`（37 層凍結 BN3d 統計量）50:50 異質機率融合系統**，以及去耦合的獨立程式碼與核心研究報告。

> **完整實驗室稽核紀錄**：本倉為去耦合精簡展示／開發版（方便組員閱讀架構與專題二接續開發）；全數 60+ 單因子消融、256 個受保護稽核檔與完整歷程封存於原研究倉 [`tsai-y/basketball`](https://github.com/tsai-y/basketball)（分支 `research/video-action-baseline`，定稿 commit `b8964c7`）。

---

## 系統總體架構

![System Architecture](assets/system_architecture.svg)

- **專題（一）已完成驗證（左框實線）**：`50 幀原生 320×240 影片` → `Section 3.1 (Median3 + LAB L CLAHE)` → **`Swin3D-T` × `R(2+1)D-18`（50:50 Softmax 機率平均）** → `8 類投籃辨識（2p/3p/ft/mp × Miss/Make）與校準進球信心`。
- **專題（二）規劃（右框虛線）**：銜接 `Rim-ROI 實例分割遮罩`、模型校準（ECE）與獨立 `test` 一次封存評測、以及`圖文教學回看介面（UI）`。

---

## 核心成果總覽（嚴格跨 8 場未見比賽 Validation，`N = 1,547`，`test_run = false`）

在同一組 8 場、1,547 支驗證影片上，兩個訓練種子（`seed=20261024`、`seed=20261025`）的 50:50 異質融合均達到比雙 Swin（`CE 0.6340`、`Macro-F1 0.7390`）更低的未平滑八類 CE，並通過預先登錄 Macro-F1 門檻（`≥ 0.7390`）：

| 模型／融合系統（原生 `240×320` + Sec 3.1 + `LS=0.05`） | 8 類 Val CE ↓ | 4 類 / 條件 CE ↓ | 8 類 Acc ↑ | Macro-F1 ↑ | 衍生二元 Acc ↑ | Make AUC ↑ | Brier ↓ | Make ECE ↓ | 門檻裁定 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Swin3D-T s24` 單模（Exp 5C, Ep 12） | 0.6917 | 0.4478 / 0.2439 | 79.31% | 0.7301 | 91.92% | 0.9651 | 0.0647 | 0.0314 | — |
| `R(2+1)D-18 s24` 單模（Exp 7A, Ep 17） | **0.6078** | 0.4385 / 0.1692 | 82.29% | 0.7697 | **94.89%** | 0.9810 | **0.0434** | 0.0229 | A 回溯 PASS |
| **`Swin s24 + R(2+1)D s24`（異質 50:50）** | **0.5452** | **0.3799 / 0.1653** | **84.36%** | **0.7954** | 94.57% | **0.9822** | 0.0442 | 0.0247 | **B PASS** |
| `Swin3D-T s25` 單模（Exp 5C, Ep 8） | 0.7330 | 0.4753 / 0.2577 | 75.95% | 0.7061 | 90.11% | 0.9618 | 0.0745 | 0.0324 | — |
| `R(2+1)D-18 s25` 單模（Exp 7A, Ep 16） | **0.6912** | 0.4610 / 0.2302 | 77.50% | 0.7146 | 91.66% | 0.9705 | 0.0642 | 0.0481 | **A PASS** |
| **`Swin s25 + R(2+1)D s25`（異質 50:50）** | **0.6152** | **0.4106 / 0.2047** | **79.38%** | **0.7403** | 91.98% | **0.9753** | **0.0582** | 0.0343 | **B PASS** |
| 固定對照：`Swin s24 + Swin s25`（同質 50:50） | 0.6340 | 0.4178 / 0.2162 | 79.38% | 0.7390 | 92.05% | 0.9712 | 0.0611 | **0.0188** | 基準對照 |

- **誠實邊界聲明**：上述數據均屬兩個訓練種子於同一組 8 場 validation 之結果，獨立 15% `test` 嚴格封存零接觸（`test_run = false`）；準確率增益具種子差異（`s24 +4.98 pp`、`s25` 持平），且 `s25` Make ECE 較高（`0.0343` vs `0.0188`），對新比賽之最終泛化待專題（二）解封 `test` 一次評測。

---

## 目錄導覽（一對一對應簡報與管線）

```text
basketball-shot-fusion-3d/
├── README.md                          # 本頁：系統總覽、核心數據與執行說明
├── requirements.txt                   # 最小執行環境依賴
├── assets/
│   └── system_architecture.svg        # 專題一／二系統總體架構圖
├── docs/
│   ├── 01_METHOD_AND_PIPELINE.md      # 資料協議、Section 3.1、動態位置索引修正、BN3d 凍結與融合公式
│   ├── 02_EXP5C_SWIN3D.md             # 基礎演進、單因子消融與 Exp 5C 三階解析度雙種子突破
│   ├── 03_EXP7A_FUSION.md             # Exp 7A 雙種子跨架構比較、8 場明細、互補分析與複查勘誤
│   └── 04_ERROR_AND_INSTANCE.md       # YOLOv8n / Pilot-64 實例稽核、24 支單人盲評與專題二藍圖
└── src/
    ├── constants.py                   # 8 類標籤、正規化常數、官方 K400 權重 SHA-256 與門檻定義
    ├── preprocess.py                  # Section 3.1 (Median3+CLAHE)、Temporal50、空間增強與正規化
    ├── swin3d_t.py                    # 獨立版 Swin3D-T（含動態 3D 相對位置索引修正）
    ├── r2plus1d_18.py                 # 獨立版 R(2+1)D-18（含 37 層 BN3d 統計量凍結與逐位元核驗）
    ├── fusion_infer.py                # 單支影片 50:50 異質融合推論 CLI（與原倉 logits 誤差 0.00e+00）
    ├── evaluate_logits.py             # 唯讀驗證集 logits 四列表、Macro-F1/AUC/ECE 與 A/B 門檻重算
    └── train.py                       # 乾淨統一 FP32 確定性訓練入口（修正全域 RNG 隔離，含 --dry-run）
```

---

## 快速開始

### 1. 安裝依賴
```bash
pip install -r requirements.txt
```

### 2. 驗證環境、全域 RNG 清潔性與 37 層 BN3d 凍結（無需資料集）
```bash
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.train --arch swin3d_t --seed 20261025 --dry-run
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.train --arch r2plus1d_18 --seed 20261025 --dry-run
```

### 3. 單支影片 50:50 異質融合推論（與原倉封存 logits 逐位元一致）
```bash
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.fusion_infer \
  --video /path/to/shot_clip_320x240.mp4 \
  --swin-ckpt /path/to/exp5c_swin3d_t_best.pt \
  --cnn-ckpt /path/to/exp7a_r2plus1d_18_best.pt
```

### 4. 唯讀重算四列表、校準指標與 A／B 門檻（僅需 CPU）
```bash
python -m src.evaluate_logits \
  --swin-primary /path/to/swin_s25_per_clip_logits.jsonl \
  --cnn-primary  /path/to/cnn_s25_per_clip_logits.jsonl \
  --swin-other   /path/to/swin_s24_per_clip_logits.jsonl
```

### 5. 官方預訓練權重參考（不含於 Git，由 `torchvision` 官方提供）
- **`Swin3D-T` Kinetics-400**：`swin3d_t-7615ae03.pth`（SHA-256 `7615ae035996b65eb38dad437ae533d2dfcd36f9f89d28c0f0fa7bfb8e6b3130`）
- **`R(2+1)D-18` Kinetics-400**：`r2plus1d_18-91a641e6.pth`（SHA-256 `91a641e6c2ab531d1aca5f4321b4d802ec5c3babc15df855cdb6e39c6a1107c8`）

---

## 團隊資訊
- **系所**：淡江大學人工智慧學系
- **組員**：蔡勻凱、胡彥緯、謝文傑、羅錦陽
