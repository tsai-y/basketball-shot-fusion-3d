# Basketball Shot Recognition via 3D Transformer × 3D CNN Heterogeneous Fusion (`basketball-shot-fusion-3d`)

淡江大學人工智慧學系 畢業專題實驗（一）定案候選系統精簡倉。  
本倉採**「依模型分資料夾」**設計：每個模型與融合系統皆有獨立資料夾，內部直接收錄**解耦程式碼＋完整訓練超參數＋完訓結果 `README.md`**，方便組員與委員一鍵點進瀏覽。

> **完整實驗室稽核紀錄**：原研究倉 [`tsai-y/basketball`](https://github.com/tsai-y/basketball)（分支 `research/video-action-baseline`，定稿 commit `b8964c7`）完整封存歷次單因子消融、256 受保護稽核檔與完整歷程。

---

## 系統總體架構

![System Architecture](assets/system_architecture.svg)

- **專題（一）已完成驗證（左框實線）**：`50 幀原生 320×240 影片` → `Section 3.1 (Median3 + LAB L CLAHE)` → **`Swin3D-T` × `R(2+1)D-18`（50:50 Softmax 機率平均）** → `輸出 8 類投籃預測與衍生進球機率，並評估其校準程度`。
- **專題（二）規劃（右框虛線）**：銜接 `Rim-ROI 實例分割遮罩`、模型校準（ECE）與獨立評估（凍結後規劃以未參與開發之新場次評測；如沿用既有 `test` 將揭露歷史紀錄）、以及`圖文教學回看介面（UI）`。

---

## 各模型與系統資料夾直達入口（程式＋超參數＋完訓結果）

| 資料夾 | 內容定位 | 獨立程式 | 內含結果與參數報告 |
| :--- | :--- | :--- | :--- |
| **[`src/swin3d_t/`](src/swin3d_t/)** | **模型一：3D Transformer（`Exp 5C`）**<br>原生 `240×320`＋動態 3D 相對位置索引修正 | `model.py`、`train.py` | [`src/swin3d_t/README.md`](src/swin3d_t/README.md)<br>（27.86M 參數、三階解析度演進、`s24/s25` 與雙 Swin 基準） |
| **[`src/r2plus1d_18/`](src/r2plus1d_18/)** | **模型二：時空分解 3D CNN（`Exp 7A`）**<br>原生 `240×320`＋37 層 `BN3d` 統計量凍結 | `model.py`、`train.py` | [`src/r2plus1d_18/README.md`](src/r2plus1d_18/README.md)<br>（31.30M 參數、111 張量凍結核驗、`s24/s25` 單模與 RNG 修正） |
| **[`src/swin3d_plus_r2plus1d/`](src/swin3d_plus_r2plus1d/)** | **定案候選系統：異質 50:50 機率融合**<br>`Swin3D-T` × `R(2+1)D-18` 跨架構融合 | `infer.py`、`evaluate.py` | [`src/swin3d_plus_r2plus1d/README.md`](src/swin3d_plus_r2plus1d/README.md)<br>（雙種子四列表、8 場差值、救回/弄錯分析與複查定案結論） |
| **[`src/common/`](src/common/)** | **共用管線核心**<br>Section 3.1、Temporal50、空間增強、指標與訓練引擎 | `constants.py`、`preprocess.py`、`metrics.py`、`trainer_utils.py` | 全架構共用、零重複程式碼 |
| **[`docs/`](docs/)** | **方法論與誤差／實例診斷文件** | — | [`01_METHOD_AND_PIPELINE.md`](docs/01_METHOD_AND_PIPELINE.md)、[`02_ERROR_AND_INSTANCE.md`](docs/02_ERROR_AND_INSTANCE.md) |

---

## 核心成果總覽（嚴格跨 8 場未見比賽 Validation，`N = 1,547`，`test_run = false`）

| 模型／融合系統（原生 `240×320` + Sec 3.1 + `LS=0.05`） | 8 類 Val CE ↓ | 4 類 / 條件 CE ↓ | 8 類 Acc ↑ | Macro-F1 ↑ | 衍生二元 Acc ↑ | Make AUC ↑ | Brier ↓ | Make ECE ↓ | 門檻裁定 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Swin3D-T s24` 單模（Exp 5C, Ep 12） | 0.6917 | 0.4478 / 0.2439 | 79.31% | 0.7301 | 91.92% | 0.9651 | 0.0647 | 0.0314 | — |
| `R(2+1)D-18 s24` 單模（Exp 7A, Ep 17） | **0.6078** | 0.4385 / 0.1692 | 82.29% | 0.7697 | **94.89%** | 0.9810 | **0.0434** | 0.0229 | A 回溯 PASS |
| **`Swin s24 + R(2+1)D s24`（異質 50:50）** | **0.5452** | **0.3799 / 0.1653** | **84.36%** | **0.7954** | 94.57% | **0.9822** | 0.0442 | 0.0247 | **B PASS** |
| `Swin3D-T s25` 單模（Exp 5C, Ep 8） | 0.7330 | 0.4753 / 0.2577 | 75.95% | 0.7061 | 90.11% | 0.9618 | 0.0745 | 0.0324 | — |
| `R(2+1)D-18 s25` 單模（Exp 7A, Ep 16） | **0.6912** | 0.4610 / 0.2302 | 77.50% | 0.7146 | 91.66% | 0.9705 | 0.0642 | 0.0481 | **A PASS** |
| **`Swin s25 + R(2+1)D s25`（異質 50:50）** | **0.6152** | **0.4106 / 0.2047** | **79.38%** | **0.7403** | 91.98% | **0.9753** | **0.0582** | 0.0343 | **B PASS** |
| 固定對照：`Swin s24 + Swin s25`（同質 50:50） | 0.6340 | 0.4178 / 0.2162 | 79.38% | 0.7390 | 92.05% | 0.9712 | 0.0611 | **0.0188** | 基準對照 |

> **誠實邊界與評估歷史聲明**：主線分類結果來自反覆用於選模之同一組 8 場、1,547 支 validation；所列主線實驗未執行 `test` 評測（`test_run = false`），專案早期曾接觸既有 `test`（詳見原倉 `PROGRESS.md`）；隨機切分診斷與固定 `train` 人工稽核另列。準確率增益具種子差異（`s24 +4.98 pp`、`s25` 持平），對新比賽之泛化仍待獨立評估。

---

## 快速開始

```bash
pip install -r requirements.txt

# 1. 各模型單步確定性與全域 RNG / BN3d 凍結檢核（無需資料集）
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.swin3d_t.train --seed 20261025 --dry-run
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.r2plus1d_18.train --seed 20261025 --dry-run

# 2. 單支影片 50:50 異質融合推論（與原倉封存 logits 誤差 0.00e+00）
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m src.swin3d_plus_r2plus1d.infer \
  --video /path/to/shot_clip_320x240.mp4 \
  --swin-ckpt /path/to/exp5c_swin3d_t_best.pt \
  --cnn-ckpt /path/to/exp7a_r2plus1d_18_best.pt

# 3. 唯讀重算四列表、校準指標與 A/B 門檻（僅需 CPU）
python -m src.swin3d_plus_r2plus1d.evaluate \
  --swin-primary /path/to/swin_s25_per_clip_logits.jsonl \
  --cnn-primary  /path/to/cnn_s25_per_clip_logits.jsonl \
  --swin-other   /path/to/swin_s24_per_clip_logits.jsonl
```

---

## 關鍵視覺結果（300 DPI，全數取自跨 8 場 Validation）

### 1. Exp 7A 雙種子跨 8 場驗證 CE 對比
![Exp 7A Dual-Seed Per-Game CE](assets/figures/fig2_exp7a_dual_seed_per_game.png)

### 2. 事後選取之 `s24` 驗證片段 50:50 融合救回實例（`v165`，真值 `mp1`）
![Single Clip 50:50 Fusion Rescue](assets/figures/fig4_single_clip_fusion_rescue.png)

---

## 參考文獻（References）
1. **Basketball-51**：S. R. Shakya, C. Zhang, and Z. Zhou, *"Basketball-51: A Video Dataset for Activity Recognition in the Basketball Game,"* *CS & IT*, vol. 11, no. 7, pp. 141–153, May 2021. doi: `10.5121/csit.2021.110712`.
2. **ACA-Net**：Y. Zhang, F. Zhang, Y. Zhou, and X. Xu, *"ACA-Net: Adaptive Context-Aware Network for Basketball Action Recognition,"* *Frontiers in Neurorobotics*, vol. 18, 1471327, Sept. 2024. doi: `10.3389/fnbot.2024.1471327`.
3. **Video Swin Transformer (`Swin3D-T`)**：Z. Liu, J. Ning, Y. Cao, Y. Wei, Z. Zhang, S. Lin, and H. Hu, *"Video Swin Transformer,"* in *Proc. IEEE/CVF CVPR*, 2022, pp. 3202–3211.
4. **`R(2+1)D` (`R(2+1)D-18`)**：D. Tran, H. Wang, L. Torresani, J. Ray, Y. LeCun, and M. Paluri, *"A Closer Look at Spatiotemporal Convolutions for Action Recognition,"* in *Proc. IEEE/CVF CVPR*, 2018, pp. 6450–6459.
5. **Kinetics-400**：W. Kay et al., *"The Kinetics Human Action Video Dataset,"* *arXiv:1705.06950*, 2017.
6. **Label Smoothing**：C. Szegedy et al., *"Rethinking the Inception Architecture for Computer Vision,"* in *Proc. IEEE CVPR*, 2016, pp. 2818–2826.
7. **CLAHE**：K. Zuiderveld, *"Contrast Limited Adaptive Histogram Equalization,"* in *Graphics Gems IV*, Academic Press, 1994, pp. 474–485.
8. **YOLOv8 & ByteTrack**：G. Jocher et al., *Ultralytics YOLOv8*, 2023；Y. Zhang et al., *"ByteTrack: Multi-Object Tracking by Associating Every Detection Box,"* in *Proc. ECCV*, 2022, pp. 1–21.

---

## 團隊資訊
- **系所**：淡江大學人工智慧學系
- **組員**：蔡勻凱、胡彥緯、謝文傑、羅錦陽
