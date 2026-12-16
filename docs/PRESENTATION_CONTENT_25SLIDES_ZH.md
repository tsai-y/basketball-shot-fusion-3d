# 專題（一）口試簡報｜25 頁中文講稿與答辯備忘（同步對齊 `v4.1` 定稿版）

- **同步對應簡報檔**：[`Capstone_I_Oral_Defense_25Slides_v4_1.pptx`](Capstone_I_Oral_Defense_25Slides_v4_1.pptx) ／ [`Capstone_I_Oral_Defense_25Slides_v4_1.pdf`](Capstone_I_Oral_Defense_25Slides_v4_1.pdf)（2026-12-16 定稿，含備用頁共 31 頁）
- **簡報結構**：**P1–P25** 為 25 頁正式英文口試主簡報；**B1–B6（第 26–31 頁）** 為置於 P25（`Thank you`）之後、取消隱藏以完整匯出 PDF 的 6 頁 Q&A 備用投影片（放映到 P25 自然停住，Q&A 輸入 `26`–`31` ＋ `Enter` 即可秒跳）。
- **英文主講總字數與時長（P1–P25）**：共 **808 個英文單字**，備註預估合計 **510 秒（8 分 30 秒）**，安全落在 10 分鐘口試上限內。
- **實驗口徑與規範**：
  - 所有主成績均來自固定 8 個來源群組的驗證集（`N = 1,547` 支影片，`test_run = false`）；「兩次平均」為描述平均，不代表統計顯著。
  - 影像尺寸一律採 **高 × 寬（Height × Width）**，原片為 `240 × 320`。
  - 八類聯合辨識為主任務；衍生二元進球、排序與校準指標為次要分析；三分未進與四類未進球檢索為選模後之事後分析。
- **公開展示倉**：`https://github.com/tsai-y/basketball-shot-fusion-3d`

---

## P1｜從籃球轉播辨識投籃類型與進球結果
*章節：封面｜預估 17 秒*

**畫面重點（Slide Content）**
- CAPSTONE I     /     TAMKANG UNIVERSITY
- Long-term project
- Instance Segmentation and Teaching-Oriented Adaptation for Vision-Language Reinforcement Learning Agents in Strategy Games
- Yun-Kai Tsai, Yen-Wei Hu, / Wen-Chieh Hsieh and Chin-Yang Lo
- Advisor   Prof. Tzu-Chia Chen
- Basketball-51 [1]    /    Training frame

**英文講稿重點中文對照（對應英文口說）**
> 教練請我們從一批籃球回放中找出每一支三分未進球——我們究竟能找回多少？又會漏掉哪些投籃？
> *(EN: A coach asks us to find every missed three in a collection of basketball replays. How many can we find, and which shots will our system miss?)*

**中文答辯備忘**
- 若教練要找三分未進的回放，我們能從一批已剪好的短片中找回多少？第 23 頁用找回、漏掉和誤報的片數回答。
- 登記題目中的策略遊戲、實例分割與教學導向學習涵蓋兩學期。本學期完成投籃辨識、機率評估與二維裁切檢查，尚未量測教學成效或教練節省的時間。
- 等權平均是既有方法。本組的工作包括按轉播來源分組、用相同片段比較系統，以及逐片追查融合錯誤和裁切遺失的線索。

---

## P2｜專題範疇與動機：回放辨識如何輔助籃球教學與戰術回顧
*章節：PROJECT SCOPE & MOTIVATION｜預估 20 秒*

**畫面重點（Slide Content）**
- How does a shot inform strategy?
- Why use broadcast footage?
- Shot type and outcome help coaches find plays to review. Judging whether a shot was a good choice also requires context, such as defensive pressure.
- A broadcast shows the court and the play without extra sensors. Camera cuts, small objects and changes in viewpoint can hide key details.
- Two-semester plan     Solid outline = completed work        Dashed outlines = proposed work
- Capstone I / Clip recognition / Eight shot labels / and a crop audit
- Capstone II, phase 1 / Instance masks / Locate shooters, rims / and court lines
- Capstone II, phase 2 / Replay interface / Show clips and scores / with optional captions
- Capstone II, phase 3 / Adaptive ranking / Requires feedback / from coaches
- We classified pre-cut clips. Finding shots in full games remains a separate task.

**英文講稿重點中文對照（對應英文口說）**
> 投籃類型與進球結果能協助教練挑選待檢討的回合，但判斷出手選擇是否合理還需要防守脈絡。本學期我們先完成短片分類，下學期規劃實測回放輔助工具。
> *(EN: Shot type and outcome help coaches choose plays to review. Judging a decision also requires defensive context. This semester we classified clips. Next semester we plan to evaluate a replay tool.)*

**中文答辯備忘**
- 教練可用出手類型和進球結果整理回放。同樣是三分未進，可能來自空檔，也可能受到防守壓迫。這八個標籤無法判斷出手是否合理，或推論改變戰術會帶來什麼結果。
- 罰球 ft 是規則判給的出手機會，不能當作球員主動選擇的投籃位置。把它列入四類是為了沿用 Basketball-51 的標註。
- 現有轉播片就能做第一階段辨識，代價是球小、畫面會切換、各場鏡位不同。後續才規劃區域遮罩、回看介面與依教練回饋調整排序，優先順序見第 22 頁。

---

## P3｜研究問題：我們能否同時辨識投籃類型與進球結果？
*章節：RESEARCH QUESTION｜預估 27 秒*

**畫面重點（Slide Content）**
- **四種類型 × 兩種結果（8 類矩陣）**：`Miss`（`2p0`, `mp0`, `3p0`, `ft0`）× `Make`（`2p1`, `mp1`, `3p1`, `ft1`）
- Finding missed threes
- A coach wants to find missed threes (3p0). The clips last about six seconds and can show what happens after the shot.
- Four types × two outcomes
- Basketball-51 separates mid-range shots (mp) from other two-pointers (2p). The other types are threes (3p) and free throws (ft).
- Training examples from Basketball-51 [1]

**英文講稿重點中文對照（對應英文口說）**
> Basketball-51 將中距離與其他兩分球分開，加上三分球與罰球並搭配進／未進共八類；三分未進標為 `3p0`。短片包含出手後畫面，因此模型也可能利用記分板變化。
> *(EN: Basketball-51 separates mid-range shots from other two-pointers. Add threes and free throws, then combine each type with make or miss. That gives eight labels. A missed three is three P zero. These clips include the aftermath, so the model may also use scoreboard changes.)*

**中文答辯備忘**
- 標籤尾碼 0 表示未進，1 表示進球。3p0 是三分未進。mp 和 2p 都算兩分，資料集把中距離另外列出，我們沿用其標籤，沒有自訂距離分界。
- 每支短片約六秒，可能看得到出手後的記分板、球員反應與鏡頭移動。因此結果適用於回放辨識，不能解讀成出手前預測命中率。
- 若要確認模型是否依賴記分板，可固定同一批片段與其他條件，分別遮住記分板或限制出手後可見的時間，再比較表現。

---

## P4｜前人研究與定位：既有文獻如何塑形本組實驗設計
*章節：PRIOR WORK & POSITIONING｜預估 29 秒*

**畫面重點（Slide Content）**
- We compare complete systems. / Swin and the CNN use different Kinetics-400 weights [5], normalization and batch statistics.

| Prior work | What it offers | What we checked | Our decision |
| --- | --- | --- | --- |
| C3D [10] R(2+1)D-18 [4] | R(2+1)D separates spatial and temporal convolutions. | The default 112 × 112 crop in torchvision omits court context. | Use full frames and freeze running statistics in 37 BN layers. |
| ACA-Net [2] ResNet-50 | LSTA and TSCI add attention to a 2D network. | Would these modules also help Swin? | Test attention and image filtering separately. |
| Video Swin [3] Swin3D-T | Shifted windows link patches across frames. | Smaller windows exposed an indexing issue at 120 × 160. | Correct the indices and compare input sizes. |
| YOLOv8n [8] ByteTrack [9] | Detect people and balls, then track people. | YOLO missed 32 of 32 balls. Manual crops often lost the rim. | Keep the full frame. Test masks next semester. |


**英文講稿重點中文對照（對應英文口說）**
> 我們比較兩種動作辨識路線：CNN 分解空間與時間卷積，Swin 以位移視窗連結鄰近影格；兩者預訓練權重與正規化不同，因此屬於完整系統比較。我們也移植 ACA-Net 注意力並檢查球員裁切是否保留籃框。
> *(EN: We compared two ways to recognize motion. The CNN separates spatial and temporal filtering. Swin connects nearby frames through shifted windows. Their pretrained weights and normalization differ, so we compare complete systems. We also adapted attention from ACA-Net and checked whether player crops preserved the rim.)*

**中文答辯備忘**
- C3D 直接用三維卷積。R(2+1)D 則在殘差網路中把卷積拆成二維空間與一維時間兩步。112×112 是本次 torchvision 預訓練權重的預設裁切尺寸，模型也能接收 240×320 全畫面。
- 每次只送入一支影片，累積梯度不會增加單次 BatchNorm 的樣本數。因此固定 37 層預訓練統計量，縮放與平移參數仍可學習。
- ACA-Net 提供注意力模組的設計依據。我們依論文重建基準，另外設計並比較中位數濾波加 CLAHE。原論文沒有驗證本組這套前處理。
- Swin 在特定縮小視窗有 24,980/25,600 個相對位置索引錯位，修正細節見 B2。兩個分支的預訓練權重、正規化與批次統計處理也不同，分數反映整套系統的差異。

---

## P5｜從文獻到系統設計：為何保留全畫面並測試異質融合
*章節：FROM PRIOR WORK TO OUR DESIGN｜預估 19 秒*

**畫面重點（Slide Content）**
- Swin3D-T / +2.65 pp / Keep filtering
- Shot-type errors / Try larger frames
- Full frame / 240 × 320
- Swin + CNN / Equal weights
- Compare raw / and filtered / frames
- ACA rebuild / −1.16 pp / Keep raw frames
- Extra attention / Shot-type loss rose
- Tight crops / Often cut out / the rim
- Compare with / two Swin models
- Filtering
- At 120 × 160, filtering raised Swin accuracy by 2.65 points and lowered ACA accuracy by 1.16 points.
- System check
- We compared Swin + CNN with Dual-Swin on eight groups. Both pairs used equal weights.

**英文講稿重點中文對照（對應英文口說）**
> 三項實證決策塑形了候選系統：為 Swin 保留原尺寸濾波、在投籃類型損失上升時捨棄額外注意力，並保留全畫面；最後檢驗跨模型融合是否有幫助。
> *(EN: Three decisions shaped our system. We kept filtering for Swin, dropped extra attention when shot-type loss rose, and kept the whole frame. We then asked whether combining different models helped.)*

**中文答辯備忘**
- 先在 120×160 分別比較前處理。Swin 的準確率平均增加 2.65 個百分點，ACA 下降 1.16 個百分點，因此兩者採用不同設定。
- Swin 加上 LSTA 和 TSCI 後，投籃類型的損失增加。我們接著檢查輸入尺寸，想知道保留更多空間細節能否幫助辨識，尚未證實模型用了腳位或場線。
- 人工框檢查發現，放大出手者裁切範圍仍常切掉籃框。因此候選系統保留全畫面，再與事前指定的 Dual-Swin 比較。Dual-CNN 是事後補算的對照。

---

## P6｜評估切分：訓練與驗證使用互不重疊的來源群組
*章節：EVALUATION｜預估 25 秒*

**畫面重點（Slide Content）**
- Each dot represents one source group
- Why group clips?
- Clips from one broadcast share court markings, uniforms and camera angles.
- What the scores mean
- 35 training groups
- 8 validation groups
- We repeatedly selected models on these eight groups. Our project used the test set earlier. Independent evaluation requires new games.
- 7,192 clips
- 1,547 clips
- We removed 24 duplicate copies and excluded 10 clips with conflicting labels.

**英文講稿重點中文對照（對應英文口說）**
> 我們將同一場轉播的片段歸在同一組，避免熟悉球衣與地板標線讓辨識變容易。八組驗證集已反覆用於選模，且專案早期曾使用既有測試集，因此獨立評估需要全新比賽。
> *(EN: We kept clips from each broadcast together. Otherwise, familiar uniforms and court markings could make recognition easier. We reused eight groups for validation and model selection. Our project previously used the test set, so independent evaluation requires new games.)*

**中文答辯備忘**
- 原始 10,311 支影片中，移除 24 份同標籤重複副本，另隔離 5 對標籤衝突片。v160 和 v166 含相同檔案，51 個代碼合併為 50 個來源組，未逐一核對正式賽程。
- 訓練 35 組共 7,192 支，驗證 8 組共 1,547 支，既有測試 7 組共 1,538 支。labelrev1 只把一支訓練片從 3p1 改為 2p1，片數不變。
- 同一轉播的球衣、地板和鏡位相近，分組可減少這些線索跨集合重複。八組驗證片反覆用於選模，既有測試集也曾在早期使用，仍須保留新比賽做獨立評估。

---

## P7｜系統方法：如何為同一支影片合併兩個模型的預測
*章節：METHOD｜預估 30 秒*

**畫面重點（Slide Content）**
- Swin3D-T / 8 probabilities
- 50:50 average / Pick the class with the highest probability
- 50 frames / 240 × 320 pixels
- Full frame / Median filter and CLAHE
- R(2+1)D-18 / 8 probabilities
- Class probability = 0.5 × Swin probability + 0.5 × CNN probability
- Vary the 50 sampled frames. Apply the same flip and color adjustment throughout each clip.
- Training
- Use the same 50 evenly spaced frames for both models. Each model applies its own normalization.
- Validation

**英文講稿重點中文對照（對應英文口說）**
> 驗證時兩模型看完全相同的均勻 50 幀；訓練時隨機變動抽樣並對整段套用一致調色與翻轉。各模型依自身預訓練方式正規化後，逐類取兩者機率各半平均並選最高類；等權在比較前即已鎖定。
> *(EN: Both models see the same fifty frames at validation. During training, we vary the sample and apply each color change consistently across frames. Each model normalizes its inputs differently. We average the two probabilities for each class and choose the highest average. We fixed equal weights in advance.)*

**中文答辯備忘**
- 訓練保留首尾兩幀，中間分成 48 段各抽一幀。同一片的翻轉與調色參數一致，以免造成畫面跳動。驗證時兩個分支讀取相同的 50 幀，均勻取樣且不做隨機增強。
- 兩個分支各自使用預訓練時的正規化方式，先分別做 softmax，再把同類的兩個機率取平均。八個平均值中最高者就是預測標籤。
- 事前固定各占一半，避免在同一驗證集反覆調權重。各組雖然都有兩個模型，實際運算成本仍要另外量測。

---

## P8｜前處理：濾波改變局部對比，同時柔化細微紋理
*章節：METHOD｜預估 17 秒*

**畫面重點（Slide Content）**
- Original
- Median filter and CLAHE
- 1   Median filter
- A 3 × 3 filter reduces isolated noise. It can also blur net strands and small digits.
- 2   Local contrast
- At native size, we apply CLAHE [7] to the L channel in LAB with a 3 × 3 grid and an OpenCV clip limit of 0.8.
- Matched close-ups show the trade-off. We check its effect on validation performance.

**英文講稿重點中文對照（對應英文口說）**
> 請看籃網與記分板放大圖：中位數濾波柔化了細線，而局部對比增強讓部分暗部細節更清楚；我們接著在驗證集量測兩者合併的實際效果。
> *(EN: Look at the net and scoreboard. The median filter softens fine lines. Local contrast enhancement makes some details easier to see. We measured the combined effect.)*

**中文答辯備忘**
- 左右取自同一張訓練影格，籃網與記分板的局部放大範圍一致。模型仍讀整幀，局部圖只用來看細節。
- 先用 3×3 中位數濾波抑制孤立雜訊，再對 LAB 亮度通道套用 CLAHE，網格為 3×3，對比限制值為 0.8。兩步都在縮放前完成。
- 局部對比變強可能讓暗處較清楚，但無法找回濾掉的細網線或小字。單張圖只能展示這個取捨，驗證數字見第 11 頁。

---

## P9｜評估準則：我們如何選模與比較八類系統
*章節：EVALUATION｜預估 26 秒*

**畫面重點（Slide Content）**
- A mixed pair had to lower CE without lowering Macro-F1 relative to Dual-Swin.
- Dual-Swin averages class probabilities from runs s24 and s25. Validation uses unsmoothed labels.

| Metric | What it tells us |
| --- | --- |
| Cross-entropy (CE) | Confident errors cost more. We select the epoch with the lowest validation CE. |
| Eight-class accuracy | A prediction counts only when both shot type and outcome match. |
| Macro-F1 | Each of the eight classes contributes equally. |


**英文講稿重點中文對照（對應英文口說）**
> 我們選取未平滑交叉熵最低的輪次（對高信心誤判懲罰更重）。將兩次 Swin（`s24`、`s25`）平均為 `Dual-Swin` 後，每組混合配對都必須降低損失且不降低等權衡量八類的 Macro-F1。
> *(EN: We selected the checkpoint with the lowest unsmoothed cross-entropy. Confident mistakes cost more. We averaged two Swin runs, called s24 and s25. Each mixed pair had to beat that average on loss without reducing macro F1, which weights all classes equally.)*

**中文答辯備忘**
- 每輪用 1,547 支驗證片的真實類別機率計算負自然對數，再取平均。以未平滑八類 CE 最低的輪次為準，同分取較早輪，連續五輪沒改善就早停，最多 30 輪。
- 比較融合系統時，以 Dual-Swin 為事前對照，要求八類 CE 降低且 Macro-F1 不下降。Macro-F1 把八類 F1 等權平均。單模 CNN 對 Swin 的規則在 s24 是事後套用，s25 才事先訂定。
- 將同一類型的進球和未進機率加總，可算四類 CE。八類 CE 減去四類 CE 就是給定真實類型的條件結果 CE。中距離判對數另從八類最高機率標籤讀取類型，分母是 214。
- 曾在 120×160 嘗試條件雙分類頭，驗證 CE 為 0.8796、準確率 68.97%。同設定八類單頭為 0.8030、71.49%，因此保留單頭。

---

## P10｜評估準則：我們如何評估進球與未進（排序與機率校準）
*章節：EVALUATION｜預估 15 秒*

**畫面重點（Slide Content）**
- We add the four made-shot probabilities to calculate ROC-AUC, Brier score and ECE.
- All four measures come from the eight-class scores. We used no separate binary model in this comparison.

| Metric | What it tells us |
| --- | --- |
| Make/miss accuracy ↑ | How often the top class gives the correct outcome. |
| ROC-AUC ↑ | How well the model ranks made shots above misses. |
| Brier score ↓ | The average squared error between the predicted probability and the actual outcome (0 or 1). |
| Expected calibration error (ECE) ↓ | How closely predicted probabilities match observed make rates across ten bins. |


**英文講稿重點中文對照（對應英文口說）**
> 進球準確率直接讀取最高機率八類標籤的結果；排序與校準則將四個進球類別機率加總，這兩種判讀規則在少數片段可能不同。
> *(EN: For accuracy, we read the outcome of the winning class. For ranking and calibration, we add the four make probabilities. Those two rules can disagree.)*

**中文答辯備忘**
- 進球準確率直接讀八類最高機率標籤的尾碼。另把四個進球類別的機率加總，用於 ROC-AUC、Brier 與 ECE，沒有另訓練二分類器。
- ROC-AUC 衡量隨機抽一支進球和一支未進時，進球那支分數較高的比例，同分算一半。Brier 是預測進球機率與實際 0 或 1 之間的平均平方誤差。
- ECE 把進球機率分為十個等寬區間，計算各區平均預測值與實際進球率的絕對差，再按片數加權。分箱方式會影響結果。
- 若改用合計進球機率達 0.5 作決策，兩組混合會分別有 3 支與 11 支改判。這只用於事後核對，沒有更換主結果的判定方式。

---

## P11｜前處理驗證：濾波後 Swin 準確率上升、ACA 重建下降
*章節：PREPROCESSING｜預估 16 秒*

**畫面重點（Slide Content）**
- Eight-class validation at 120 × 160 pixels. Compare raw and filtered inputs within each model.
- After filtering, Swin gained 2.65 percentage points and ACA lost 1.16 points.
- We compared our ACA reconstruction and Swin with their own raw baselines at this size only.

| Model | Input | CE ↓ | Accuracy ↑ | Macro-F1 ↑ |
| --- | --- | --- | --- | --- |
| ACA, one run | Raw | 1.0621 | 61.99% | 0.4870 |
| ACA, one run | Filtered | 1.0548 | 60.83% | 0.4528 |
| Swin, two-run mean | Raw | 0.8646 | 68.42% | 0.5433 |
| Swin, two-run mean | Filtered | 0.8064 | 71.07% | 0.5932 |


**英文講稿重點中文對照（對應英文口說）**
> 在 `120 × 160` 較小畫面下，濾波降低了兩套系統的損失；ACA 重建版準確率下降，但 Swin 提升了將近三個百分點。
> *(EN: With smaller frames, filtering lowered loss for both systems. Accuracy fell for our ACA reconstruction but rose by almost three percentage points for Swin.)*

**中文答辯備忘**
- 只在同一模型內比較原片與濾波。ACA 是一次結果，Swin 是兩次的描述性平均，不能據此把差異完全歸因於模型架構。
- ACA 的 CE 從 1.0621 微降至 1.0548，但準確率下降 1.16 個百分點，Macro-F1 下降 0.0342。Swin 兩次準確率都提高，平均增加 2.65 個百分點。
- 這項比較的輸入都是 120×160。後續原尺寸 Swin 和 CNN 沿用濾波，尚未分別驗證在 240×320 的效果。

---

## P12｜誤差拆解：額外注意力模組提高了投籃類型損失
*章節：ERROR ANALYSIS｜預估 17 秒*

**畫面重點（Slide Content）**
- We adapted LSTA and TSCI from ACA-Net [2] for Swin at 120 × 160 in run s24.
- The increase in shot-type loss outweighed the improvement in outcome loss.
- We used true shot types only for error analysis and calculated changes before rounding.
- Could larger frames preserve foot positions and court lines?

| Validation loss | Swin | With LSTA + TSCI | Change |
| --- | --- | --- | --- |
| Shot type | 0.4863 | 0.5688 | +0.0825 |
| Outcome given the true type | 0.3167 | 0.2884 | −0.0282 |
| Total eight-class CE | 0.8030 | 0.8572 | +0.0542 |


**英文講稿重點中文對照（對應英文口說）**
> 誤差拆解顯示，加入注意力雖降低了給定類型下的結果損失，但投籃類型損失上升更多——這促使我們追問：更大畫面能否保留球場標線與腳步位置？
> *(EN: In our error analysis, attention reduced outcome loss for a given shot type. But shot-type loss rose more. Could larger frames preserve court markings and foot positions?)*

**中文答辯備忘**
- 在 120×160 的 Swin s24 加入 LSTA 與 TSCI，前者整合不同時間長度的資訊，後者結合空間與特徵通道資訊。兩個模組一起加入，無法分別估計效果。
- 投籃類型 CE 增加 0.0825，條件結果 CE 變化為 −0.0282，八類總 CE 增加 0.0542。各差值先以未四捨五入的原始數字計算，再各自取四位小數。
- 用真實聯合類別機率除以該類型的進球與未進機率總和，可得條件機率。真實類型只用於事後拆解錯誤。類型損失增加促使我們檢查輸入尺寸，還無法指出模型忽略了哪些線索。

---

## P13｜輸入尺寸：Swin 於原生尺寸達到最高準確率
*章節：INPUT SIZE｜預估 22 秒*

**畫面重點（Slide Content）**
- Mean accuracy across two runs
- 120 × 160
- 224 × 224
- 240 × 320
- Same frame at each input shape (H × W)
- With label smoothing of 0.05 [6], accuracy rose 3.07 percentage points from square to native frames.
- Pixel count, aspect ratio and feature grid all changed. B4 shows the s24 comparisons.

| Input | Smoothing | Accuracy |
| --- | --- | --- |
| 120 × 160 | Off | 71.07% |
| 224 × 224 | 0.05 | 74.56% |
| 240 × 320 | 0.05 | 77.63% |


**英文講稿重點中文對照（對應英文口說）**
> 在相同標籤平滑設定下，原生尺寸比方形畫面高出約三個百分點的準確率；由於像素量與長寬比同時改變，無法單獨拆解原因，最終比較採用原生尺寸。
> *(EN: With the same label smoothing, native frames gained three accuracy points over square frames. Both pixel count and shape changed, so we cannot isolate the reason. We chose the native shape for the final comparison.)*

**中文答辯備忘**
- 這頁是兩次的平均。224×224 和 240×320 都用 0.05 標籤平滑，準確率從 74.56% 升至 77.63%，相差 3.07 個百分點。像素數、長寬比和特徵圖網格同時改變。
- 中距離類型判對數在 s24 從 112 降到 92，在 s25 從 72 升到 116。兩次方向不同，整體準確率提高未必表示中距離也改善。
- 120×160 這列沒用平滑。原尺寸缺少關閉平滑的對照，無法單獨估計原尺寸下的平滑效果。B4 列出 s24 的組合。

---

## P14｜模型互補分析：不同模型是否能互相修正錯誤？
*章節：MODEL COMPARISON｜預估 19 秒*

**畫面重點（Slide Content）**
- Each cell shows correct predictions after fusion divided by the number of clips in that group.
- The s24 mixed pair kept 169 correct answers when only one model was right. Dual-CNN kept 167 on a different set of clips.
- Net gains over the CNN alone were 32 clips in s24 and 29 in s25. * Includes CNN s25 (see P15 and B2).

| Model pair | Both right | Exactly one right | Both wrong |
| --- | --- | --- | --- |
| Dual-Swin | 1,094 / 1,094 | 133 / 214 | 1 / 239 |
| Swin + CNN s24 | 1,134 / 1,134 | 169 / 232 | 2 / 181 |
| Swin + CNN s25* | 1,033 / 1,033 | 194 / 308 | 1 / 206 |
| Dual-CNN* (post hoc) | 1,120 / 1,120 | 167 / 232 | 1 / 195 |


**英文講稿重點中文對照（對應英文口說）**
> 當只有一個模型答對時，第一組混合配對保住 169 支正確預測，雙 CNN 則在另一批片段保住 167 支——顯示即使同架構模型也能彼此互補。
> *(EN: When just one model was right, the first mixed pair retained 169 correct answers. Two CNNs retained 167 on a different set of clips. Even similar models can complement each other.)*

**中文答辯備忘**
- 每列把 1,547 支片分成兩個模型都對、恰一個對、兩個都錯。分母是該情形的片數，分子是平均機率後答對的片數。兩個模型也可能選了不同的錯誤答案。
- 只有 CNN 判對時，混合 s24 保住 94/139，只有 Swin 判對時保住 75/93。s25 依序保住 81/166 和 113/142。相對各自的 CNN 單模，融合淨增 32 和 29 支。
- 混合 s24 與 Dual-CNN 恰一個判對的片數都是 232，但影片集合不同。只看 169 與 167 的差距，無法證明不同架構比較互補。
- 兩個分支同次的資料與分類頭種子有配對。星號表示含 CNN s25，其全域亂數設定偏離該次計畫，分數影響未知。Swin 沿用既有設定，兩者的實際紀錄見 B2。

---

## P15｜八類主結果：兩組異質配對皆通過 Dual-Swin 門檻
*章節：EIGHT-CLASS RESULTS｜預估 30 秒*

**畫面重點（Slide Content）**
- We compared each pair with Dual-Swin on 1,547 validation clips. We added Dual-CNN afterward.
- Only s24 beat Dual-CNN on all three metrics. The s25 pair corrected 61 Dual-Swin errors and added 61, tying on accuracy.
- * CNN s25 used the planned data and head seeds. Its global seeds differed from the plan. The effect is unknown. B2 lists the settings for both model families.

| Model pair | CE ↓ | Accuracy ↑ | Macro-F1 ↑ |
| --- | --- | --- | --- |
| Dual-Swin | 0.6340 | 79.38% | 0.7390 |
| Swin + CNN s24 | 0.5452 | 84.36% | 0.7954 |
| Swin + CNN s25* | 0.6152 | 79.38% | 0.7403 |
| Dual-CNN* (post hoc) | 0.5862 | 83.26% | 0.7827 |


**英文講稿重點中文對照（對應英文口說）**
> 兩組混合配對皆通過預設門檻，分別達 `84.36%` 與 `79.38%` 準確率；但僅第一組勝過事後補算的雙 CNN。第二組相對 `Dual-Swin` 救回與新增錯誤各 61 支，且其 CNN 全域種子偏離原計畫，影響仍未知。
> *(EN: Both mixed pairs met our criteria. The first reached eighty-four percent accuracy and the second reached seventy-nine. Only the first beat the two-CNN pair we added afterward. The second corrected 61 errors and introduced 61. Its CNN used different global seeds than planned. The impact remains unknown.)*

**中文答辯備忘**
- 對照 Dual-Swin，混合 s24 修正 103 支、新增 26 支錯誤，淨增 77 支。混合 s25 修正與新增錯誤各 61 支，總答對數同為 1,228，Macro-F1 只增加約 0.00134。
- 兩組都達到 CE 降低且 Macro-F1 不下降的門檻。改與事後加入的 Dual-CNN 比，s24 多答對 17 支，s25 少答對 60 支。只有 s24 在八類三項指標都勝出。
- 兩個分支的資料及分類頭種子依次配對。Swin 與 CNN 在 s25 的 Python、NumPy、Torch CPU 全域種子都仍為 20261024，CUDA 記錄為 20264025。Swin 沿用原規格，CNN s25 偏離計畫。
- 星號標出含 CNN s25 的結果。影響大小與方向未知，兩次比較也共用同一批驗證片，因此保留混合系統為候選，尚不能宣稱穩定勝出。這些分數僅描述兩次實驗，沒有統計顯著性結論。

---

## P16｜進／未進結果：兩組異質配對提升進球排序，但校準誤差上升
*章節：MAKE/MISS RESULTS｜預估 23 秒*

**畫面重點（Slide Content）**
- Compared with Dual-Swin, both mixed pairs had lower Brier scores and higher calibration error.
- CNN s24 alone led all eight systems on make/miss accuracy (94.89%). Dual-Swin had the lowest ECE (0.0188).
- * These pairs include CNN s25. See B1 for all eight systems and B2 for random seed settings.

| Model pair | Accuracy ↑ | ROC-AUC ↑ | Brier ↓ | ECE ↓ |
| --- | --- | --- | --- | --- |
| Dual-Swin | 92.05% | 0.9712 | 0.0611 | 0.0188 |
| Swin + CNN s24 | 94.57% | 0.9822 | 0.0442 | 0.0247 |
| Swin + CNN s25* | 91.98% | 0.9753 | 0.0582 | 0.0343 |
| Dual-CNN* (post hoc) | 94.83% | 0.9814 | 0.0466 | 0.0522 |


**英文講稿重點中文對照（對應英文口說）**
> 兩組混合配對對進球的排序皆優於雙 Swin，但校準誤差反而上升——說明排序分數提高不保證機率更可靠。若單看進或未進，第一組單模 CNN 居八套系統之冠。
> *(EN: Both mixed pairs ranked made shots better than two Swin models, yet their calibration error rose. A higher ranking score does not guarantee reliable probabilities. For make or miss alone, the first CNN led all eight systems.)*

**中文答辯備忘**
- CNN s24 的 94.89% 是由八類最高機率標籤推得的進球準確率，八類準確率為 82.29%。若需求只有進球判讀，這個單模值得納入成本比較。
- 相對 Dual-Swin，兩組混合都提高 ROC-AUC、降低 Brier，但十等寬區間的 ECE 都高於 0.0188。逐片平方誤差減少和分箱後的校準落差增加可以同時發生。
- 本次只量測校準情形，沒有在驗證片上重新調整機率。混合 s25 與 Dual-CNN 都含 CNN s25，星號標記它偏離全域種子計畫。Swin 採原有規格，資料與分類頭仍有配對，影響未知。

---

## P17｜跨來源穩健性：`s25` 的損失優勢高度仰賴 `v113` 群組
*章節：ROBUSTNESS｜預估 20 秒*

**畫面重點（Slide Content）**
- CE difference by group (Swin + CNN minus Dual-Swin)
- Groups with lower CE
- s24    7 of 8
- s25    4 of 8
- Without v113, s25 had higher CE than Dual-Swin (0.5201 vs. 0.5084).
- Negative values favor fusion. The main results include all eight groups.

**英文講稿重點中文對照（對應英文口說）**
> 第一組配對在七個群組降低損失，第二組僅在四個群組降低；一旦排除 `v113` 群組，`s25` 的損失優勢就會反轉。主比較仍完整保留全部八組。
> *(EN: The first pair lowered loss in seven groups. The second did so in four. Excluding group V one one three reversed its advantage. We kept all eight in the main comparison.)*

**中文答辯備忘**
- 每根柱是該組混合系統的八類 CE 減掉 Dual-Swin 的 CE，負值代表混合較低。s24 在八組中的七組較低，s25 只有四組。整體 CE 按片數加權。
- v113 占 211/1,547 支，混合 s25 在這組低了 0.2116。若只看其餘 1,336 支，s25 為 0.5201，反而比 Dual-Swin 的 0.5084 高 0.0117。
- v113 的改善幅度大，絕對損失仍高。Dual-Swin 在這組的 CE 為 1.4293，兩組混合降至 1.2591 和 1.2177。下一頁看的是其中一種錯誤，兩項觀察可以並存。
- 這項事後分析沿用固定預測，沒有重訓或重選輪次。主結果始終保留八組。

---

## P18｜誤差集中度：超過六成的 `mp → 2p` 誤判來自 `v113`
*章節：ERROR ANALYSIS｜預估 20 秒*

**畫面重點（Slide Content）**
- We count mid-range shots (mp) and other two-pointers (2p) by shot type, regardless of outcome.
- Group v113 contained 55 of 214 mid-range shots (25.7%). The s24 pair identified 8 of those 55 correctly and the s25 pair identified 12.
- Camera angles and labeling criteria need review. We kept all validation labels unchanged.

| Mid-range measure | Swin + CNN s24 | Swin + CNN s25 |
| --- | --- | --- |
| Recall across 214 true mp clips | 109 / 214  (50.9%) | 115 / 214  (53.7%) |
| Precision among predicted mp clips | 109 / 157  (69.4%) | 115 / 198  (58.1%) |
| Mid-range shots mistaken for 2p | 72 | 69 |
| Share of those errors from v113 | 46 / 72  (63.9%) | 42 / 69  (60.9%) |


**英文講稿重點中文對照（對應英文口說）**
> `v113` 群組占全部中距離投籃的四分之一，卻占了超過六成與其他兩分球混淆的錯誤；下結論前仍須先檢視鏡頭視角與標註判準。
> *(EN: That group contained a quarter of the mid-range shots but over sixty percent of those confused with other two-pointers. We need to check camera angles and labeling criteria before drawing conclusions.)*

**中文答辯備忘**
- 本頁只問最高機率標籤的類型是否為 mp。兩次各答對 109 和 115 支，若還要求進球結果正確，就只剩 105 和 107 支。預測 mp 的片數由 s24 的 157 增至 s25 的 198，召回率上升，精確率下降。
- v113 占全部中距離的 55/214，約四分之一。若分母改成所有 mp 誤判為 2p 的片段，v113 卻占 46/72 和 42/69，兩次都超過六成。
- v113 內的中距離召回為 8/55 和 12/55，其餘七組為 101/159 和 103/159。鏡頭角度、出手分布與標註分界都值得複查，現有資料不足以裁定錯標。驗證標籤維持原樣。

---

## P19｜定位稽核：出手者裁切經常切掉整個籃框標註框
*章節：LOCALIZATION｜預估 19 秒*

**畫面重點（Slide Content）**
- 0 of 32
- 25 of 25
- 23 of 25
- labeled balls matched by YOLOv8n [8] at confidence ≥ 0.10 and IoU ≥ 0.50
- crops lost over half the area of the rim box
- crops lost the entire rim box
- We checked 64 frames from 16 training clips. In 25 frames, we could mark both the shooter and the rim.
- We doubled the width and height of each hand-drawn shooter box and measured overlap with the rim box.
- We kept full frames. We have yet to measure the effect of cropping on classification.
- Basketball-51 [1]  /  Manual training-frame boxes

**英文講稿重點中文對照（對應英文口說）**
> 裁切會有幫助嗎？我們人工框出出手者並將寬高各放大兩倍，結果 25 張中仍有 23 張完全失去籃框標註框，支持本階段保留完整畫面。
> *(EN: Would cropping help? We drew boxes around shooters and doubled their width and height. Even then, twenty-three of twenty-five crops lost the entire rim box. This supports keeping the full view.)*

**中文答辯備忘**
- 從 16 支訓練片各抽 4 幀。其中 25 幀可同時人工標出出手者與籃框。以人工出手者框為中心，寬高各放大兩倍後，23/25 的裁切範圍完全沒有涵蓋人工籃框標註框，25/25 都損失超過一半的標註框面積。
- 人工球框的中位尺寸約高 11、寬 10 像素。以信心至少 0.10、IoU 至少 0.50 配對，未微調的 YOLOv8n 在 32 個球框上命中 0 個。結論只限這個模型和樣本。
- 前一項即使用人工框也會發生，與偵測器能否找到出手者是兩個問題。這次只量矩形框的幾何覆蓋，尚未量裁切對分類準確率的影響。

---

## P20｜企業參訪：光紅建聖（EZconn Corporation）參訪交流
*章節：INDUSTRY VISIT｜預估 17 秒*

**畫面重點（Slide Content）**
- November 20, 2026
- AI at work
- We learned how EZconn uses AI in its offices and factories.
- Our question
- If reviewers disagree about a blurry frame, should AI decide?
- The speakers’ advice
- People should agree on the criteria before asking AI to apply them.
- Team photo  /  EZconn Corporation Q&A session

**英文講稿重點中文對照（對應英文口說）**
> 在光紅建聖參訪時，我們請教當人工對模糊影像意見不一致時該由誰決定；講者建議應先讓人對判準達成共識，再交由 AI 套用。
> *(EN: At EZconn we asked who should decide when people disagree about a blurry image. The speakers suggested agreeing on criteria before asking AI to apply them.)*

**中文答辯備忘**
- 2026 年 11 月 20 日參訪光紅建聖（光聖）。沈毓翔工程師介紹辦公室與工廠的 AI 應用，Fiona 分享製造業的職場經驗。照片取自當天交流。
- 組員曾對模糊影格有不同判斷，因此詢問何時可以交由 AI 處理。現場建議先讓人對可判與不可判的條件取得共識，再交由系統協助。這是討論摘要，沒有逐字引用。
- 我們將這項建議用於固定資料版本、允許人工標記不確定，以及先做小規模裁切檢查。各項結果都由團隊自行量測。

---

## P21｜企業參訪落地：我們如何將光聖建議應用於本專題
*章節：INDUSTRY VISIT｜預估 19 秒*

**畫面重點（Slide Content）**
- The reviewer saw 50 frames first, then all frames. Familiarity and extra frames may both have helped.

| Lesson from the visit | What we did in our project |
| --- | --- |
| Keep data consistent | We fixed the source groups and checked file hashes before comparing models. |
| Allow uncertainty | One reviewer marked 3 of 24 clips unclear at 224 × 224 and 1 of 24 on a second pass at native size. |
| Run a small pilot | The crop study showed how often the rim disappeared. We kept the full frame. |


**英文講稿重點中文對照（對應英文口說）**
> 我們讓單一判讀者可將模糊片段標為不確定：首次觀看有 3 支不確定，第二次原尺寸複看剩 1 支；但判讀者已看過片段且第二次可檢視全部影格。
> *(EN: We allowed one reviewer to mark uncertain clips. Three were unclear initially, and one remained unclear on review. The reviewer had seen the clips before and could inspect more frames.)*

**中文答辯備忘**
- 同一位判讀者先看每支抽樣 50 幀的 224×224 版本，再看同一批 24 支訓練片的 240×320 原尺寸全部影格。兩次都可標記不確定。
- 不確定從 3 支降至 1 支，符合資料集類型標籤的片數從 17/24 增至 19/24。第二次同時改變解析度和可見幀數，又可能受觀看順序與熟悉度影響，無法把差異單獨歸給解析度。
- 只有一位判讀者，無法估計跨人一致性。這次檢查用於辨認容易混淆的情形，沒有據此更動驗證標籤。

---

## P22｜專題（二）路線圖：下學期如何分階段驗證回放輔助工具
*章節：CAPSTONE II ROADMAP｜預估 32 秒*

**畫面重點（Slide Content）**
- First, we will check both models’ random seeds and reserve new games for independent evaluation.
- Optional vision-language captions will require human checks against the clips. Full-game search is outside the core plan.

| Planned work | Why it matters | How we will test it |
| --- | --- | --- |
| Jan–Feb Instance masks | Shooter crops lost the entire rim box in 23 of 25 frames. | Measure mask IoU. Compare CE and mid-range recall on full frames with and without masks. |
| Mar–Apr Replay interface | Calibration error rose with fusion. Will the tool help coaches find clips faster? | Time clip searches with and without the tool. Compare Brier and ECE before and after calibration. |
| Apr–May Optional ranking | Recall reached 91.0–96.3% for missed threes but only 53.7–54.5% for missed mid-range shots. | With coach feedback, compare a contextual bandit and a fixed ranking by useful clips per minute. |


**英文講稿重點中文對照（對應英文口說）**
> 下學期我們將測試出手者與籃框遮罩能否改善中距離召回、實測有無輔助工具的找片時間、在新比賽檢驗校準並逐句人工核對任何生成說明；若取得教練回饋，將以每分鐘找到的有用片段數比較自適應與固定排序。
> *(EN: Next semester we will test whether masks for shooters and rims improve mid-range recall. We will time clip searches with and without our tool, check calibration on new games and verify any generated captions against the video. With coach feedback, we can compare adaptive and fixed rankings by useful clips per minute.)*

**中文答辯備忘**
- 專題二先保留未參與開發的新比賽，修正並核對 CNN s25 全域亂數設定。待模型、校準和評估規則確定後，再用新比賽獨立比較 Dual-Swin、混合系統與 Dual-CNN。
- 第一階段先標註部分訓練影格，定位出手者、籃框和場線。以人工輪廓為準計算遮罩 IoU，再用相同片段比較全畫面與加遮罩的八類 CE 和中距離召回率。若定位不可靠就回退全畫面，仍計入整體評分。
- 回看介面與人工逐片查找使用難度相近的任務，比較找到指定數量正確片段的時間，同列誤報和未完成率。校準僅用開發資料，在新場次比較校準前後的 Brier 與 ECE。若加入視覺語言模型，人工逐句核對影片和分數，回報無依據陳述占比。
- 三分未進召回率為 91.0–96.3%，中距離未進僅 53.7–54.5%。第三階段若取得教練回饋，才用情境式多臂賭徒模型調整排序，與固定排序在相同時間內比較每分鐘找到的有用片段數。沒有回饋就保留固定排序。
- 驗證困難的片段未必符合教學需求。以教練在相同任務下判為有用的片段計數，讓同一位教練交替使用兩種排序，平衡順序並固定時間。這個指標衡量檢索效率，學習成效仍需另設評估。

---

## P23｜結論：於預切回放中找回 91–96% 的三分未進球
*章節：CONCLUSION｜預估 24 秒*

**畫面重點（Slide Content）**
- Missed threes
- Eight-class results
- Next steps
- Of 356 missed threes, / s24 found 343 and / s25 found 324.
- Both pairs met our Dual-Swin criteria. Only s24 beat Dual-CNN on all three eight-class metrics.
- Verify the seed settings and test whether shooter position and court lines improve mid-range recall on new games.
- Accuracy / s24   84.36% / s25   79.38%
- Recall 91.0–96.3% / Precision 87.1–88.4%
- Fusion remains a candidate.
- This follow-up used the same 1,547 validation clips. We have yet to measure performance on new games.

**英文講稿重點中文對照（對應英文口說）**
> 回到開場的教練問題：我們找回 91% 至 96% 的三分未進球（精確率約 88%），但僅找回約一半的中距離未進球；在新比賽完成獨立評估前，異質融合仍定位為候選系統。
> *(EN: Back to our coach. We found between ninety-one and ninety-six percent of missed threes, with about eighty-eight percent precision. We found only half the missed mid-range shots. Fusion remains a candidate until we evaluate it on new games.)*

**中文答辯備忘**
- 在 1,547 支預切驗證片中，篩出最高機率標籤為 3p0 的片段。真正三分未進共 356 支，混合 s24 找回 343 支、誤報 45 支、漏掉 13 支。s25 找回 324 支、誤報 48 支、漏掉 32 支。
- 召回率用 356 作分母，分別為 96.3% 和 91.0%。精確率用各自回傳的 388 與 372 支作分母，分別為 88.4% 和 87.1%。這是選模後的檢索分析。
- 兩組混合都通過 Dual-Swin 門檻，只有 s24 在八類 CE、準確率和 Macro-F1 都勝過 Dual-CNN。單看三分未進，Dual-CNN 的召回率達 96.91%，精確率為 86.25%。
- 融合仍是候選。後續須核對 CNN s25 的全域亂數、用新比賽獨立評估，並檢查腳位和場線對中距離辨識的幫助。整場搜尋能力與教練省下的時間尚未量測。

---

## P24｜參考文獻與資料來源（References）
*章節：REFERENCES｜預估 4 秒*

**畫面重點（Slide Content）**
- [1] Shakya et al. (2021). Basketball-51. CS & IT, 11(7), 141–153.
- [2] Zhang et al. (2024). ACA-Net. Frontiers in Neurorobotics, 18, 1471327.
- [3] Liu et al. (2022). Video Swin Transformer. CVPR, 3202–3211.
- [4] Tran et al. (2018). A Closer Look at Spatiotemporal Convolutions for Action Recognition. CVPR, 6450–6459.
- [5] Kay et al. (2017). The Kinetics Human Action Video Dataset. arXiv:1705.06950.
- [6] Szegedy et al. (2016). Rethinking the Inception Architecture for Computer Vision. CVPR, 2818–2826.
- [7] Zuiderveld (1994). Contrast Limited Adaptive Histogram Equalization. Graphics Gems IV, 474–485.
- [8] Jocher et al. (2023). Ultralytics YOLOv8 [software]. github.com/ultralytics/ultralytics
- [9] Zhang et al. (2022). ByteTrack: Multi-object Tracking by Associating Every Detection Box. ECCV, 1–21.
- [10] Tran et al. (2015). Learning Spatiotemporal Features with 3D Convolutional Networks. ICCV, 4489–4497.

**英文講稿重點中文對照（對應英文口說）**
> 以上為本專題使用的主要資料集與方法參考文獻。
> *(EN: These are our main references.)*

**中文答辯備忘**
- 資料與標籤來自 Basketball-51 [1]。ACA-Net [2]、Video Swin [3]、R(2+1)D [4] 和 C3D [10] 提供模型設計背景，Kinetics-400 [5] 是預訓練資料來源。
- 標籤平滑見 [6]，CLAHE 見 [7]，偵測與追蹤見 [8]、[9]。本組的前處理組合、分組驗證分數與人工框結果另列在各頁資料來源，不能當成原論文報告的結果。

---

## P25｜結尾致謝與專案展示倉（Thank You）
*章節：Thank you｜預估 3 秒*

**畫面重點（Slide Content）**
- Thank you
- Questions and discussion
- Project repository
- github.com/tsai-y/basketball-shot-fusion-3d
- **答辯備用頁快速跳轉索引（放映時輸入頁碼＋`Enter`）**：`26` → **B1**（八套系統總表）、`27` → **B2**（工程檢核與雙架構種子）、`28` → **B3**（`v165` 雙錯救回實例）、`29` → **B4**（輸入尺寸與標籤平滑 `s24`）、`30` → **B5**（訓練集人工與偵測稽核）、`31` → **B6**（四類未進球檢索與三大貢獻）。

**英文講稿重點中文對照（對應英文口說）**
> 感謝各位委員聆聽，歡迎提問與指教。
> *(EN: Thank you. We welcome your questions.)*

**中文答辯備忘**
- 若問單模與融合的完整分數，請看 B1。全域種子、Swin 索引與 CNN 批次統計見 B2。兩個模型都判錯卻能救回的實例見 B3。
- 尺寸和平滑的比較見 B4，盲評及人工框的分母見 B5，四類未進球檢索與研究貢獻見 B6。若追問評估公式，八類與類型拆解見第 9 頁，進球機率與校準見第 10 頁。

---

# 備用投影片（B1–B6，第 26–31 頁，不納入 10 分鐘主講）

## B1（第 26 頁）｜八套系統於相同 1,547 支驗證集完整比較
*章節：BACKUP B1｜Q&A 備用頁（按 `26` ＋ `Enter` 直達）*

**畫面重點（Slide Content）**
- Losses cover the joint label, shot type and outcome given type. The mp column counts hits out of 214.
- Compared with Dual-Swin, s24 corrected 103 errors and added 26. In s25, the counts were 61 and 61.
- * Includes CNN s25. B2 lists the random seeds for both model families. We added Dual-CNN after selection.

| System | CE by task | Acc. | Macro-F1 | mp | Binary | AUC / Brier / ECE |
| --- | --- | --- | --- | --- | --- | --- |
| Swin s24 | .6917 / .4478 / .2439 | 79.31% | .7301 | 92 | 91.92% | .9651 / .0647 / .0314 |
| CNN s24 | .6078 / .4385 / .1692 | 82.29% | .7697 | 109 | 94.89% | .9810 / .0434 / .0229 |
| Mixed s24 | .5452 / .3799 / .1653 | 84.36% | .7954 | 109 | 94.57% | .9822 / .0442 / .0247 |
| Swin s25 | .7330 / .4753 / .2577 | 75.95% | .7061 | 116 | 90.11% | .9618 / .0745 / .0324 |
| CNN s25* | .6912 / .4610 / .2302 | 77.50% | .7146 | 111 | 91.66% | .9705 / .0642 / .0481 |
| Mixed s25* | .6152 / .4106 / .2047 | 79.38% | .7403 | 115 | 91.98% | .9753 / .0582 / .0343 |
| Dual-Swin | .6340 / .4178 / .2162 | 79.38% | .7390 | 108 | 92.05% | .9712 / .0611 / .0188 |
| Dual-CNN* | .5862 / .4093 / .1769 | 83.26% | .7827 | 112 | 94.83% | .9814 / .0466 / .0522 |


**英文講稿重點中文對照（對應英文口說）**
> 此表列出全部八套系統：第一組混合配對在八類準確率居冠，事後補算的雙 CNN 居次。
> *(EN: Here are all eight systems. The first mixed pair led on eight-class accuracy. Two CNNs came next. We added that comparison after setting our selection rule.)*

**中文答辯備忘**
- 三項 CE 依序為八類聯合標籤、四類投籃類型，以及給定真實類型的進球結果，各自四捨五入。mp 欄是 214 支中距離中類型判對的支數，Binary 欄讀取八類最高機率標籤的進球結果。
- 事前對照是 Dual-Swin。事後補算的 Dual-CNN 答對 1,288/1,547 支，混合 s24 比它多答對 17 支，混合 s25 少答對 60 支。每一對模型都沿用已選定的權重，逐類等權平均機率。
- 星號涵蓋 CNN s25、混合 s25 和 Dual-CNN。兩種架構的全域 CPU 種子在 s25 都仍為 20261024，CUDA 記錄為 20264025。資料和分類頭仍按次配對，Swin 沿用原規格，CNN s25 偏離計畫，影響未知。
- 另做每次留一來源組的配重分析，兩組混合 CE 為 0.5459 和 0.6176。這只檢查融合權重，沒有重新訓練整套模型，也沒有提供獨立的新比賽結果。

---

## B2（第 27 頁）｜兩次訓練之工程檢核與雙架構亂數種子紀錄
*章節：BACKUP B2｜Q&A 備用頁（按 `27` ＋ `Enter` 直達）*

**畫面重點（Slide Content）**
- Frozen CNN statistics
- All 111 buffers in the 37 CNN BatchNorm layers matched the pretrained values. The scale and bias remained trainable.
- Seeds in both model families
- Both models used CPU seed 20261024 in both runs. CUDA used 20264024 for s24 and 20264025 for s25. The impact of the CNN s25 mismatch is unknown.
- Swin window indexing
- At 120 × 160, the 8 × 4 × 5 window needed 24,980 of 25,600 index entries corrected.

**英文講稿重點中文對照（對應英文口說）**
> 兩種架構在兩次執行皆使用了不同的分類頭與資料種子，但全域 CPU 種子維持固定、CUDA 跟隨分類頭種子，與第二次 CNN 計畫衝突，需受控重跑才能量測影響。
> *(EN: In both model families, the two runs used different head and data seeds. Global CPU seeds stayed fixed, and CUDA followed the head seed. This conflicted with the second CNN plan. We need a controlled rerun to measure the effect.)*

**中文答辯備忘**
- 原始紀錄顯示，Swin 與 CNN 的 Python、NumPy、Torch CPU 全域種子在 s24 和 s25 都是 20261024。兩個架構的 CUDA 種子在 s24 記為 20264024，s25 記為 20264025，與各次分類頭種子相同。
- 兩種架構的資料順序、時間抽樣、空間增強和分類頭種子都按次配對。Swin 沿用既有規格，星號標記偏離全域種子計畫的 CNN s25 及含它的組合。影響未知，不能把 CNN 三分進球召回從 156/173 降至 87/173 直接歸因於此。
- Swin 的 8×4×5 縮小視窗若直接截取原索引矩陣，會有 24,980/25,600 個位置不符。我們改用實際座標取行列，完整 8×7×7 視窗的輸出與梯度仍相同。
- CNN 的 37 層 BatchNorm 各有移動平均、變異數與批次計數。最佳與最後一輪模型的 111 個緩衝張量都與預訓練值一致，縮放與平移參數仍可訓練。

---

## B3（第 28 頁）｜融合如何救回一支中距離進球（`mp1_v165_004917`）
*章節：BACKUP B3｜Q&A 備用頁（按 `28` ＋ `Enter` 直達）*

**畫面重點（Slide Content）**
- Class probabilities for three of the eight labels
- Validation clip from v165, s24
- Fusion corrected 2 of 181 clips that both models got wrong.
- Made mid-range led at 32.4%. All makes totaled 64.0%.

**英文講稿重點中文對照（對應英文口說）**
> Swin 選了中距離未進、CNN 選了三分進球，兩者機率平均後讓正確答案「中距離進球」升至第一；該次共同答錯的 181 支中僅 2 支以此方式救回。
> *(EN: Swin chose a missed mid-range shot. The CNN chose a made three. Their average put the correct label, a made mid-range shot, first. Only two shared errors in this run ended this way.)*

**中文答辯備忘**
- 以 s24 的 mp1_v165_004917 為例，Swin 首選中距離未進，CNN 首選三分進球。兩者給正確類別中距離進球的機率分別約 39.0% 和 25.7%。
- 兩個首選不同，平均後分別降到 25.9% 和 28.1%。中距離進球以 32.4% 成為最高類別。圖只列出八類中的三類，四個進球類別加總則是 64.0%。
- 這是事後挑出的少見案例。s24 兩個模型都錯的 181 支中，只救回 2 支。分數可以說明排序如何改變，無法推斷模型注視哪個區域。

---

## B4（第 29 頁）｜Swin 於不同輸入尺寸與標籤平滑下之表現（`s24`）
*章節：BACKUP B4｜Q&A 備用頁（按 `29` ＋ `Enter` 直達）*

**畫面重點（Slide Content）**
- Run s24 only. Each row uses the checkpoint with the lowest unsmoothed validation CE.
- Smoothing helped at 224 × 224 in s24. We did not run the native input without it.
- Final training used Adam at 0.0001, an effective batch of 16 and up to 30 epochs. We stopped after five epochs without a lower validation CE.

| Input (H × W) | Smoothing | CE ↓ | Accuracy | Macro-F1 | mp / 214 |
| --- | --- | --- | --- | --- | --- |
| 120 × 160 | Off | 0.8030 | 71.49% | 0.6064 | 48 |
| 120 × 160 | 0.05 | 0.8440 | 70.07% | 0.5930 | 46 |
| 224 × 224 | Off | 0.8133 | 71.17% | 0.5841 | 40 |
| 224 × 224 | 0.05 | 0.7512 | 76.92% | 0.7067 | 112 |
| 240 × 320 | 0.05 | 0.6917 | 79.31% | 0.7301 | 92 |


**英文講稿重點中文對照（對應英文口說）**
> 在第一次執行中，標籤平滑於方形尺寸有幫助、於最小尺寸略降；我們未在原生尺寸另外訓練關閉平滑的模型。
> *(EN: In the first run, smoothing helped at the square size and hurt at the smallest size. We did not train a native-size model without smoothing.)*

**中文答辯備忘**
- 這張只列 Swin s24，第 13 頁則是兩次平均。120×160 開啟 0.05 平滑後，準確率從 71.49% 降到 70.07%。224×224 則從 71.17% 提升到 76.92%。
- 同樣採用平滑時，原尺寸整體準確率升至 79.31%，但中距離類型判對數從 112 降至 92。沒有原尺寸關閉平滑的對照，無法單獨估計其效果。
- 最終使用 FP32 與 Adam，學習率 0.0001，無權重衰減或學習率排程。每次送入一支片，累積 16 支更新一次，最後一批 8 支，每輪共更新 450 次。驗證和選模都用未平滑 CE。

---

## B5（第 30 頁）｜訓練集人工盲評與偵測裁切稽核總覽
*章節：BACKUP B5｜Q&A 備用頁（按 `30` ＋ `Enter` 直達）*

**畫面重點（Slide Content）**
- We used these checks to decide what to keep in the frame. We changed no validation labels.

| Sample | Observation | Limit |
| --- | --- | --- |
| 24 clips, one reviewer | Labels matched on 17/24 clips at 224 × 224 and 19/24 at native size. | The reviewer saw 50 frames first, then all frames. |
| 32 clips, 4,909 frames | YOLOv8n [8] found a ball box in 61 frames (conf. ≥ 0.25). Our cut rule reset ByteTrack [9] 46 times. | Frame coverage cannot establish recall. |
| 64 frames, 16 clips | The detector matched none of the 32 labeled balls. | One detector on a small sample. |
| 25 shooter and rim pairs | A doubled crop lost the whole rim box in 23 of 25 frames. | All 25 lost over half the rim box area. |


**英文講稿重點中文對照（對應英文口說）**
> 單一判讀者首次每支看 50 幀、第二次看全部影格並多對 2 支，無法將畫面尺寸與熟悉度或額外幀數拆開；裁切稽核使用人工標註框。
> *(EN: One reviewer first saw fifty frames per clip, then all available frames. The second pass recovered two labels. We cannot separate picture size from familiarity or the extra frames. The crop audit used manually drawn boxes.)*

**中文答辯備忘**
- 同一位判讀者先看 24 支訓練片各抽 50 幀的 224×224 版本，再看原尺寸 240×320 的全部影格。含不確定在內，符合標籤由 17/24 增至 19/24。尺寸、幀數、觀看順序與熟悉度都可能影響判讀。
- 首次判讀時，腳位與場線都可見的 14 支 2p 或 mp 中，仍有 3 支互相混淆。沒有第二位獨立判讀者，無法估計跨人一致性或據此裁定錯標。
- 另取 32 支共 4,909 幀，信心至少 0.25 時有 61 幀出現球框，這是框出現率。切鏡規則重設 ByteTrack 共 46 次。只有另做人工標註的 64 幀可檢查球框是否配對成功，32 個人工球框皆未命中。
- 在 25 幀出手者與籃框同時可標註的畫面中，人工出手者框寬高各放大兩倍後，23 幀完全切掉籃框標註框，全部 25 幀都損失超過一半框面積。這只量到幾何覆蓋。

---

## B6（第 31 頁）｜四類未進球檢索表現與專題（一）三大貢獻
*章節：BACKUP B6｜Q&A 備用頁（按 `31` ＋ `Enter` 直達）*

**畫面重點（Slide Content）**
- After model selection, we searched 1,547 validation clips for 740 missed shots across four shot types.
- Capstone I contributions / 1  Evaluation by broadcast source / We grouped clips by source and checked for duplicates and label conflicts. / 2  System comparisons / We compared input sizes, training settings and model pairs. / 3  Error analysis / We traced mid-range errors to specific groups and measured rim loss in manual crops.
- Both pairs had the highest recall for missed threes and the lowest for missed mid-range shots.
- * Includes CNN s25 (see B2). Metrics use pre-cut validation clips and locked eight-class argmax predictions.

| Missed-shot query (true) | Mixed s24 Prec. / Rec. | Mixed s25* Prec. / Rec. |
| --- | --- | --- |
| 3p0  Missed three (356) | 88.4% / 96.3% | 87.1% / 91.0% |
| ft0   Missed free throw (90) | 96.2% / 84.4% | 87.5% / 70.0% |
| 2p0  Other missed two (171) | 68.6% / 75.4% | 67.2% / 69.6% |
| mp0  Missed mid-range (123) | 62.9% / 53.7% | 53.6% / 54.5% |


**英文講稿重點中文對照（對應英文口說）**
> 選模後以八類最高機率標籤檢索未進球：兩組配對皆找回逾九成三分未進，但中距離未進僅找回略高於五成，精確率與召回率並陳可看出教練實際會看到與漏掉的比例。
> *(EN: We used the winning eight-class label to retrieve clips after model selection. Both pairs recovered over ninety percent of missed threes, but just over half the missed mid-range shots. The precision and recall columns show what a coach would see and miss.)*

**中文答辯備忘**
- 搜尋範圍是全部 1,547 支預切驗證片，其中未進球共 740 支。固定八類預測後才分四類計算。精確率以回傳片數為分母，召回率以該類真實片數為分母。
- 三分未進召回率為 96.3% 和 91.0%。中距離未進共 123 支，兩組只找到 66 和 67 支，召回率為 53.7% 和 54.5%。第 18 頁的 214 支另包含中距離進球。
- 罰球未進共 90 支，兩組找到 76 和 63 支。其他兩分未進共 171 支，找到 129 和 119 支。不同類型的漏報程度差很多，不能用三分球代表全部回放。
- 研究貢獻包括來源分組與去重、在固定條件下比較完整系統，以及定位錯誤來源。具體例子有 v113 的中距離混淆、人工裁切遺失籃框與 Swin 縮小視窗索引修正。等權平均本身是既有方法。

---
