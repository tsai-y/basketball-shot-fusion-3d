# Basketball Shot Recognition via 3D Transformer × 3D CNN Heterogeneous Fusion (`basketball-shot-fusion-3d`)

淡江大學人工智慧學系 畢業專題實驗（一）候選系統精簡倉。  
本倉採 **「依模型分資料夾」** 設計：每個模型與融合系統皆有獨立資料夾，內部直接收錄 **解耦程式碼＋完整訓練超參數＋歷史實驗成績 `README.md`**，方便組員與委員瀏覽。

> **完整實驗室稽核紀錄**：原研究倉 [`tsai-y/basketball`](https://github.com/tsai-y/basketball)（分支 `research/video-action-baseline`，定稿 commit `b8964c7`）完整封存歷次單因子消融、256 受保護稽核檔與完整歷程。  
> **影像尺寸標示規範**：本倉所有影像尺寸一律採 **高 × 寬（Height × Width）**，原片尺寸為 `240×320`。

---

## 系統總體架構

![System Architecture](assets/system_architecture.svg)

- **專題（一）已完成驗證（左框實線）**：`原生 240×320（高 × 寬）50 幀影片` → `原尺寸中位數濾波與局部對比增強（3×3 Median + LAB L CLAHE）` → **`Swin3D-T` × `R(2+1)D-18`（50:50 Softmax 機率平均）** → `輸出 8 類投籃預測與衍生進球機率，並評估其校準程度`。
- **專題（二）規劃（右框虛線）**：先核對雙架構全域亂數並保留新場次供最終獨立評估（如沿用既有 `test` 將揭露歷史紀錄）；分三階段測試全畫面搭配出手者／籃框／場線區域遮罩定位（定位不確定時回退全畫面）、檢討進球機率校準並建置回看介面（選配人工查核之視覺語言摘要），以及在取得教練回饋前提下比較情境式排序與固定排序。

---

## 各模型與系統資料夾直達入口（程式＋超參數＋實驗結果）

| 資料夾 | 內容定位 | 獨立程式 | 內含結果與參數報告 |
| :--- | :--- | :--- | :--- |
| **[`src/swin3d_t/`](src/swin3d_t/)** | **模型一：3D Transformer（`Swin3D-T`）**<br>原生 `240×320`＋動態 3D 相對位置索引修正 | `model.py`、`train.py` | [`src/swin3d_t/README.md`](src/swin3d_t/README.md)<br>（27.86M 參數、輸入規格演進、`s24/s25` 與雙 Swin 基準） |
| **[`src/r2plus1d_18/`](src/r2plus1d_18/)** | **模型二：時空分解 3D CNN（`R(2+1)D-18`）**<br>原生 `240×320`＋固定 37 層預訓練 BN 統計量 | `model.py`、`train.py` | [`src/r2plus1d_18/README.md`](src/r2plus1d_18/README.md)<br>（31.30M 參數、111 張量凍結核驗、`s24/s25` 單模與 RNG 修正） |
| **[`src/swin3d_plus_r2plus1d/`](src/swin3d_plus_r2plus1d/)** | **候選系統：異質 50:50 機率融合與單片系統雛形**<br>`Swin3D-T` × `R(2+1)D-18` 跨架構系統比較與本機展示伺服器 | `infer.py`、`evaluate.py`、`demo_app.py` | [`src/swin3d_plus_r2plus1d/README.md`](src/swin3d_plus_r2plus1d/README.md)<br>（雙種子四列表、8 組來源差值、救回/弄錯分析與單片展示介面） |
| **[`src/common/`](src/common/)** | **共用管線核心**<br>原尺寸前處理、50 幀抽樣、空間增強、指標與訓練引擎 | `constants.py`、`preprocess.py`、`metrics.py`、`trainer_utils.py` | 全架構共用、零重複程式碼 |
| **[`docs/`](docs/)** | **方法論、誤差稽核、簡報、4 人中文講稿與 Q&A 手卡** | — | [`01_METHOD_AND_PIPELINE.md`](docs/01_METHOD_AND_PIPELINE.md)、[`02_ERROR_AND_INSTANCE.md`](docs/02_ERROR_AND_INSTANCE.md)、[`PRESENTATION_CONTENT_27SLIDES_ZH.md`](docs/PRESENTATION_CONTENT_27SLIDES_ZH.md)、[`QA_SPEAKER_CHEATSHEET.md`](docs/QA_SPEAKER_CHEATSHEET.md)、[`Capstone_I_Oral_Defense_27Slides_v4_5.pptx`](docs/Capstone_I_Oral_Defense_27Slides_v4_5.pptx)、[`Capstone_I_Oral_Defense_27Slides_v4_5.pdf`](docs/Capstone_I_Oral_Defense_27Slides_v4_5.pdf) |

---

## 核心成果總覽（固定 8 組來源代碼 Validation，`N = 1,547`，`test_run = false`）

| 模型／融合系統（原生 `240×320`＋原尺寸中位數濾波與局部對比增強＋訓練 `LS=0.05`） | 8 類 Val CE ↓ | 4 類 / 條件 CE ↓ | 8 類 Acc ↑ | Macro-F1 ↑ | 衍生二元 Acc ↑ | Make AUC ↑ | Brier ↓ | Make ECE ↓ | 門檻裁定 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Swin3D-T s24` 單模（Ep 12） | 0.6917 | 0.4478 / 0.2439 | 79.31% | 0.7301 | 91.92% | 0.9651 | 0.0647 | 0.0314 | — |
| `R(2+1)D-18 s24` 單模（Ep 17） | **0.6078** | 0.4385 / 0.1692 | 82.29% | 0.7697 | **94.89%** | 0.9810 | **0.0434** | 0.0229 | A 回溯 PASS |
| **`Swin s24 + R(2+1)D s24`（異質 50:50）** | **0.5452** | **0.3799 / 0.1653** | **84.36%** | **0.7954** | 94.57% | **0.9822** | 0.0442 | 0.0247 | **B PASS** |
| `Swin3D-T s25` 單模（Ep 8） | 0.7330 | 0.4753 / 0.2577 | 75.95% | 0.7061 | 90.11% | 0.9618 | 0.0745 | 0.0324 | — |
| `R(2+1)D-18 s25` 單模（Ep 16） | **0.6912** | 0.4610 / 0.2302 | 77.50% | 0.7146 | 91.66% | 0.9705 | 0.0642 | 0.0481 | **A PASS** |
| **`Swin s25 + R(2+1)D s25`（異質 50:50）** | **0.6152** | **0.4106 / 0.2047** | **79.38%** | **0.7403** | 91.98% | **0.9753** | **0.0582** | 0.0343 | **B PASS** |
| 固定對照：`Swin s24 + Swin s25`（同質 50:50） | 0.6340 | 0.4178 / 0.2162 | 79.38% | 0.7390 | 92.05% | 0.9712 | 0.0611 | **0.0188** | 基準對照 |
| 事後參照：`R(2+1)D s24 + R(2+1)D s25`（同質 50:50，post hoc） | 0.5862 | 0.4093 / 0.1769 | 83.26% | 0.7827 | 94.83% | 0.9814 | 0.0466 | 0.0522 | 事後補列 |

> **程式與歷史成績對應提醒**：表中成績均來自原研究倉（`tsai-y/basketball`）封存之歷史訓練結果；本展示倉的訓練入口（`src/*/train.py`）已修正原倉 `s25` 全域 RNG 偏差（詳見 [`docs/01_METHOD_AND_PIPELINE.md`](docs/01_METHOD_AND_PIPELINE.md) §5），因此以本倉重訓不保證與表中歷史數值逐位元相同（推論入口載入原倉鎖定權重之輸出經實測誤差為 `0.00e+00`）。  
> **誠實邊界與評估歷史聲明**：主線分類結果來自依檔名來源代碼分組（合併位元重複之 `v160 / v166` 後共 50 組）之同一組 8 個驗證群組、1,547 支影片；這八組已反覆用於開發與選模，且本地未附獨立比賽對戰表逐一核實來源代碼。所列主線實驗未執行 `test` 評測（`test_run = false`），惟專案早期曾接觸既有 `test`（詳見原倉 `PROGRESS.md`）。兩組異質融合的進球 10-bin ECE 皆高於雙 Swin，且準確率增益具種子差異（`s24 +4.98 pp`、`s25` 持平）；事後補列之雙 CNN 等權融合（`CE 0.5862 / Acc 83.26%`）介於兩組異質融合之間（僅 `s24` 異質融合全面勝出，雙 CNN 之進球 ECE 則升至 `0.0522`）；泛化能力仍待系統凍結後以未參與開發之新場次再確認。

---

## 快速開始

```bash
pip install -r requirements.txt

# 1. 各模型單步確定性與全域 RNG / BN3d 凍結檢核（無需資料集）
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.swin3d_t.train --seed 20261025 --dry-run
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.r2plus1d_18.train --seed 20261025 --dry-run

# 2. 單支影片 50:50 異質融合推論（載入原倉封存權重，與封存 logits 誤差 0.00e+00）
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.swin3d_plus_r2plus1d.infer \
  --video /path/to/shot_clip_240x320.mp4 \
  --swin-ckpt /path/to/swin3d_t_best.pt \
  --cnn-ckpt /path/to/r2plus1d_18_best.pt

# 3. 唯讀重算四列表、校準指標與 A/B 門檻（僅需 CPU）
python -m src.swin3d_plus_r2plus1d.evaluate \
  --swin-primary /path/to/swin_s25_per_clip_logits.jsonl \
  --cnn-primary  /path/to/cnn_s25_per_clip_logits.jsonl \
  --swin-other   /path/to/swin_s24_per_clip_logits.jsonl
```

---

## 關鍵視覺結果（300 DPI，固定 8 組來源代碼 Validation）

### 1. 雙種子跨 8 組驗證來源 CE 對比
![Dual-Seed Per-Group Validation CE](assets/figures/fig2_exp7a_dual_seed_per_game.png)

### 2. 事後選取之 `s24` 驗證片段 50:50 融合救回實例（`v165`，真值 `mp1`）
![Single Clip 50:50 Fusion Rescue](assets/figures/fig4_single_clip_fusion_rescue.png)

### 3. 專題（一）單片辨識與回播系統雛形實測（`Demo App v1.1.1`，對應簡報 P22）
![Single-Clip Recognition Prototype](docs/demo_screenshots_v1_1_1/03_live_case02_fusion.png)

- **功能範圍**：支援預切驗證片播放、離線封存預測（`Offline Demo`）與單片雙模型 FP32 即時推論（`Live Inference`）、三分支切換（`Fusion 50:50` / `Swin3D-T` / `R(2+1)D-18`）與匿名編號真值揭曉；嚴格限定 1,547 支 validation 白名單，不接觸測試集。
- **推論耗時**：於 RTX 5070 Ti 逐支實測 16 支（八類各二）平均 **`0.45 s/clip`**（不含首次載入雙模型權重）；上圖 `Case 02 / CLIP-0340` 單次實測 `0.379 s`（首次載入 `1.97 s`），兩單模皆誤判但融合以 `mp1 32.4%` 成功救回（四類進球合計 `64.0%`）。
- **資料授權聲明**：為尊重 Basketball-51 原始影片授權，本公開倉不含任何 `.mp4` 影片、權重檔或內嵌影片之單檔離線展示檔；批次片庫篩選與教練計時實驗保留至專題（二）。

---

## 參考文獻與資料來源（References）
1. **Basketball-51（資料集來源）**：S. R. Shakya, C. Zhang, and Z. Zhou, *"Basketball-51: A Video Dataset for Activity Recognition in the Basketball Game,"* *Computer Science & Information Technology (CS & IT)*, vol. 11, no. 7, pp. 141–153, May 2021. doi: `10.5121/csit.2021.110712`.
2. **ACA-Net**：Y. Zhang, F. Zhang, Y. Zhou, and X. Xu, *"ACA-Net: Adaptive Context-Aware Network for Basketball Action Recognition,"* *Frontiers in Neurorobotics*, vol. 18, Art. no. 1471327, Sept. 2024. doi: `10.3389/fnbot.2024.1471327`.
3. **Video Swin Transformer (`Swin3D-T`)**：Z. Liu, J. Ning, Y. Cao, Y. Wei, Z. Zhang, S. Lin, and H. Hu, *"Video Swin Transformer,"* in *Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR)*, 2022, pp. 3202–3211.
4. **`R(2+1)D` (`R(2+1)D-18`)**：D. Tran, H. Wang, L. Torresani, J. Ray, Y. LeCun, and M. Paluri, *"A Closer Look at Spatiotemporal Convolutions for Action Recognition,"* in *Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR)*, 2018, pp. 6450–6459.
5. **Kinetics-400**：W. Kay et al., *"The Kinetics Human Action Video Dataset,"* *arXiv preprint arXiv:1705.06950*, 2017.
6. **Label Smoothing**：C. Szegedy, V. Vanhoucke, S. Ioffe, J. Shlens, and Z. Wojna, *"Rethinking the Inception Architecture for Computer Vision,"* in *Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR)*, 2016, pp. 2818–2826.
7. **CLAHE**：K. Zuiderveld, *"Contrast Limited Adaptive Histogram Equalization,"* in *Graphics Gems IV*, P. S. Heckbert, Ed. Academic Press, 1994, pp. 474–485.
8. **Ultralytics YOLOv8**：G. Jocher, A. Chaurasia, and J. Qiu, *Ultralytics YOLOv8*, 2023. [Online]. Available: https://github.com/ultralytics/ultralytics
9. **ByteTrack**：Y. Zhang, P. Sun, Y. Jiang, D. Yu, F. Weng, Z. Yuan, P. Luo, W. Liu, and X. Wang, *"ByteTrack: Multi-Object Tracking by Associating Every Detection Box,"* in *Proc. European Conf. Computer Vision (ECCV)*, 2022, pp. 1–21.
10. **C3D**：D. Tran, L. Bourdev, R. Fergus, L. Torresani, and M. Paluri, *"Learning Spatiotemporal Features with 3D Convolutional Networks,"* in *Proc. IEEE Int. Conf. Computer Vision (ICCV)*, 2015, pp. 4489–4497.

---

## 團隊資訊
- **系所**：淡江大學人工智慧學系
- **指導教授**：陳子家（Prof. Tzu-Chia Chen）
- **組員與口試分工（依報告棒次）**：
  - **第 1 棒｜謝文傑（Wen-Chieh Hsieh）**：資料治理與 ACA 基準（P1–P6）
  - **第 2 棒｜蔡勻凱（Yun-Kai Tsai）**：Swin3D-T 消融實驗與系統整合統籌（P7–P12）
  - **第 3 棒｜羅錦陽（Chin-Yang Lo）**：3D CNN、模型融合與機率校準評估（P13–P18）
  - **第 4 棒｜胡彥緯（Yen-Wei Hu）**：物件定位稽核與單片系統雛形展示（P19–P27）
