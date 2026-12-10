# 方法論與系統管線說明（Method & Engineering Pipeline）

本文件整理本專題定案候選系統的資料協議、前處理、兩大 3D 模型核心工程改造、評估指標定義與 50:50 融合公式，內容皆直接對應 `src/` 程式碼。

---

## 1. 資料集與嚴格跨場次評估協議
- **資料集**：Basketball-51 八類細粒度投籃資料集（`labelrev1` 修訂清單），類別固定順序：
  `["2p0", "2p1", "3p0", "3p1", "ft0", "ft1", "mp0", "mp1"]`（尾碼 `0 = Miss`、`1 = Make`）。
- **嚴格 `70:15:15` 跨場次切分**：
  - `Train`：35 場比賽（`7,192` 支片段）
  - `Validation`：8 場未見比賽（`1,547` 支片段：`v113, v123, v149, v152, v153, v154, v165, v168`，反覆用於選模）
  - `Test`：所列主線實驗未執行 `test` 評測（`test_run = false`）；專案早期曾接觸既有 `test`（詳見原倉 `PROGRESS.md`），系統凍結後規劃以未參與開發之新場次進行獨立評估（如沿用既有 `test`，將揭露其歷史使用紀錄）。
- **為何拒絕片段隨機切分？**：陰性對照顯示，片段隨機切分使 43 場皆跨 train/validation（兩組 validation 僅 `267/1,547` 支重疊），`ACA` Val CE 自 `1.0621` 降至 `0.9390`，但 `mp1` 區域命中仍僅 `2/91`，無法評估未見場次。

---

## 2. 輸入前處理與增強管線（`src/common/preprocess.py`）
1. **50 幀時間取樣（`Temporal50`）**：
   - 驗證／推論：確定性均勻取樣 $t_i = \lfloor i(N-1)/49 \rfloor$。
   - 訓練：端點保留分層抽樣（固定第 `0` 與 `N-1` 幀，中間 48 段各以 SHA-256 拒絕取樣抽 1 幀）。
2. **Section 3.1 畫質前處理（於原生 `320×240` BGR 執行）**：
   - `cv2.medianBlur(ksize=3)` 去雜訊 → 轉 `LAB` 色彩空間 → 僅對亮度通道 `L` 套用 `CLAHE(tileGridSize=(3,3), clipLimit=0.8)` → 轉回 `BGR → RGB`。
   - **原生 `240×320` 零縮放、零裁切**：完整保留 4:3 球場幾何與三分線／籃框視野。
3. **整段同步空間增強（僅訓練）**：
   - 50 幀共用同一組 SHA-256 派生參數：水平翻轉（`p=0.5`）＋ 輕度亮度／對比／飽和度微調（`[0.95, 1.05]`）。
4. **架構專屬單次正規化**：
   - 縮放至 FP32 `[0, 1]` 後僅套用一次各自 Kinetics-400 預訓練統計量：
     - `Swin3D-T`：`mean = (0.485, 0.456, 0.406)`、`std = (0.229, 0.224, 0.225)`
     - `R(2+1)D-18`：`mean = (0.43216, 0.394666, 0.37645)`、`std = (0.22803, 0.22145, 0.216989)`（**嚴格繞開**會裁切成 `112×112` 的 `R2Plus1D_18_Weights.transforms()`）。

---

## 3. 兩大 3D 模型核心工程改造

### 3.1 `Swin3D-T` 動態 3D 相對位置索引修正（`src/swin3d_t/model.py`）
- **上游問題**：`torchvision` 原生 `ShiftedWindowAttention3d` 在特徵圖小於預設視窗 `(8, 7, 7)` 時，直接取 `relative_position_index[:N, :N]` 前綴切片；當空間維度小於 `(7, 7)`（例如 `120×160` 之 Stage 3 `(8, 4, 5)`），內部步長 `(49, 7, 1)` 失效，導致 **`24,980 / 25,600`（97.6%）** 相對位置索引錯位。
- **修正方案**：`DynamicPosShiftedWindowAttention3d` 依實際視窗 `(w_d, w_h, w_w)` 計算每個 token 在原 `(8, 7, 7)` 格點中的平坦座標 `t * 49 + h * 7 + w`，對原 `[392, 392]` 索引矩陣同步選取行列子矩陣：
  - 原 400 類模型可嚴格載入 `185` 鍵，換分類頭後 `183` 個非頭張量逐值保留。
  - 完整 `(8, 7, 7)` 視窗下輸出與梯度誤差均為 **`0.0`**。

### 3.2 `R(2+1)D-18` 37 層 `BN3d` 統計量凍結策略（`src/r2plus1d_18/model.py`）
- **來源**：PyTorch 官方 `torchvision.models.video.r2plus1d_18`（Tran et al., CVPR 2018），離線載入鎖定 K400 400 類權重（`strict=True`）後更換為零 bias 的 `Linear(512, 8)`（`31,304,229` 參數）。
- **為何凍結 BN 統計量？**：在原生 `240×320 × 50 幀` 嚴格 FP32 下，16 GiB GPU 僅能執行 `microbatch = 1`（梯度累積 16 模擬 `effective = 16`）。單片 microbatch 無法提供有效 batch 統計量，因此每次進入 `train()` 後均強制將全部 **37 層 `BatchNorm3d`** 切回 `eval()` 鎖住 K400 的 `running_mean / running_var / num_batches_tracked`，同時保留 affine `weight / bias` 可訓練。完訓後 `best_model` 與最終 `model` 共 111 個張量皆驗證逐位元不變。

---

## 4. 評估口徑、誤差拆解與 50:50 融合（`src/swin3d_plus_r2plus1d/`）
- **訓練損失 vs. 選模指標**：僅訓練 backward 使用 Label Smoothing（$\varepsilon = 0.05$）；驗證與早停（`patience = 5`）一律使用**未平滑八類交叉熵**，同分取較早輪。
- **8 類 CE 精確加法拆解**：
  $$\mathcal{L}_{8\text{c}} = \mathcal{L}_{4\text{type}} + \mathcal{L}_{\text{outcome}\mid\text{type}}$$
  其中 4 類類型機率為同區域 Miss/Make 機率加總，用以精準區分掉分來自「投籃區域」或「進球判定」。
- **衍生二元口徑**：
  - 二元準確率：由 8 類 `argmax` 映射為 Miss / Make。
  - Make ROC-AUC、AP、Brier 與 10-bin ECE：由四個 Make 類別機率加總 $P(\text{Make}) = \sum_{c \in \{\text{2p1, 3p1, ft1, mp1}\}} p_c$ 計算。
- **等權 50:50 異質機率融合**：
  $$\mathbf{p}_{\text{het}} = 0.5\,\operatorname{softmax}(\mathbf{z}_{\text{Swin}}) + 0.5\,\operatorname{softmax}(\mathbf{z}_{\text{R(2+1)D}})$$
  先各自 `softmax` 再平均，避免跨架構 logit 尺度差異且零額外調參權重。

---

## 5. 本精簡倉的訓練確定性修正（`src/common/trainer_utils.py`）
在原倉 `Exp 7A-s25` 唯讀複查中，發現共用 `gpu_readiness.configure()` 仍保留 `SEED=20261024` 且 `fork_rng(devices=[])` 使 CUDA RNG 記錄 `head_seed=20264025`（屬全域 RNG 契約偏差，未影響已報告分數）。本倉各模型訓練入口（`src/swin3d_t/train.py`、`src/r2plus1d_18/train.py`）已全面修正：
1. `configure_determinism(seed)` 明確以當次執行 `seed` 設定 Python、NumPy、Torch CPU 與 Torch CUDA RNG。
2. `src/swin3d_t/model.py` 與 `src/r2plus1d_18/model.py` 改用獨立 CPU `torch.Generator(device="cpu").manual_seed(head_seed)` 初始化分類頭，**完全不更動全域 CPU／CUDA RNG 狀態**（可透過 `--dry-run` 直接驗證）。
