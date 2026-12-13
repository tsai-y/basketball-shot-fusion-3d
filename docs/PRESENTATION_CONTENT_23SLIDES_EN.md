# Capstone Project (I) Oral Defense｜23-Slide English Content Draft

Version Date: 2026-12-14 (aligned 1:1 with `PRESENTATION_CONTENT_23SLIDES_ZH.md`).  
Purpose: Slide-ready English text for direct PowerPoint production, paired with concise Chinese speaker notes (`中文講者備忘`) to paste into PowerPoint Speaker Notes.

**Slide Scope**: **P1–P23** are the main presentation slides; **B1–B5** are backup slides placed after P23 in the PPT (not read during the main talk); **B6** is internal evidence/production handoff (do not include in the PPT).

**Production & Timing Guidelines**
- Only place **Slide Content** on the slides; use **Visual Layout** for slide design and **中文講者備忘** for PowerPoint Speaker Notes.
- Target duration: **under 10 minutes** (rehearsal target: P1–P4 `1:40`, P5–P9 `2:10`, P10–P13 `1:45`, P14–P17 `2:00`, P18–P23 `1:45`, total **~9:20** with ~40s buffer; P22 References shown briefly ~2s). Always time a live rehearsal once slides are built; if over 10 minutes, move the P9 table into B1 (summarize verbally) or trim P19 to ~10s.
- Preprocessing term is unified as **"native-resolution median filtering and local contrast enhancement"** (describes the deterministic operation without presupposing quality improvement).
- All image dimensions follow **Height × Width** (`240×320` native). Eight-class recognition is the primary task; derived binary and calibration metrics are secondary analyses.
- All main metrics come from the fixed 1,547-clip validation split; "two-seed mean" is a descriptive average, not a test of statistical significance.
- Items to double-check before locking Slide 1 & Slide 19: preferred English spellings of the 4 student names, registered English capstone title (P1), and 1–2 authorized EZconn visit photos (P19).
- Public showcase repository (code, figures & synced docs): `https://github.com/tsai-y/basketball-shot-fusion-3d`

---

## P1｜Recognizing Shot Type and Outcome from Broadcast Basketball Video

**Slide Content**
- **Capstone Title**: Instance Segmentation and Teaching-Oriented Adaptation for Vision-Language Reinforcement Learning Agents in Strategy Games *(confirm registered English title)*
- **Capstone I Scope**: Cross-group basketball video recognition, error diagnosis, and a candidate fusion system.
- **Stage-1 Milestone**: Establishing a reliable video recognition and evaluation foundation; instance segmentation and teaching-oriented agents are next-semester targets.
- **Department of Artificial Intelligence, Tamkang University**
- **Team**: Yun-Kai Tsai, Yen-Wei Hu, Wen-Chieh Hsieh, Chin-Yang Lo *(confirm preferred spellings)*
- **Advisor**: Prof. Tzu-Chia Chen

**Visual Layout**: Place the full capstone title at the top and this slide title as the prominent subtitle; pair with a single broadcast basketball frame to set the context.

**中文講者備忘**：大題目涵蓋兩學期的長期目標；本學期專題（一）先完成第一階段的影片辨識、錯誤診斷與定位可行性稽核，尚未完成實例分割、強化學習代理或教學成效驗證。

---

## P2｜Core Problem: Can a Model Answer Both "Where" and "Make/Miss"?

**Slide Content**
- **Input**: Pre-trimmed ~6-second shot clips (full-game event spotting is out of scope).
- **Output**: 8 classes = 4 dataset shot types (`2p / mp / 3p / ft`) × 2 outcomes (`Miss / Make`).
- **Visual Cues**: Shot type relies on foot position and court lines; outcome relies on ball, rim, and temporal dynamics.
- **Label Note**: `mp` is the dataset's separate mid-range category (still worth 2 points under basketball rules).

**Visual Layout**: Replace bullet clutter with a "4 Shot Types × 2 Outcomes" visual matrix plus two training sample frames (`clip04_f065.png`, `clip29_f065.png`) highlighting cue regions. Note that labels apply to the whole clip, not a single frame.

**中文講者備忘**：八類答對必須同時答對「區域＋進／未進」，因此「進球判對」不等於「八類判對」。下一頁先說明跨場次評估切分。

---

## P3｜Goal: Cross-Game Recognition — Data Must Be Split by Source Group

**Slide Content**
- **Basketball-51 [1]**: Grouped by filename source code (merging byte-identical `v160 / v166` into 1 group → 50 groups total):
  - **Train**: 35 source groups (7,192 clips)
  - **Fixed Validation**: 8 source groups (1,547 clips)
- **Zero Group Overlap**: No source group spans both train and validation, reducing shared jersey, court, and camera cues.
- **Unified Selection**: All main-line models share the same data revision and select checkpoints by lowest full validation CE.
- **Limitations**: No external game schedule was available to verify every source code; these 8 groups were reused iteratively in development; earlier project history touched the existing `test` split, so it cannot be claimed as an untouched final test set.

**Visual Layout**: Two distinct group blocks ("35 Train Groups" vs. "8 Validation Groups")—never a random clip-shuffle icon. Keep the historical `test` disclosure in the slide footer.

**中文講者備忘**：來源群組切分回答的是特定條件下的泛化問題；這八組已反覆用於開發選模，不能直接替代新場次的獨立驗收。

---

## P4｜Research Decision Flow: Each Step Answers the Prior Bottleneck

**Slide Content**

| Observation / Question | Next Decision |
|---|---|
| Can the reconstructed baseline load and reproduce reliably? | Verify data, initialization, and model wiring first |
| Does denoising + contrast enhancement actually help? | Run within-model on/off preprocessing comparisons |
| Adding attention still leaves shot-type errors high | Decompose CE; inspect input specs & spatial detail |
| Native full-frame improves, yet single models still err differently | Compare Dual-Swin vs. equal-weight heterogeneous fusion |
| Fusion gains vary across seeds and source groups | Report per-group diagnostics, not just the best seed |
| Cropping only the shooter risks losing the rim | Run a manual bounding-box audit before next-stage design |

- **Semester Preview**: On the fixed 8 validation source groups, 50:50 heterogeneous fusion reaches **79.4%–84.4%** 8-class accuracy (two runs) and beats Dual-Swin in 8-class CE in both runs.

**Visual Layout**: Convert the table into a clean 6-node horizontal or 2×3 decision flow ("Observation → Decision"). Note this summarizes research logic, not a chronological log.

**中文講者備忘**：後續每頁依這條決策鏈交代方法與證據；沒晉級的實驗也保留下來，用來界定結論邊界。

---

## P5｜System Pipeline: Preserve the Full Frame, Then Fuse 8-Class Probabilities

**Slide Content**
- Decode native `240×320` (H×W) video → sample 50 frames → apply native-resolution median filtering and local contrast enhancement.
- **Train**: stratified temporal sampling + whole-clip synchronized spatial augmentation; **Val**: fixed uniform sampling, zero random augmentation.
- Feed the same validation frames (each with its own pretrained normalization) into **Swin3D-T** and **R(2+1)D-18**.
- Individual logits → `softmax` → **50:50 average** of 8-class probabilities → `argmax` prediction.

**Visual Layout**: Left-to-right pipeline diagram branching only at per-model normalization and merging at 50:50 probability averaging. This depicts the final candidate system; resized configs are separate comparisons.

**中文講者備忘**：融合只組合兩個模型的八類機率，不需人工指定出手者，也沒有先裁掉球場背景。

---

## P6｜Preprocessing: Native-Resolution Median Filter & Local Contrast Enhancement

**Slide Content**
- **Median Filter**: `3×3` neighborhood to suppress local noise (may also soften small ball/net detail).
- **Local Contrast Enhancement**: OpenCV CLAHE [7] on the LAB `L` channel (`3×3` grid, `clipLimit = 0.8`).
- **Fixed Order**: Native-resolution processing → group-specific resize (or keep native) → train augmentation → model normalization.
- **Deterministic**: Identical preprocessing for train and validation; random augmentation applies only during training.

**Visual Layout**: Side-by-side raw vs. processed sample from a fixed train frame with parameters annotated. Note visual appearance explains the operation only—it is not evidence of recognition gain.

**中文講者備忘**：前處理只是固定操作，不預設它一定改善畫質或模型表現；是否保留由後續模型內對照決定。

---

## P7｜Models & Engineering Checks: Verify Reproducible Implementations First

**Slide Content**
- **ACA [2]**: Reconstructed baseline with explicitly documented assumptions (not claimed identical to the partially unreleased author code).
- **Swin3D-T [3]**: Kinetics-400 [5] pretrained; fixed relative position indexing for shrunk windows while preserving exact full-window output and gradient equivalence.
- **R(2+1)D-18 [4]**: Official Kinetics-400 pretrained; pretrained normalization statistics frozen during training (details in B4).
- **Pre-Launch Checks**: Verified initialization, data wiring, finite gradients, and resume consistency; raw data and protected files remain untouched.

**Visual Layout**: Three clean model cards ("Reconstructed Baseline", "Windowed 3D Attention", "Factorized 3D Conv"). Move index formulas and weight hashes to B4.

**中文講者備忘**：這些工程核驗提高比較可信度，但三個模型在預訓練權重、正規化與 BN 策略皆有差異，因此跨模型比較定位為系統比較。

---

## P8｜Primary Evaluation Metrics & Model Selection Rules

**Slide Content**

| Primary Metric | What It Measures | Role in This Study |
|---|---|---|
| **Unsmoothed 8-Class Val CE ↓** | Probability error on the true class (heavily penalizes confident errors) | **Sole model-selection & early-stopping metric** (lowest wins; earlier epoch breaks ties) |
| **CE Decomposition (Type + Cond. Outcome)** | 8-class CE = 4-class Type CE + Conditional Outcome CE (given true type) | **Post-hoc diagnostic**: separates shot-region vs. Make/Miss errors (not used at inference) |
| **8-Class Accuracy ↑** | Fraction where top-1 class gets **both** shot type and outcome right | Intuitive overall exact-match rate |
| **Macro-F1 ↑** | Unweighted mean of per-class F1 across all 8 classes | Checks whether minority classes (`ft0`, `mp`) are sacrificed |

- **Train vs. Selection**: Final configs use label smoothing `ε = 0.05` [6] only in training loss; validation and selection are always unsmoothed.
- **Promotion Gate**: Candidates follow each experiment's pre-registered rule; final fusion requires **lower 8-class CE and non-decreasing Macro-F1**.

**Visual Layout**: Centered 4-row table; map verbally to three plain questions: *"Is confidence well-behaved (CE)?"*, *"Are both type & outcome right (Acc)?"*, and *"Are small classes protected (Macro-F1)?"*

**中文講者備忘**：我們不事後挑最高準確率輪，而是固定以未平滑八類 CE 選模，並用 CE 拆解事後抓錯；下一頁補充衍生二元與校準指標。

---

## P9｜Secondary Metrics: Derived Binary & Make-Probability Calibration

**Slide Content**

*All metrics below are derived from the **same 8-class model outputs** (not a separately trained binary model) and serve as secondary diagnostics.*

| Secondary Metric | Computation Basis | What It Measures |
|---|---|---|
| **Derived Binary Acc ↑** | Map 8-class `argmax` label → Miss / Make | Hard-prediction Make/Miss accuracy (not `P(Make) ≥ 0.5`) |
| **`mp` Region Hits (`/214`)** | Map 8-class `argmax` label → `mp` region | Mid-range region recognition (allows Make/Miss error) |
| **Make ROC-AUC ↑** | Sum the 4 Make-class probabilities → `P(Make)` | Threshold-free ranking of Make vs. Miss clips |
| **Brier Score ↓** | Mean squared error between `P(Make)` and true 0/1 | Overall Make probability error (ranking + calibration) |
| **10-Bin Make ECE ↓** | 10 equal-width bins comparing `P(Make)` vs. actual Make rate | Make probability calibration gap (not 8-class top-1 ECE; no calibrator fitted) |

**Visual Layout**: Use two subtle row-tint bands—top 2 rows labeled **"8-Class `argmax` Hard Mapping"**, bottom 3 rows labeled **"Summed 4-Class `P(Make)`"**—so the two computation paths stay visually distinct. Full formulas in B1.

**中文講者備忘**：後續 P14 與 P21 提到「異質融合 CE 較低但 ECE 較差」，指的就是這組進球總機率的校準落差（完全評原生 softmax、未額外套用校準器）。

---

## P10｜Preprocessing Must Be Tested Within Each Model, Not Assumed Universal

**Slide Content**

| Within-Model Comparison | 8-Class Acc | Macro-F1 |
|---|---:|---:|
| ACA (`s24`): Raw → Preprocessed | 61.99% → 60.83% | 0.4870 → 0.4528 |
| Swin (2-seed mean): Raw → Preprocessed | 68.42% → 71.07% | 0.5433 → 0.5932 |

- Both Swin seeds improved consistently, so Swin retained preprocessing; ACA kept its raw baseline.
- Training configs and seed counts differ across rows; arrows indicate within-row comparisons only.
- *Note*: `seed` (`s24 / s25`) = different random starting points under the same config to check stability.

**Visual Layout**: Two separate horizontal arrows (avoid drawing a single chain from ACA-preprocessed to Swin-preprocessed). Detailed table in B2.

**中文講者備忘**：這支持特定架構的配置選擇，不足以證明前處理與架構間存在普遍因果交互作用。

---

## P11｜Error Decomposition: Adding Attention Made Shot-Type Recognition Harder

**Slide Content**
- Adding residual **LSTA + TSCI** (ACA's temporal & spatial attention modules) to the small-frame Swin baseline failed to promote.
- **4-Class Shot-Type CE**: `0.4863 → 0.5688` (worse).
- **Conditional Outcome CE** *(given true type)*: `0.3167 → 0.2884` (improved).
- **Decision**: Audit downscaled spatial input specs before stacking more architectural modules.

**Visual Layout**: Two-segment stacked bar showing `Type CE + Conditional Outcome CE = 8-Class CE`, highlighting the opposite directions.

**中文講者備忘**：這是提出輸入規格假說的依據，但不能單靠 CE 拆解就斷定錯誤一定來自腳位解析度不足。

---

## P12｜Input Spec Comparison: Keeping Native Full Frames Improved 8-Class Results

**Slide Content**

| Input Config (2-Seed Descriptive Mean) | 8-Class Acc | Macro-F1 |
|---|---:|---:|
| `120×160` + Preprocessing | 71.07% | 0.5932 |
| `224×224` + Preprocessing + Train LS | 74.56% | 0.6632 |
| Native `240×320` + Same Train LS | 77.63% | 0.7181 |

- Retained native full-frame input (`240×320`) without cropping out the ball, rim, or court lines.
- **Confounders**: Step 1 also added label smoothing; `224×224 → 240×320` changed pixel count, aspect ratio, and feature grid simultaneously.

**Visual Layout**: Three proportional frame outlines alongside the table; do not label the entire gain as a "pure resolution effect".

**中文講者備忘**：原生整幀整體表現最好，但 `mp` 命中跨種子並未一致上升（s24 降、s25 升），因此下一步檢查模型互補與區域歧義。

---

## P13｜Heterogeneous Fusion Setup: Two Models vs. Two Models

**Slide Content**
- **Control**: `Swin s24 + Swin s25` (50:50 probability average).
- **Candidate**: Same-seed `Swin + R(2+1)D-18`, locked at **50:50** (no tuning fusion weights on full validation).
- **Comparison A**: Single CNN vs. same-seed single Swin; **Comparison B**: Heterogeneous pair vs. Dual-Swin.
- **Scope**: Backbones, pretrained weights, normalization, and BN policies differ → framed as a **cross-architecture system comparison**.

**Visual Layout**: Left vs. right 2-model diagrams emphasizing matched model count (2 vs. 2), with a footnote that parameter count and compute cost are not equal.

**中文講者備忘**：核心問題是「在兩個模型的預算下，把其中一顆 Swin 換成 CNN 是否帶來互補」，避免把雙模型紅利全算給新架構。

---

## P14｜Main Result: Heterogeneous Fusion Passed Both CE & Macro-F1 Gates; Acc Gains Varied

**Slide Content**

| Fixed 1,547-Clip Validation | 8-Class CE ↓ | 8-Class Acc ↑ | Macro-F1 ↑ |
|---|---:|---:|---:|
| Dual-Swin (50:50) | 0.6340 | 79.38% | 0.7390 |
| Swin + CNN (`s24`, 50:50) | 0.5452 | 84.36% | 0.7954 |
| Swin + CNN (`s25`, 50:50) | 0.6152 | 79.38% | 0.7403 |

- **Comparison A** (CNN vs. same-seed Swin): passed pre-registered gate on `s25` and matched retrospectively on `s24`. **Comparison B** (Het. vs. Dual-Swin): both runs passed the CE and Macro-F1 gates → retained as candidate system.
- **Caveats**: `s25` accuracy tied Dual-Swin (`79.38%`), Macro-F1 gain was small (`+0.0013`), and Make ECE was worse than Dual-Swin in both runs; do not claim a consistent ~5 pp accuracy gain.

**Visual Layout**: Keep only these 3 rows on the main slide. Full 7-row table (single models, derived binary, AUC, Brier, ECE, conditional CE) stays in B3.

**中文講者備忘**：這頁先看彙總門檻都通過，但兩組種子差距明顯；下一頁拆到 8 個來源群組與人工盲評檢視風險邊界。

---

## P15｜Per-Group & Human Checks: `s24` Improved 7/8 Groups; `s25` Gain Concentrated in 1 Group

**Slide Content**
- **Per-Group CE Wins vs. Dual-Swin**: `s24` improved **7/8** groups; `s25` improved **4/8** groups.
- **Concentration Risk**: `s25` overall CE gain was driven primarily by `v113`; on the other 7 groups combined, `s25` CE was `0.5201` vs. Dual-Swin `0.5084`.
- **Single-Reviewer Blind Review** (fixed 24 train clips): `224×224` yielded **21/24** rateable, **17/24** matched labels; native-resolution second viewing yielded **23/24** rateable, **19/24** matched.
- **Limits**: Suspected ambiguity in `v113` is unverified; second viewing includes order effects and cannot adjudicate label correctness.

**Visual Layout**: Left: per-group ΔCE bar chart (`fig2`); right: single-reviewer rateable vs. match denominators. Footer note: *"CNN `s25` has a global RNG contract deviation (see B4); historical scores are reported as-is."*

**中文講者備忘**：這些檢查用來誠實標示風險，我們不刪掉 `v113`、不改驗證標籤，也不用踢掉難場後的分數當主成績。

---

## P16｜Localization Feasibility: Even an Oracle Shooter Crop Loses Rim Cues

**Slide Content**
- **Pilot-64 Audit**: 16 fixed train clips × 4 frames = **64** manually annotated 2D-box frames.
- **Pretrained Detector Check**: Out of **32** manual ball boxes, pretrained `YOLOv8n` [8] hit **0/32** (scoped to this candidate model and fixed sample).
- **Oracle `2.0×` Shooter Crop**: Across all **25** frames where shooter and rim co-occurred, `<50%` of rim area survived (**23/25** completely cropped out the rim).
- **Decision**: Pause "shooter-only cropping"; next stage evaluates **full-frame input paired with rim-region localization**.

**Visual Layout**: Side-by-side manual shooter box, `2.0×` expanded crop boundary, and the clipped rim. Label clearly as a 2D bounding-box audit, not completed instance segmentation. Full denominators & ByteTrack [9] stats in B5.

**中文講者備忘**：球框出現率、偵測召回率與裁切資訊保留率回答的是三個不同問題，完整分母留於 B5。

---

## P17｜Rescue Case Study: Both Top-1 Predictions Missed, Yet Probability Averaging Recovered

**Slide Content**
- **Post-Hoc Example**: `v165` clip with true label `mp1` (mid-range Make).
- **Swin `s24`** predicted `mp0` (total mid-range probability **88.3%**); **CNN `s24`** predicted `3p1` (total Make probability **85.5%**).
- **50:50 Average**: `mp1` rose to top-1 at **32.4%**, recovering the exact 8-class answer.
- **Metric Distinction**: Fused Make probability is **64.0%**—distinct from the single-class `mp1` probability (**32.4%**).

**Visual Layout**: Three 8-class probability distributions (`Swin`, `CNN`, `50:50 Fusion`) highlighting `mp0 / 3p1 / mp1` (`mp1/mp1_v165_004917_x264.mp4`, plotted from archived validation logits without re-inference).

**中文講者備忘**：這支事後選例用來說明機率互補如何發生，不能推論兩個模型真的各自「看懂場線」或「追到球」，也不代表所有錯誤都能救回。

---

## P18｜Next Stage: From Classification Evidence to a Verifiable Teaching Review Prototype

**Slide Content**
- **Phase 1**: Integrate original clip, 8-class prediction, Make probability, and temporal cues into a unified review UI.
- **Phase 2**: Validate rim / key-region localization against manual annotations; fall back to full-frame when localization is uncertain.
- **Phase 3**: Freeze the system and evaluate recognition and review workflow on **new games excluded from development**.
- **Long-Term Link**: Recognition outputs will serve as observation inputs for future teaching-oriented agents; instance segmentation, pose integration, and learning gains remain next-stage verification targets.

**Visual Layout**: Three concrete milestones (`Review UI → Localization Audit Sheet → New-Game Evaluation`), clearly tagging any UI mockup as *"Planned"*.

**中文講者備忘**：下學期先驗收介面是否看得懂、定位是否可靠，再把辨識輸出接上後續教學代理決策。

---

## P19｜Industry Visit Record: EZconn Corporation (2026.11.20)

**Slide Content**
- **Host Company**: **EZconn Corporation (光紅建聖 / 光聖)** — JDM manufacturing partner for high-speed optical communication, RF, and LEO satellite components in the AI compute era.
- **Speakers**: Shawn Shen (AI Engineer, IT Dept. — office & factory AI deployment) and Fiona (HR Dept. — manufacturing workplace mindset).
- **Our Live Q&A Question**: When teammates disagree on blurry-frame criteria, can an AI agent arbitrate?
  - **Industry Answer**: *"If humans cannot agree on the standard, AI will not judge better—humans set the standard; AI drafts, not arbitrates."*

**Visual Layout**: Place 1–2 authorized team visit photos on the left/top (~55–60% area) and these 3 concise bullets on the right/bottom (speak ~15s). Use a clean text card if no authorized photo is available—never synthetic photos.

**中文講者備忘**：這頁停留約 15 秒交代參訪背景與本組現場提問；下一頁對照我們如何把這三點紀律落實到專題中。

---

## P20｜Industry Visit Reflection: Applying Manufacturing Discipline to Our Capstone

**Slide Content**

| Key Takeaway from EZconn Visit | Concrete Action in Our Capstone |
|---|---|
| **Data & versioning—not models—are the bottleneck** (Shawn Shen) | Locked source-group lists, data revisions, and SHA-256 hashes; never overwrite protected files |
| **Humans set standards; AI does not arbitrate** (Live Q&A response) | Replaced guesswork with manual Pilot-64 bounding-box audit and 24-clip blind review |
| **Small pilot → explicit criteria → then integrate** (AI adoption strategy) | Pre-registered promotion gates before training; halted shooter-only cropping after a 64-frame pilot |

- The visit inspired our engineering discipline; all modeling and localization decisions remain grounded in our own experimental and manual audit evidence.

**Visual Layout**: Clean 3-row table centered on the slide, with the single attribution boundary note at the bottom.

**中文講者備忘**：透過 64 張人工小試點及早停掉不適合的人物裁切、避免盲目堆模組，本身就是本學期很實際的工程收穫。

---

## P21｜Conclusion: Retain the Candidate System Within Evidence-Supported Boundaries

**Slide Content**
- **Built**: Native-resolution preprocessing, full-frame 50-frame input, and a reproducible source-group comparison pipeline.
- **Evidence**: Heterogeneous 50:50 fusion lowered 8-class CE and maintained Macro-F1 across both runs, while `s25` accuracy tied and Make ECE was higher than Dual-Swin in both runs.
- **Decision**: Retain heterogeneous fusion as our **candidate system**; do not claim universal superiority across every metric.
- **Boundaries**: Limited to two runs and 8 iteratively reused validation groups, with historical `test` contact and `s25` global RNG deviation disclosed; generalization requires evaluation on new games.

**Visual Layout**: Three-column summary ("What We Built / What Evidence Supports / What Remains Unproven"). Avoid claims like "90% independent test accuracy" or "deployment-ready".

**中文講者備忘**：這學期的價值在於把候選系統、失敗原因與下一關驗收條件一起交付，而不只是報一組最高準確率。

---

## P22｜References & Data Source

**Slide Content** *(display ~2s; keep original bibliographic entries)*
1. S. R. Shakya, C. Zhang, and Z. Zhou, "Basketball-51: A Video Dataset for Activity Recognition in the Basketball Game," *Computer Science & Information Technology (CS & IT)*, vol. 11, no. 7, pp. 141–153, May 2021. doi: `10.5121/csit.2021.110712`. *(Dataset Source)*
2. Y. Zhang, F. Zhang, Y. Zhou, and X. Xu, "ACA-Net: Adaptive Context-Aware Network for Basketball Action Recognition," *Frontiers in Neurorobotics*, vol. 18, Art. no. 1471327, Sept. 2024. doi: `10.3389/fnbot.2024.1471327`.
3. Z. Liu, J. Ning, Y. Cao, Y. Wei, Z. Zhang, S. Lin, and H. Hu, "Video Swin Transformer," in *Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR)*, 2022, pp. 3202–3211.
4. D. Tran, H. Wang, L. Torresani, J. Ray, Y. LeCun, and M. Paluri, "A Closer Look at Spatiotemporal Convolutions for Action Recognition," in *Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR)*, 2018, pp. 6450–6459.
5. W. Kay et al., "The Kinetics Human Action Video Dataset," *arXiv preprint arXiv:1705.06950*, 2017.
6. C. Szegedy, V. Vanhoucke, S. Ioffe, J. Shlens, and Z. Wojna, "Rethinking the Inception Architecture for Computer Vision," in *Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR)*, 2016, pp. 2818–2826.
7. K. Zuiderveld, "Contrast Limited Adaptive Histogram Equalization," in *Graphics Gems IV*, P. S. Heckbert, Ed. Academic Press, 1994, pp. 474–485.
8. G. Jocher, A. Chaurasia, and J. Qiu, *Ultralytics YOLOv8*, 2023. [Online]. Available: https://github.com/ultralytics/ultralytics
9. Y. Zhang, P. Sun, Y. Jiang, D. Yu, F. Weng, Z. Yuan, P. Luo, W. Liu, and X. Wang, "ByteTrack: Multi-Object Tracking by Associating Every Detection Box," in *Proc. European Conf. Computer Vision (ECCV)*, 2022, pp. 1–21.

**Visual Layout**: Clean compact single- or two-column reference list with `[1]` clearly tagged as *(Dataset Source)*.

**中文講者備忘**：停兩秒口頭帶過「以上是本專題資料來源與主要參考文獻」，直接切到 P23 結尾。

---

## P23｜Thank You｜Questions & Discussion

**Slide Content**
- Which visual cues did we preserve by keeping native full frames?
- On which source groups do the two architectures complement each other—and where do they remain unstable?
- How will we validate the next stage on new games and manual annotations?

**Visual Layout**: Minimal closing slide. Put the backup index in Speaker Notes: `B1 Metrics & Split | B2 Preprocessing & Inputs | B3 Full Fusion Table | B4 Engineering & Failures | B5 Human Audits`.

**中文講者備忘**：依委員提問直接跳轉對應備用頁 B1–B5，主講結束時不再重複念完整數據。

---

# Backup Slides (Place After P23 in PPT; Not Read in Main Talk)

## B1｜Four Shot Types, Two Outcomes: Three Metric Formulas & Split Exclusion

- **Hard-Label Mapping**: 8-class Acc requires both type and outcome to match. Derived Binary Acc takes the 8-class `argmax` label and reads its Make/Miss suffix. `mp` region hits (`/214`) also map from 8-class `argmax` (allowing Make/Miss errors).
- **Make Probability `P(Make)`**: Sum of the 4 Make-class probabilities (`2p1, 3p1, ft1, mp1`). Make ROC-AUC evaluates ranking; AP treats Make as positive; Brier is the MSE of `P(Make)`; Make ECE uses 10 equal-width bins comparing predicted `P(Make)` to empirical Make frequency (not 8-class top-1 ECE; no calibrator fitted). Hard-mapped binary labels are not equivalent to thresholding `P(Make)` at `0.5`.
- **Exact CE Decomposition**: For true type `t` and true outcome `m`, `p(t, m) = p(t) × p(m | t)`. Taking the mean negative log-likelihood gives `8-Class CE = 4-Class Type CE + Conditional Outcome CE (given true type)`, enabling post-hoc error localization.
- **Selection & Random-Split Control**: Checkpoints are selected by lowest full unsmoothed 8-class validation CE (earlier epoch breaks ties), with training label smoothing `ε = 0.05` [6] in native configs. Under an earlier clip-level random split (43 groups shared across train/val; only 267/1,547 validation clips overlapped), ACA CE dropped from `1.0621` to `0.9390`, confirming why group-level splitting is required.
- **Sample Count & Isolation (`7,193 → 7,192`)**: The source-group split (with byte-identical `v160 / v166` merged) was never re-drawn. Early binary work isolated only Make/Miss conflicts (`7,193` train). Moving to 8-class additionally isolated byte-identical clips with conflicting shot types, totaling `34` excluded clips (`7,192 + 1,547 + 1,538 + 34 = 10,311`). `labelrev1` later revised only train clip #15 (`3p1 → 2p1`), keeping train count at `7,192`.

## B2｜Preprocessing & Input Specs: What Factors Changed Together?

- **Shared Training Recipe (Final Candidates)**: `Adam (lr = 1e-4, wd = 0)`, strict FP32, `microbatch = 1`, `effective batch = 16`, tail batch `= 8` (`450` updates/epoch), max 30 epochs, `patience = 5`, selected by lowest unsmoothed validation CE. Training label smoothing `ε = 0.05`, no LR scheduler. Validation uses deterministic uniform 50 frames with zero random flip or color jitter.
- **Preprocessing & Augmentation**: Executed on native `240×320` (H×W) decoded frames: `3×3` median blur → LAB `L`-channel CLAHE (OpenCV `3×3` grid, `clipLimit = 0.8`), followed by `INTER_AREA` resize only in downscaled groups. Training samples 50 frames (endpoints fixed, 48 stratified segments) with whole-clip synchronized horizontal flip (`p = 0.5`) and mild color jitter (`0.95–1.05`). *(Although an early pre-training pilot paused flip/jitter on prior intuition, a controlled two-seed Swin3D-T ablation later reduced mean Val CE from `0.4043` to `0.3493` and raised Acc from `84.45%` to `85.46%`, justifying empirical retention.)*

| 8-Class Swin Config (2-Seed Mean) | Val CE ↓ | 8-Class Acc ↑ | Macro-F1 ↑ | `mp` Hits `/214` |
|---|---:|---:|---:|---:|
| `120×160` + Preprocessing | 0.8064 | 71.07% | 0.5932 | 38 |
| `224×224` + Preprocessing + Train LS | 0.7804 | 74.56% | 0.6632 | 92 |
| Native `240×320` + Same Train LS | 0.7124 | 77.63% | 0.7181 | 104 |

- `224×224 → 240×320` `mp` hits moved in opposite directions across seeds (`s24: 112→92`; `s25: 72→116`). Step 1 introduced LS; Step 2 changed pixel count, aspect ratio, and final feature grid together.
- **Preprocessing Ablations**: ACA 8-class (`s24`) Raw / Median+CLAHE / CLAHE-only CE = `1.0621 / 1.0548 / 1.0381`, Macro-F1 = `0.4870 / 0.4528 / 0.4468`. Swin 8-class (2-seed mean) Raw / Preprocessed CE = `0.8646 / 0.8064`, Macro-F1 = `0.5433 / 0.5932`.

## B3｜Full 8-Class Fusion & Single-Model Comparison Table

Both models apply `softmax` independently to their 8-class logits, followed by an equal 50:50 probability average on the exact same 1,547 validation clips (no logit averaging, no test-set weight tuning). `CNN` = `R(2+1)D-18`; `Het` = same-seed `Swin + CNN`; `Dual-Swin` = `Swin s24 + Swin s25`.

| System | 8c / 4c / Cond CE ↓ | 8-Class Acc ↑ | Macro-F1 ↑ | `mp` Hits | Derived Bin Acc ↑ | Make AUC / Brier / ECE |
|---|---|---:|---:|---:|---:|---|
| Swin `s24` | .6917 / .4478 / .2439 | 79.31% | .7301 | 92 | 91.92% | .9651 / .0647 / .0314 |
| CNN `s24` | .6078 / .4385 / .1692 | 82.29% | .7697 | 109 | 94.89% | .9810 / .0434 / .0229 |
| **Het `s24`** | **.5452 / .3799 / .1653** | **84.36%** | **.7954** | **109** | 94.57% | **.9822** / .0442 / .0247 |
| Swin `s25` | .7330 / .4753 / .2577 | 75.95% | .7061 | 116 | 90.11% | .9618 / .0745 / .0324 |
| CNN `s25` | .6912 / .4610 / .2302 | 77.50% | .7146 | 111 | 91.66% | .9705 / .0642 / .0481 |
| **Het `s25`** | **.6152 / .4106 / .2047** | **79.38%** | **.7403** | **115** | 91.98% | **.9753 / .0582** / .0343 |
| Dual-Swin | .6340 / .4178 / .2162 | 79.38% | .7390 | 108 | 92.05% | .9712 / .0611 / **.0188** |

- **Comparison A** (CNN vs. same-seed Swin): pre-registered and passed on `s25`; retrospectively matched on `s24`.
- **Comparison B** (Het vs. Dual-Swin; gates `CE < 0.634025` & `Macro-F1 ≥ 0.7390`): passed in both `s24` and `s25`; Make ECE was higher than Dual-Swin in both runs.
- **Paired Gains vs. Dual-Swin**: `s24` rescued `103` / broke `26` (7/8 group CE wins); `s25` rescued `61` / broke `61` (4/8 group CE wins). Secondary leave-one-group-out (LOGO-8) fusion-weight selection gave CE `.5459 / .6176` (isolates weight selection only; base checkpoints still selected on full validation).

## B4｜Engineering Verification, Non-Promoted Experiments & Reproducibility

- **Swin3D-T Dynamic Indexing**: At `120×160`, the final stage window shrinks to `(8, 4, 5)`, where torchvision's prefix slice mismatches `24,980 / 25,600` (97.6%) relative position indices. Indexing by explicit `(t, h, w)` coordinates matches original full `(8, 7, 7)` outputs and gradients to `0.0`. Pretrained K400 loads `185` keys strictly; after replacing the head, `183` non-head tensors are preserved identically.
- **Non-Promoted `120×160` (`s24`) Controls** (vs. baseline CE `.8030`): LSTA+TSCI shifted 4-class CE `.4863 → .5688` and conditional outcome CE `.3167 → .2884`. Conditional dual-head, LS-only, Cosine-only, and AdamW+Cosine yielded CE `.8796`, `.8440`, `.8747`, `.8850`—none promoted.
- **R(2+1)D-18 BN3d & Global RNG Erratum**: All `111` running-stat tensors across `37` BN3d layers remained bitwise identical to pretrained K400 in both runs. In the historical `CNN s25` run, head init, data order, and augmentation used `s25`-derived settings, while global Python/NumPy/Torch CPU RNG retained `s24` and CUDA recorded `head_seed`. Current checks show no evidence of score impact (not proof of zero effect); `s25` is retained as a historical run identifier (fixed in the showcase repo's `train.py`).
- **Observed Run Variance**: CNN `3p1` recall dropped from `156/173` (`s24`) to `87/173` (`s25`). Two runs on the same validation set provide descriptive comparison only, not statistical significance.

## B5｜Human Audits: Distinct Denominators for Visibility, Agreement & Localization

| Audit | Observation | Interpretation Boundary |
|---|---|---|
| Single-reviewer blind review (24 train clips) | `224`: `21/24` rateable, `17/24` matched (`17/21` among rateable); Native 2nd viewing: `23/24` rateable, `19/24` matched | Same reviewer 2nd viewing includes order effects; inter-rater agreement not evaluated |
| Auto detect/track on 32 train clips [8][9] | `4,909` frames; ball-box frame presence `61/4,909` (`conf ≥ 0.25`); median person track IDs `70.5`/clip | Frame presence rate ≠ true ball recall |
| Pilot-64 manual 2D boxes | Median `W×H`: ball `10.23×11.20 px`, rim `16.56×20.21 px`; pretrained YOLOv8n hit `0/32` labeled balls | Fixed 16 train clips × 4 frames |
| Oracle `2.0×` shooter crop | All `25/25` co-occurring frames retained `<50%` rim area; `23/25` completely cut out the rim | Supports halting shooter-only crop; rim masks & UI remain future targets |

- Single-reviewer 224 per-type matches: `2p 8/9`, `mp 5/8`, `3p 4/7`. Among 14 `2p/mp` clips with both feet and court lines marked visible, `3/14` still disagreed with dataset labels (insufficient to declare mislabeling).
- Pilot-64 manual box presence: rim `58/64`, ball `32/64`, target shooter `26/64` (absence may indicate invisibility or uncertainty).
- Across the 32 labeled ball boxes at `conf ≥ 0.25 / 0.10`, `TP = 0`, `FP = 2 / 4` (still `0` hits down to `IoU = 0.01`). This does not generalize to all YOLO variants or basketball videos.

---

# Internal Evidence & Production Handoff (B6 — Do Not Include in PPT)

## B6｜Evidence Map & Strict Wording Guardrails

| Slide Reference | Primary Evidence |
|---|---|
| Public showcase repo (code, figures & synced docs) | `https://github.com/tsai-y/basketball-shot-fusion-3d` |
| P3, P21, B1: Source-group split, `v160_v166` merge, `7,193→7,192`, `test` history | `docs/PROGRESS.md`, `docs/dataset_analysis.md`, `docs/research/input_processing/INPUT_CHANGES.md` |
| P6, P10: ACA preprocessing & initial localization audit | `docs/research/20261201_section_3_1_and_3_2_preprocessing_audit_report.md` |
| P10: Swin 8-class preprocessing paired comparison | `docs/research/20261203_swin3d_t_eight_class_and_preproc31_paired_report.md` |
| P11, B4: Residual attention & CE decomposition | `docs/research/20261204_swin3d_t_eight_class_exp4_stage4_aca_report.md` |
| B4: Non-promoted dual-head, LS & optimizer controls | `docs/research/20261204_swin3d_t_eight_class_exp3a_exp3b_optimizer_report.md` |
| P12: `224×224` + LS paired report | `docs/research/20261206_swin3d_t_eight_class_exp5a2_224_ls005_paired_report.md` |
| P12: Native `240×320` paired report | `docs/research/20261207_swin3d_t_eight_class_exp5c_native240x320_paired_report.md` |
| P13–P15, P17: Single-model, fusion & RNG disclosure | `docs/research/20261209_r2plus1d_18_eight_class_exp7a_report.md`, `docs/research/20261210_r2plus1d_18_eight_class_exp7a_paired_report.md` |
| P15, B5: 24-clip single-reviewer blind review | `outputs/01_current/exp5b_train24_shot_location_blind_review_20261206_v1/SINGLE_REVIEWER_A_UNBLINDED_REPORT.md` |
| P16, B5: Pilot-64 manual boxes & crop retention | `outputs/01_current/section_3_2_labelstudio_pilot64_20261201_v1/PILOT64_ANALYSIS_REPORT.md` |
| P19–P20: EZconn industry visit (2026.11.20) | Team visit report & live Q&A transcript (Shawn Shen, Fiona) |

**Non-Negotiable Wording Checklist (Verified in This English Draft)**
- Derived binary ≠ separately trained binary model; hard `argmax` mapping and summed `P(Make)` metrics are strictly separated.
- Conditional outcome CE is conditioned on true type for post-hoc diagnosis—never an inference-time input.
- Source-group validation ≠ untouched independent test set; historical `test` contact is explicitly disclosed.
- Cross-architecture system comparison ≠ single-component ablation; 2 vs. 2 model count ≠ equal compute cost.
- Two runs / two-seed averages are descriptive only; `CNN s25` global RNG deviation is explicitly retained.
- Single-reviewer blind review ≠ inter-rater validation; native second viewing includes order effects.
- Preprocessing is described neutrally ("native-resolution median filtering and local contrast enhancement"), never as guaranteed quality improvement.
