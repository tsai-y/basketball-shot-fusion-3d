# R(2+1)D-18 純 3D CNN 八類單頭模型（原生 `240×320`＋固定 37 層 BN3d 統計量）

本資料夾包含 **`R(2+1)D-18` 時空分解 3D CNN 單模**（原研究倉編號 `Exp 7A`）的獨立實作、訓練入口、完整超參數配置、BN3d 凍結驗證、歷史雙種子成績與檢查點雜湊。所有影像尺寸皆採 **高 × 寬（Height × Width）** 表示。

---

## 1. 檔案導覽
- [`model.py`](model.py)：基於 PyTorch 官方 `torchvision.models.video.r2plus1d_18`（Tran et al., CVPR 2018），嚴格鎖定 `[B, 3, 50, 240, 320]` FP32 輸入、繞開會裁切成 `112×112` 的 `weights.transforms()`、強制 37 層 `BatchNorm3d` 統計量凍結（affine `weight/bias` 保留可訓）並提供 `verify_bn3d_stats_unchanged` 111 張量逐位元檢查。
- [`train.py`](train.py)：獨立 FP32 確定性訓練入口（已修正原倉全域 RNG 殘留問題，含 `--dry-run` 驗收）。

---

## 2. 模型規格與訓練超參數（Exp 7A 正式定案設定）

| 項目 | 鎖定設定 |
| :--- | :--- |
| **骨幹架構** | `torchvision.models.video.r2plus1d_18`（2D 空間卷積＋1D 時間卷積分解，結尾 `AdaptiveAvgPool3d`） |
| **參數量** | `31,304,229`（全可訓練，含 BN3d affine `weight/bias`） |
| **預訓練權重** | `R2Plus1D_18_Weights.KINETICS400_V1`（`r2plus1d_18-91a641e6.pth`，126,162,996 bytes，SHA-256 `91a641e6...1107c8`） |
| **分類頭** | `Linear(512, 8)`（零 bias，獨立 `head_seed = seed + 3000`：`s24` SHA `7a36a2f1...`、`s25` SHA `0137763c...`） |
| **BN3d 凍結策略** | 37 層 `BatchNorm3d` 每次 `train()` 後強制設回 `eval()`，鎖定 K400 `running_mean / running_var / num_batches_tracked`（111/111 完訓逐位元不變） |
| **正規化統計量** | R(2+1)D K400 `mean=(0.43216, 0.394666, 0.37645)`、`std=(0.22803, 0.22145, 0.216989)`（僅套用一次） |
| **最佳化器與精度** | 嚴格 FP32（AMP/TF32 關閉）、`Adam(lr=1e-4, betas=(0.9,0.999), eps=1e-8, wd=0)`、無 scheduler、梯度裁切 `1.0` |
| **批次與資源** | `micro=1`、`effective=16`（尾批 8，450 updates/epoch）；RTX 5070 Ti 峰值顯存已配置 `10.06 GiB`／已保留 `12.15 GiB`，約 72 分鐘/輪 |
| **損失與選模** | 僅訓練 backward 使用 `LS=0.05`；最多 30 輪、`patience=5`；以**最低完整未平滑八類 Val CE** 選模 |

---

## 3. 歷史雙種子單模成績（固定 8 個來源群組 Validation，`N = 1,547`）

> *註：表內數值來自原研究倉歷史封存結果；這 8 組來源群組已反覆用於開發與選模（`test_run = false`）。因本倉 [`train.py`](train.py) 已修正原倉 `s25` 全域 RNG 偏差，以本倉重訓之結果不保證與表內歷史數值逐位元相同。*

| 種子 | 最佳輪 / 總輪 (Updates) | 8 類 Val CE ↓ | 4 類 / 條件 CE ↓ | 8 類 Acc ↑ | Macro-F1 ↑ | `mp` 區 (/214) | 衍生二元 Acc ↑ | Make AUC ↑ | Brier ↓ | Make ECE ↓ | 比較 A（vs 同 seed Swin） |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`s24`（`20261024`）** | Ep 17 / 22 (9,900) | **0.607788** | 0.4385 / 0.1692 | **82.29%** | **0.7697** | 109 | **94.89%** | **0.9810** | **0.0434** | **0.0229** | PASS（回溯，`-0.0839 / +0.0396`） |
| **`s25`（`20261025`）** | Ep 16 / 21 (9,450) | **0.691172** | 0.4610 / 0.2302 | **77.50%** | **0.7146** | 111 | **91.66%** | **0.9705** | **0.0642** | 0.0481 | **PASS（`-0.0419 / +0.0085`）** |
| **描述性兩 seed 平均** | — | **0.649480** | 0.4498 / 0.1997 | **79.90%** | **0.7421** | 110.0 | **93.28%** | **0.9758** | **0.0538** | 0.0355 | 2/2 優於同 seed Swin |

- **兩次訓練觀察到的差距揭露**：`CNN s25` Ep 16 相較 `CNN s24` Ep 17 之主要落差來自 `3p1` 類別召回由 `156/173` 降至 `87/173`（`3p1→mp1` 由 `10` 支增至 `49` 支），且 Make 10-bin ECE 偏高（`0.0481`）。（次要觀察：`s25` Ep 19 有較高 Acc `79.83%`／CE `0.692350`，依契約嚴格不選模。）
- **原倉全域 RNG 勘誤與本倉修正**：原倉兩架構於 `s24 / s25` 之資料順序、增強與分類頭種子皆按次配對，惟因共用 `configure()` 致 Python/NumPy 與 Torch CPU 全域種子皆為 `20261024`、CUDA RNG 記錄各次分類頭種子 `20264024`（`s24`）與 `20264025`（`s25`）；`CNN s25` 偏離該次全域種子計畫，影響大小未知。本倉 [`train.py`](train.py) 已全面改用執行期 `seed` 與獨立 CPU generator。

---

## 4. 封存權重與驗證 Logits SHA-256（原研究倉稽核對應）
- **`s24` checkpoint (`last.pt`)**：`dea1cde796401259efe12f745a96d1b52398a7692194e6f84594af7b436a0dbc`
  - `per_clip_logits.jsonl`：`4bffa465a32236cd5f960cd6e40acb7e80b6847b47a739dd7e69a98cf2ac27b2`
- **`s25` checkpoint (`last.pt`)**：`bead2832e428a42b43a12f6cb8fbdc25046f4d5065f693303e84706598c3e5c2`
  - `per_clip_logits.jsonl`：`71964be7a68f0e75d51a75c382250e61af25373b68f65e88193ce9af992e91d8`

---

## 5. 快速指令
```bash
# 單步確定性、全域 RNG 清潔性與 37 層 BN3d 凍結檢核（無需資料集）
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.r2plus1d_18.train --seed 20261025 --dry-run
```
