# Capstone Project (I) Oral Defense｜23-Slide Final Presentation & Speaker Script (Synced with `v3.9`)

- **Synced PPTX**: [`Capstone_I_Oral_Defense_23Slides_v3_9.pptx`](Capstone_I_Oral_Defense_23Slides_v3_9.pptx) (2026-12-15 Final)
- **Slide Scope**: **P1–P23** are the 23 main slides (English oral defense); **B1–B6** (Slides 24–29) are 6 hidden backup slides for Q&A (jump directly by typing slide number + `Enter`).
- **Spoken Length (P1–P23)**: **762 English words** / **516 seconds (8 min 36 sec)** estimated at ~89 wpm; with ~44 s page transitions, **9 min 12 sec** at 90 wpm (**9 min 42 sec** at 85 wpm) — safely under the 10-minute limit.
- **Evaluation Scope**: All main metrics come from the fixed 8-source-group validation split (`N = 1,547` clips, `test_run = false`). All image dimensions are **Height × Width** (`240 × 320` native).
- **Public Showcase Repository**: `https://github.com/tsai-y/basketball-shot-fusion-3d`

---

## P1｜Recognizing Shot Type and Outcome from Basketball Broadcasts

**Slide Content**
- CAPSTONE I     /     TAMKANG UNIVERSITY
- Instance Segmentation and Teaching-Oriented Adaptation for Vision-Language Reinforcement Learning Agents in Strategy Games
- Yun-Kai Tsai, Yen-Wei Hu, Wen-Chieh Hsieh and Chin-Yang Lo
- Advisor   Prof. Tzu-Chia Chen
- Basketball-51 [1]    /    Training frame
- Long-term project

**English talk track  /  22 seconds**
> Imagine a coach looking for missed three-pointers. Our long-term goal is to support basketball teaching. This semester, we tested whether we could classify short replays and preserve the visual cues a coach needs.

**中文答辯備忘**
- 跨學期總題目保留在登記資料中。專題一驗證已剪輯回放的投籃辨識，並檢查定位裁切能保留哪些線索。實例分割、視覺語言模型、強化學習及教學成效都還沒有完成驗證。
- 本組的貢獻在於按轉播來源分組評估、控制系統比較條件，以及從逐片錯誤和人工框檢查找出限制。等權平均是既有方法。
- 開場的教練情境會在第 21 頁回答。現階段沒有自動切出整場賽事的出手事件，也沒有量測教練省下的時間。
- 若委員詢問為何總題目含 Strategy Games，說明此為立項登記的跨學期框架；本學期先於籃球回放驗證教學導向視覺辨識與關鍵區域資訊保留，專題二是否依規定調整登記名稱將與指導教授確認。

**Sources**
- Basketball-51 [1], training clip04_f065. Department of Artificial Intelligence, Tamkang University.
- Registered project title from the supplied Capstone I cover. This semester covers replay classification and a crop audit.

---

## P2｜Can we recognize shot type and outcome together?
*Section: RESEARCH QUESTION*

**Slide Content**
- **8-Class Matrix**: `Miss` (`2p0`, `mp0`, `3p0`, `ft0`) × `Make` (`2p1`, `mp1`, `3p1`, `ft1`)
- Finding missed threes
- A coach wants to find missed threes (3p0). The clips last about six seconds and can show what happens after the shot.
- Four types × two outcomes
- Basketball-51 separates mid-range shots (mp) from other two-pointers (2p). The other types are threes (3p) and free throws (ft).
- Training examples from Basketball-51 [1]

**English talk track  /  31 seconds**
> The clips last about six seconds and often include what happens after the shot. The model can see the scoreboard and camera movement. We predict one of eight labels. We label a missed three as three P zero. The dataset separates mid-range shots from other two-pointers.

**中文答辯備忘**
- 每支約六秒，含出手後畫面。3p0 代表三分未進。mp 和 2p 都值兩分，這裡沿用 Basketball-51 的中距離與其他兩分球標籤。沒有自行用公尺設定新的分界。
- 離線辨識可能利用記分板、球員反應和鏡頭移動。若問模型是否只看記分板，目前無法排除。後續可在固定條件下遮蔽記分板或限制時間範圍，再比較影響。

**Sources**
- Basketball-51 [1], training examples clip04_f065 and clip29_f065.
- Basketball-51 [1], https://aircconline.com/csit/papers/vol11/csit110712.pdf

---

## P3｜Training and validation use separate source groups
*Section: EVALUATION*

**Slide Content**
- Each dot represents one source group
- 35 training groups
- 7,192 clips
- 8 validation groups
- 1,547 clips
- We removed 24 duplicate copies and excluded 10 clips with conflicting labels.
- Why group clips?
- Clips from one broadcast share court markings, uniforms and camera angles.
- What the scores mean
- We reused validation clips to select models. Earlier work used the test set. Independent evaluation needs new games.

**English talk track  /  23 seconds**
> Clips from the same broadcast share visual cues. We kept them together. We repeatedly used eight groups for validation, and earlier work accessed the test set. We need new games for an independent evaluation.

**中文答辯備忘**
- 從 10,311 支影片移除 24 份同標籤重複副本，另排除 5 對標籤衝突影片，共 34 支。兩個來源代碼 v160 和 v166 有相同檔案，因此把 51 個代碼合併為 50 組。未逐場比對正式賽程。
- 訓練 35 組 7,192 支，驗證 8 組 1,547 支，既有測試 7 組 1,538 支。labelrev1 修正一支訓練片的類型。此階段完全使用驗證集報分，專案早期曾接觸既有測試集。
- 分組降低同一來源出現在訓練和驗證的風險。但反覆用驗證資料選模型和決定研究方向，仍可能高估泛化能力。早停無法消除這種偏差。

**Sources**
- Project methods and pipeline, sections 1–4. Basketball-51 [1].
- Project duplicate audit and labelrev1 group split. See the project history for prior test access.

---

## P4｜How we chose a candidate system
*Section: RESEARCH DESIGN*

**Slide Content**
- Compare raw and filtered frames
- Swin3D-T +2.65 pp Keep filtering
- ACA-Net −1.16 pp Keep raw frames
- Shot-type errors Test larger frames
- Extra attention Shot-type loss rose
- Full frame 240 × 320
- Tight crops Often cut out the rim
- Swin + CNN Equal weights
- Compare with two Swin models
- Accuracy
- The changes above are percentage points (pp) at 120 × 160 pixels.
- Our check
- Could a CNN correct Swin’s errors across all eight groups?

**English talk track  /  32 seconds**
> We started with image quality. Shot-type errors led us to try larger frames. Then we asked whether a CNN could correct some of Swin’s mistakes, and whether that benefit held across broadcasts. Our contribution is the comparison across sources and the analysis of where these systems fail.

**中文答辯備忘**
- 先比較前處理，再追查類型錯誤與裁切風險。圖中的實線是採用路徑，虛線是協助判斷的檢查。pp 表示百分點。
- 我們想知道局部時空卷積是否會和視窗注意力犯不同的錯。主要對照是雙 Swin，事後另補雙 CNN。兩個同架構成員也可能互補。
- 若委員問研究創新，重點在固定分組、同一批影片逐一配對，以及把整體差值追到特定來源和投籃類型。沒有主張提出新融合演算法。

**Sources**
- Slides 10–16 and 18. ACA and Swin preprocessing, input comparisons, Pilot-64 and the Exp 7A paired validation report.

---

## P5｜How we combine two predictions for one clip
*Section: METHOD*

**Slide Content**
- Training
- Sample across the clip. Apply the same flip and color changes to every frame.
- Validation
- Use the same 50 evenly spaced frames for both models. Each model applies its own normalization.
- 50 frames 240 × 320 pixels
- Full frame Median filter and CLAHE
- Swin3D-T 8 probabilities
- R(2+1)D-18 8 probabilities
- 50:50 average Pick the class with the highest probability
- Class probability = 0.5 × Swin probability + 0.5 × CNN probability

**English talk track  /  27 seconds**
> During training we vary the frame samples. At validation both models see the same fifty frames. Each uses its own normalization. We average their probabilities for each class and pick the highest average. We fixed the weights before comparing results.

**中文答辯備忘**
- 訓練保留片段首尾，中間分成 48 區各取一幀。先在 240×320 原尺寸做中位數濾波和亮度對比增強，再對同片套用相同的翻轉與色彩參數。驗證固定均勻 50 幀，不做隨機增強。
- 兩個分支採各自 Kinetics-400 正規化。各自先做 softmax，再逐類相加除以二，取最高的一類。模型數相同不表示推論成本相同。
- 為何各占一半？事前固定配重，避免在同一驗證集反覆尋找最有利權重。未來若學習配重，需要另設校準資料。

**Sources**
- Project methods and pipeline, sections 1–4. Basketball-51 [1].
- Original project pipeline diagram, Video Swin Transformer [3] and R(2+1)D [4].

---

## P6｜Filtering changes contrast and softens fine detail
*Section: METHOD*

**Slide Content**
- 1   Median filter
- A 3 × 3 filter reduces isolated noise. It can also blur net strands and small digits.
- 2   Local contrast
- We apply CLAHE [7] to LAB lightness with a 3 × 3 grid and a clip limit of 0.8 before any resizing.
- Matched close-ups show the trade-off. We check its effect on validation performance.
- Original
- Median filter and CLAHE

**English talk track  /  19 seconds**
> Look at the enlarged net and scoreboard. Median filtering softens fine lines. The contrast adjustment makes dark areas easier to see. We measured the trade-off on validation clips.

**中文答辯備忘**
- 左、右是同一張訓練影格。下排依序放大籃網及記分板，兩側裁切範圍與倍率相同。局部放大只供觀察，模型仍讀取整幀。
- 中位數濾波會抑制孤立雜訊，也可能把細於鄰域的網線與文字抹平。LAB 的 L 通道做 CLAHE 可改變局部明暗，無法還原被濾除的細節。兩種操作均先於縮放，訓練和驗證都套用。
- 這組畫面無法證明去噪品質或預測提升。第 10 頁才是 120×160 設定下的對照結果。

**Sources**
- Basketball-51 [1], training frame clip22_f152. CLAHE [7].
- Native-resolution CPU audit, Section 2, 32 training clips. Slide 10, ACA and paired Swin validation comparisons at 120 × 160.

---

## P7｜Why we compared these three models
*Section: MODELS*

**Slide Content**
- ACA-Net [2]
- Paper-based baseline
- We rebuilt ACA-Net from the paper and documented our assumptions about its attention modules.
- Swin3D-T [3]
- Video transformer
- Swin uses attention within video windows. We corrected position indexing for small windows.
- R(2+1)D-18 [4]
- Convolutional model
- This CNN separates spatial and temporal filters. We checked where its predictions differed from Swin’s.
- Swin and the CNN use different Kinetics-400 weights [5] and normalization. We compare the complete systems.

**English talk track  /  20 seconds**
> We rebuilt ACA from its paper. Swin uses attention within video windows. Our CNN separates spatial and temporal convolutions. Their pretrained weights also differ, so we compare complete systems.

**中文答辯備忘**
- ACA 按公開論文重建，保留假設，不能稱精確複製。骨幹採 ResNet50，搭配 LSTA 和 TSCI。
- Swin 與 CNN 使用不同預訓練權重、正規化及批次統計策略。CNN 凍結 37 層 BN 的統計量，仿射參數仍更新。架構以外的差異也可能影響成績。
- Swin 縮小視窗的位置索引修正屬工程修正，完整視窗的行為維持一致。沒有把原尺寸模型的成績改善歸因於這項修正。
- 若問為何 ACA 無法重現文獻數字，原論文與本實驗的切分及實作條件未完全對齊，不據此推論作者有資料洩漏。
- 另以不接觸 test 的片段隨機切分（Option 1）重測 ACA，八類準確率由 61.99% 升至 65.03%，顯示切分方式會影響成績，但仍不足以單獨解釋與原論文的全部落差。

**Sources**
- ACA-Net [2], Video Swin Transformer [3], R(2+1)D [4] and Kinetics [5].

---

## P8｜How we selected and compared models
*Section: EVALUATION*

**Slide Content**

| Metric | What it tells us |
| --- | --- |
| Cross-entropy (CE) | Confident errors cost more. We select the epoch with the lowest validation CE. |
| Eight-class accuracy | A prediction counts only when both shot type and outcome match. |
| Macro-F1 | Each of the eight classes contributes equally. |

- A mixed pair had to lower CE without lowering Macro-F1 relative to Dual-Swin.
- Dual-Swin averages runs s24 and s25. We use unsmoothed labels for validation.

**English talk track  /  28 seconds**
> We chose the epoch with the lowest validation cross-entropy. We call the two runs s24 and s25. To qualify, a mixed pair had to lower that loss against two Swin models without reducing macro F1, which gives each class equal weight.

**中文答辯備忘**
- 選模只看完整驗證集未平滑八類 CE，同分保留較早輪。最多 30 輪，連續 5 輪未改善早停。平滑只進入訓練反向傳播。
- 融合對照為固定 Dual-Swin。預設門檻是八類 CE 下降、Macro-F1 不下降。單模 CNN 對 Swin 的規則在 s24 是回溯套用，s25 才事先登錄。
- 每片八類 CE 為真實類別機率取負自然對數，再對 1,547 支平均。四類 CE 先把同一類型的命中與未中機率相加。八類 CE 減四類 CE 得到給定真實類型的條件結果 CE，這項分解只用於診斷。
- Macro-F1 把八個類別各自的 F1 等權平均。中距離判對數從八類機率最高的標籤讀取類型，只要真實與預測同為 mp 就計入，分母為 214。推論不輸入真實標籤。
- 要區分單次訓練的選模與跨系統的採用門檻。每次訓練以未平滑 CE 選輪次。混合組對雙 Swin 才要求 CE 較低且 Macro-F1 不下降。
- 若問為何不拆成類型與命中雙分類頭：曾在 120×160 測試條件雙頭分解（Exp 9），驗證 CE 為 0.8796、準確率 68.97%，劣於單頭八類（0.8030、71.49%），故維持八類單頭。

**Sources**
- Exp 7A paired validation report, Dec. 10, 2026, sections 1–4. The s24 report is dated Dec. 9.
- Training and checkpoint selection plans. Label smoothing [6].

---

## P9｜How we evaluated makes and misses
*Section: EVALUATION*

**Slide Content**

| Metric | What it tells us |
| --- | --- |
| Make/miss accuracy ↑ | How often the top class gives the correct outcome. |
| ROC-AUC ↑ | How well the model ranks made shots above misses. |
| Brier score ↓ | The average squared error between the predicted probability and the actual outcome (0 or 1). |
| Expected calibration error (ECE) ↓ | How closely predicted probabilities match observed make rates across ten bins. |

- We add the four made-shot probabilities to calculate ROC-AUC, Brier score and ECE.
- All four metrics come from the eight-class model. We trained no separate binary model for this comparison.

**English talk track  /  20 seconds**
> For accuracy, we read the outcome of the winning class. For probability scores, we add all four make probabilities. This lets us check ranking, probability error and calibration separately.

**中文答辯備忘**
- 硬分類直接讀八類最大值的尾碼。四個進球類別的加總機率只用於機率指標，沒有用 0.5 閾值改算準確率，也沒有另外訓練二分類器。
- ECE 將機率分成十個等寬區間，再依片數加權每區預測與實際進球率的絕對差。Brier 是逐片機率和 0 或 1 的均方差，兩者方向可以不同。
- ROC-AUC 反映隨機抽出一支進球與一支未進時，前者機率較高的比例，同分計一半。Brier 越低越好。ECE 受分箱方式影響。B3 可用來說明中距離進球單一類別為 32.4%，所有進球類別機率加總為 64.0%。
- 若改用合計進球機率達 0.5 的判斷方式，兩組分別會有 3 支、11 支與原硬分類不同。這只是事後核對，沒有依結果改決策規則。

**Sources**
- Exp 7A paired validation report, Dec. 10, 2026, section 3. Metric definitions in Project Methods and Pipeline, section 4. See B3 for a worked example.
- Decision check using the archived eight-class predictions from Exp 5C and Exp 7A, 1,547 validation clips.

---

## P10｜Accuracy rose for Swin and fell for ACA
*Section: PREPROCESSING*

**Slide Content**
- Eight-class validation at 120 × 160 pixels. Compare raw and filtered inputs within each model.
- After filtering, Swin gained 2.65 percentage points and ACA lost 1.16 points.
- We kept raw frames for ACA and filtering for Swin. This comparison covers the smaller input size only.

| Model | Input | CE ↓ | Accuracy ↑ | Macro-F1 ↑ |
| --- | --- | --- | --- | --- |
| ACA, one run | Raw | 1.0621 | 61.99% | 0.4870 |
| ACA, one run | Filtered | 1.0548 | 60.83% | 0.4528 |
| Swin, two-run mean | Raw | 0.8646 | 68.42% | 0.5433 |
| Swin, two-run mean | Filtered | 0.8064 | 71.07% | 0.5932 |


**English talk track  /  19 seconds**
> Filtering lowered loss slightly for ACA, but both accuracy and macro F1 fell. Swin improved on all three measures at this size. We kept the filter for Swin.

**中文答辯備忘**
- 表中的 ACA 是單次結果，Swin 是兩次結果的描述平均。應在同模型內比較，不能跨列推論架構的因果效果。
- ACA 濾波後 CE 微降，但準確率少 1.16 個百分點，Macro-F1 也降了 0.0342，所以 ACA 保留原片。Swin 兩次準確率都升高，平均增加 2.65 個百分點。
- 此處只比較 120×160。原尺寸模型與 CNN 沿用前處理設定，尚未證明各自在原尺寸也能從濾波獲益。

**Sources**
- ACA preprocessing audit and paired Swin eight-class preprocessing report.

---

## P11｜Why did extra attention raise validation loss?
*Section: ERROR ANALYSIS*

**Slide Content**
- We added two attention modules from ACA-Net [2] to Swin at 120 × 160 pixels in run s24.
- The increase in shot-type loss outweighed the improvement in outcome loss.
- We used the true type only to analyze errors after prediction.
- Could larger frames preserve foot positions and court lines?

| Validation loss | Swin | With LSTA + TSCI | Change |
| --- | --- | --- | --- |
| Shot type | 0.4863 | 0.5688 | +0.0825 |
| Outcome given the true type | 0.3167 | 0.2884 | −0.0283 |
| Total eight-class CE | 0.8030 | 0.8572 | +0.0542 |


**English talk track  /  25 seconds**
> We added two ACA modules to Swin. One compares moments over time. The other relates image regions to feature channels. Outcome loss fell, but type loss rose more. Could larger frames preserve court lines and foot positions?

**中文答辯備忘**
- 在 120×160 的 Swin s24 加入兩個模組。LSTA 自適應地結合長短期時間資訊，TSCI 學習空間維度與特徵通道之間的關係。八類總 CE 可以拆成投籃類型 CE，加上已知正確類型時的條件結果 CE。後者下降 0.0283，但前者上升 0.0825。
- 計算時先把同類型的命中與未進機率相加，再以真實聯合類別機率除以該類型機率，取得條件機率。真實標籤只參與事後分析。
- 這次觀察促使我們檢查輸入尺寸，尚未證明模型忽略腳位或場線。

**Sources**
- Residual LSTA and TSCI experiment, 120 by 160 Swin, run s24.
- Adapted modules from Zhang et al. [2], sections 2.2 and 2.3. https://doi.org/10.3389/fnbot.2024.1471327

---

## P12｜Swin reached its highest accuracy at native size
*Section: INPUT SIZE*

**Slide Content**
- 120 × 160
- 224 × 224
- 240 × 320
- Same frame at each input shape (H × W)
- Mean accuracy across two runs
- At 0.05 label smoothing [6], the native frame gained 3.07 points over the square input.
- Pixel count, aspect ratio and feature grid all changed. B4 shows the s24 comparisons.

| Input | Smoothing | Accuracy |
| --- | --- | --- |
| 120 × 160 | Off | 71.07% |
| 224 × 224 | 0.05 | 74.56% |
| 240 × 320 | 0.05 | 77.63% |


**English talk track  /  22 seconds**
> With the same label smoothing, accuracy rose from about seventy-five percent on square frames to nearly seventy-eight at native size. Both shape and pixel count changed, so we kept the native frame.

**中文答辯備忘**
- 平均 CE 依序為 0.8064、0.7804、0.7124。120×160 未用標籤平滑，後兩組為 0.05。切換到原尺寸也改變了像素數、比例與特徵圖網格。
- 224×224 改用原尺寸時，中距離類型判對數在 s24 從 112 降至 92，在 s25 從 72 升至 116。兩次方向不同。B4 只列 s24 的對照。
- 沒有原尺寸不平滑組，無法單獨估計原尺寸下的平滑效果。

**Sources**
- Swin input comparisons, Exp 5A-2A and Exp 5C. See B4 for loss, Macro-F1 and mid-range hits.
- Basketball-51 [1], filtered training frame clip22_f152. The three views illustrate input shapes. The centered square view intentionally shows the full frame at a 1:1 aspect ratio.

---

## P13｜Do different models correct each other’s errors?
*Section: MODEL COMPARISON*

**Slide Content**
- Each cell shows how many clips the pair classified correctly out of all clips in that category.
- When only one model was right, the s24 mixed pair kept 169 correct predictions. Dual-CNN kept 167 on a different set of 232 clips.
- The mixed pairs gained 32 and 29 correct answers over their respective CNNs. * Includes CNN s25 (see slide 14 and B2).

| Model pair | Both right | Exactly one right | Both wrong |
| --- | --- | --- | --- |
| Dual-Swin | 1,094 / 1,094 | 133 / 214 | 1 / 239 |
| Swin + CNN s24 | 1,134 / 1,134 | 169 / 232 | 2 / 181 |
| Swin + CNN s25* | 1,033 / 1,033 | 194 / 308 | 1 / 206 |
| Dual-CNN* (post hoc) | 1,120 / 1,120 | 167 / 232 | 1 / 195 |


**English talk track  /  20 seconds**
> When exactly one model was right, the first mixed pair kept 169 correct answers. Two CNNs kept 167. Both combinations show complementary errors. We cannot isolate the effect of architecture.

**中文答辯備忘**
- 每列將 1,547 支分成兩個模型都對、恰一個對、兩個都錯。分子是平均機率後答對的支數，分母為該組狀態的片數。恰一個對和兩者答案不一致的定義不同。
- s24 僅 CNN 正確時保留 94/139，僅 Swin 正確時保留 75/93。s25 依序為 81/166 和 113/142。相對各自 CNN 單模，融合淨增 32 支及 29 支。
- s24 混合與雙 CNN 總答對數相差 17 支。其中 14 支的數量差來自原本都答對，另 2 支來自恰一個答對、1 支來自都錯。兩組的影片集合未必相同，這是事後分解，無法證明架構差異是改善主因。

**Sources**
- Exp 7A paired validation report, Dec. 10, 2026, sections 1–4. The s24 report is dated Dec. 9.
- Post hoc calculation on 1,547 matched validation clips from Exp 5C and Exp 7A, runs s24 and s25. Each pair averages per-class softmax probabilities.
- Post hoc breakdown by individual correctness, including the two same-architecture pairs. Each model contributes half the weight.

---

## P14｜Both mixed pairs met the Dual-Swin criteria
*Section: EIGHT-CLASS RESULTS*

**Slide Content**
- Eight-class validation on 1,547 clips. Dual-Swin was the planned comparison.
- Only s24 beat Dual-CNN on all three metrics. The s25 pair corrected 61 Dual-Swin errors and added 61, tying on accuracy.

| Model pair | CE ↓ | Accuracy ↑ | Macro-F1 ↑ |
| --- | --- | --- | --- |
| Dual-Swin | 0.6340 | 79.38% | 0.7390 |
| Swin + CNN s24 | 0.5452 | 84.36% | 0.7954 |
| Swin + CNN s25* | 0.6152 | 79.38% | 0.7403 |
| Dual-CNN* (post hoc) | 0.5862 | 83.26% | 0.7827 |

- * CNN s25 used the planned head and data seeds, but its global random seeds differed from the plan. The effect is unknown. See B2.

**English talk track  /  30 seconds**
> Both mixed pairs passed our rule. Only the first beat two CNNs. The second corrected 61 errors but introduced 61 others, tying two Swin models on accuracy. Its CNN used the planned data and head seeds, but its global seeds differed from the plan.

**中文答辯備忘**
- 事前對照是 Dual-Swin。s24 混合救回 103 支、新錯 26 支，淨增加 77 支。s25 混合相對雙 Swin 救回 61 支、新錯 61 支，兩者共同答對 1,167 支，各自總答對數皆為 1,228 支，Macro-F1 只增加 0.00134。
- 事後加入的雙 CNN 介於兩組混合之間。相對雙 CNN，s24 多答對 17 支，s25 少答對 60 支。兩次都使用同一驗證集，不足以推論統計顯著。
- CNN s25 的資料和分類頭種子符合計畫，但全域亂數設定有偏差。受影響者包含 CNN s25 單模、s25 混合及雙 CNN。影響未知，請見 B2。B1 保留全部單模與配對。

**Sources**
- Exp 7A paired validation report, Dec. 10, 2026, sections 1–4. The s24 report is dated Dec. 9.
- Post hoc calculation on 1,547 matched validation clips from Exp 5C and Exp 7A, runs s24 and s25. Each pair averages per-class softmax probabilities.

---

## P15｜Both mixed pairs improved AUC and Brier score
*Section: MAKE/MISS RESULTS*

**Slide Content**
- Make or miss from eight-class predictions. Both pairs had higher 10-bin ECE than Dual-Swin.
- CNN s24 alone led all eight systems on make/miss accuracy (94.89%). Dual-Swin had the lowest ECE (0.0188).

| Model pair | Accuracy ↑ | ROC-AUC ↑ | Brier ↓ | ECE ↓ |
| --- | --- | --- | --- | --- |
| Dual-Swin | 92.05% | 0.9712 | 0.0611 | 0.0188 |
| Swin + CNN s24 | 94.57% | 0.9822 | 0.0442 | 0.0247 |
| Swin + CNN s25* | 91.98% | 0.9753 | 0.0582 | 0.0343 |
| Dual-CNN* (post hoc) | 94.83% | 0.9814 | 0.0466 | 0.0522 |

- * These pairs include CNN s25, whose global seeds differed from the plan. B1 lists all eight systems.

**English talk track  /  22 seconds**
> Compared with two Swin models, both mixed pairs ranked makes better and lowered average squared error. Yet their calibration error rose. For make or miss alone, the first CNN had the highest accuracy.

**中文答辯備忘**
- 進球硬分類看八類最高機率標籤的結果。CNN s24 的 94.89% 是衍生二元準確率，該模型八類為 82.29%。若應用只需要命中辨識，可另比較單模所需的運算資源。
- 以雙 Swin 為對照，兩組混合的 AUC 均升高，Brier 均下降，十等寬區間的 ECE 則升高。分箱結果不表示每一段信心都變差。
- 沒有使用驗證資料重調機率。s25 混合與雙 CNN 都包含有全域亂數偏差的第二個 CNN。所有單模詳見 B1。

**Sources**
- Exp 7A paired validation report, Dec. 10, 2026, sections 1–4. The s24 report is dated Dec. 9.
- Post hoc calculation on 1,547 matched validation clips from Exp 5C and Exp 7A, runs s24 and s25. Each pair averages per-class softmax probabilities.

---

## P16｜The s25 loss advantage depended on group v113
*Section: ROBUSTNESS*

**Slide Content**
- CE difference by group (Swin + CNN minus Dual-Swin)
- Groups with lower CE
- s24    7 of 8
- s25    4 of 8
- Without v113, s25 had higher CE than Dual-Swin (0.5201 vs. 0.5084).
- Below zero favors the mixed pair. We kept all eight groups in the main results.
- *Chart (`Swin + CNN minus Dual-Swin` CE by group)*: `s24` = v113 `-0.1702`, v123 `-0.0911`, v149 `-0.1173`, v152 `-0.0954`, v153 `+0.0414`, v154 `-0.0747`, v165 `-0.1087`, v168 `-0.1221`; `s25` = v113 `-0.2116`, v123 `+0.0195`, v149 `-0.0029`, v152 `-0.0472`, v153 `+0.0345`, v154 `+0.0244`, v165 `-0.0281`, v168 `+0.0672`.

**English talk track  /  20 seconds**
> The first pair lowered loss in seven groups. The second did so in four. Without group v113, the second pair fell behind. We kept every group in our main results.

**中文答辯備忘**
- 圖中每根柱是同一來源組內混合八類 CE 減雙 Swin CE。v113 占 211/1,547 支，s25 在這組的差為 −0.2116。其餘 1,336 支合併的 CE 差約 +0.0117。
- 這是固定預測下的事後敏感度分析，沒有重訓、重選輪次或更動資料。所有來源仍列入主結果，整體 CE 按片數加權。
- 下一頁會看到同一來源也集中了中距離錯誤。這兩個現象的比較對象不同，不能認定兩者有因果關係。
- 若追問為何 v113 在本頁 CE 降幅最大、下頁卻錯最慘：因 v113 對所有模型皆最難，Dual-Swin 絕對 CE 高達 1.4293（其餘七組僅 0.43–0.61）；混合模型降至 1.2591 與 1.2177 後仍為他組兩倍以上，且中距離召回僅從 9/55 變為 8/55 與 12/55。

**Sources**
- Exp 7A paired validation report, Dec. 10, 2026, sections 1–4. The s24 report is dated Dec. 9.
- Paired report, section 4. All 1,547 clips remain in the primary comparison.

---

## P17｜Over 60% of mp-to-2p errors came from v113
*Section: ERROR ANALYSIS*

**Slide Content**
- Mid-range shots (mp) versus other two-pointers (2p). We score shot type regardless of outcome.
- Group v113 contained 55 of 214 mid-range shots (25.7%). The s24 pair identified 8 of those 55 correctly and the s25 pair identified 12.
- Camera angles and labeling criteria need review. We kept all validation labels unchanged.

| Mid-range measure | Swin + CNN s24 | Swin + CNN s25 |
| --- | --- | --- |
| Recall across 214 true mp clips | 109 / 214  (50.9%) | 115 / 214  (53.7%) |
| Precision among predicted mp clips | 109 / 157  (69.4%) | 115 / 198  (58.1%) |
| Mid-range shots mistaken for 2p | 72 | 69 |
| Share of those errors from v113 | 46 / 72  (63.9%) | 42 / 69  (60.9%) |


**English talk track  /  29 seconds**
> Both pairs recognized about half of the mid-range shots. Group v113 contained a quarter of all mid-range shots. In both runs, it accounted for over sixty percent of mid-range shots mistaken for other two-pointers. We need to check camera angles and labeling criteria.

**中文答辯備忘**
- 從八類最高機率的標籤讀取投籃類型，不要求命中與否也正確。若兩者都要答對，中距離分別為 105、107 支。預測為中距離的總數是 157、198 支，所以 s25 召回上升而精確率下降。
- 分母要一致。v113 占全部中距離樣本的 25.7%（55/214），卻占中距離誤判成其他兩分球的 63.9%（s24，46/72）與 60.9%（s25，42/69）。這兩個百分比分別來自兩次實驗，呈現的是錯誤集中程度。
- 若問 v113 場內的辨識能力，兩組中距離召回分別為 8/55 與 12/55，其餘七組為 101/159 和 103/159。可能的原因包括鏡頭視角、出手分布與標註界線，現有資料不足以判定錯標。
- 其他兩分球誤判成中距離為 37、51 支。中距離誤判為三分球為 33、29 支。只錯類型但結果正確的有 158/242、195/319。原始資料論文也討論距離分界與中距離混淆。

**Sources**
- Post hoc calculation on 1,547 matched validation clips from Exp 5C and Exp 7A, runs s24 and s25. Each pair averages per-class softmax probabilities.
- Top-class predictions grouped by true shot type. Type recall ignores make/miss. The error partition uses both labels.
- Post hoc counts from Exp 5C and Exp 7A per-clip validation logits, grouped by source and top class. Shakya et al. [1], pp. 149–151.

---

## P18｜Shooter crops often removed the rim
*Section: LOCALIZATION*

**Slide Content**
- 0 of 32
- labeled balls matched by YOLOv8n [8] at confidence ≥ 0.10 and IoU ≥ 0.50
- 25 of 25
- crops lost more than half the rim
- 23 of 25
- crops lost the entire rim
- We checked 64 frames from 16 training clips. In 25 frames, we could mark both the shooter and the rim.
- We doubled the width and height of each hand-drawn shooter box. Even then, most crops missed the rim entirely.
- We kept the full frame. We have yet to measure how cropping affects classification.
- Basketball-51 [1]  /  Manual training-frame boxes

**English talk track  /  22 seconds**
> Could a closer view help? First we checked what a crop would lose. Even with a doubled shooter box, twenty-three of twenty-five crops lost the entire rim. We kept the full frame.

**中文答辯備忘**
- 從 16 支訓練片各取 4 幀。人工同時標出出手者與籃框的 25 幀中，將球員框的寬高各放大兩倍，仍有 23 幀完全看不到籃框。這是幾何保留分析，沒有比較裁切後的分類準確率。
- 球框中位尺寸約高 11、寬 10 像素。以信心至少 0.10、IoU 至少 0.50 進行配對，YOLOv8n 沒有命中 32 顆人工標註球。僅限本次小樣本。
- 本次使用 2D 矩形框。後續可在整幀之外加入籃框區域，另測定位品質。光聖參訪的討論讓我們先確定哪些資訊必須保留。

**Sources**
- Pilot-64 manual box audit, 16 training clips. Basketball-51 [1], training frame clip25_f065. YOLOv8n [8].

---

## P19｜Our visit to EZconn Corporation
*Section: INDUSTRY VISIT*

**Slide Content**
- November 20, 2026
- AI at work
- We learned how EZconn uses AI in its offices and factories.
- Our question
- If reviewers disagree about a blurry frame, should AI decide?
- The speakers’ advice
- People should agree on the criteria before asking AI to apply them.
- Team photo  /  EZconn Corporation Q&A session

**English talk track  /  19 seconds**
> At EZconn, we asked who should decide when people disagree about a blurry frame. The speakers suggested that reviewers agree on criteria before asking AI to apply them.

**中文答辯備忘**
- 2026 年 11 月 20 日參訪光紅建聖（光聖）。沈毓翔工程師介紹辦公室與工廠的 AI 應用，Fiona 分享製造業職場思維。左圖是團隊當日的參訪照片。
- 現場提問源自組員對模糊影格的判斷不一致。業界建議先由人訂定可判與不可判的標準，再讓 AI 協助執行。畫面與英文口說均為意譯，不當作逐字引言。
- 若被問及與專題的關係，我們把這個建議用在資料一致性、人工盲評與裁切試點。實驗結論來自團隊的量測。

**Sources**
- Team photograph and visit notes, EZconn Corporation, Nov. 20, 2026. Presentations by Shawn Shen and Fiona. The question and response paraphrase the on-site discussion.

---

## P20｜How we applied the advice from EZconn
*Section: INDUSTRY VISIT*

**Slide Content**
- The same reviewer saw the clips twice. Familiarity may explain part of the change.

| Lesson from the visit | What we did in our project |
| --- | --- |
| Keep data consistent | We fixed the source groups and checked file hashes before comparing models. |
| Allow uncertainty | One reviewer marked 3 of 24 clips unclear at 224 × 224 and 1 of 24 at native size. |
| Run a small pilot | The crop study showed how often the rim disappeared. We kept the full frame. |


**English talk track  /  20 seconds**
> We let one reviewer mark unclear clips. Three were unclear at the square size and one at native size. The reviewer saw them twice, so familiarity could have helped.

**中文答辯備忘**
- 同一人依序盲看 24 支訓練片。可判從 21 支增加到 23 支，符合標籤從 17 支增加到 19 支。兩次不確定的片數從 3 支降到 1 支。
- 第二次能看到原尺寸，也可能受記憶及觀看順序影響。這是單人探索性診斷，沒有跨判讀者一致性的證據。
- 固定資料版本與來源群組提升可追溯性。人工框試點則決定要保留球員以外的影像線索，沒有據此宣稱提升準確率。

**Sources**
- Team visit notes, EZconn Corporation, Nov. 20, 2026. Project split manifest and file hash checks.
- Exp 5B single-reviewer report, Dec. 7, 2026. Pilot-64 manual bounding-box audit. See slide 18 and B5.
- Single-reviewer report, Dec. 7, 2026. The same reviewer saw 24 training clips twice in a fixed order.

---

## P21｜How many missed threes could a coach find?
*Section: CONCLUSION*

**Slide Content**
- Missed threes
- Of 356 missed threes, s24 found 343 and s25 found 324.
- Recall 91–96% Precision 87–88%
- Eight-class results
- Both pairs met our criteria. Only s24 beat the two-CNN pair.
- Accuracy s24   84.36% s25   79.38%
- Next steps
- Fix CNN s25’s global seeds and evaluate on new games. Test whether shooter position and court lines help identify mid-range shots.
- Fusion remains a candidate.
- This follow-up used pre-cut validation clips. We have yet to locate shots in full games.

**English talk track  /  38 seconds**
> For our coach, the two runs found ninety-one to ninety-six percent of missed threes in pre-cut clips. Precision ranged from eighty-seven to eighty-eight percent. Our contribution is a controlled comparison across broadcast sources that shows which shot types still cause errors. Before recommending fusion, we need to correct the CNN seed settings and evaluate on new games.

**中文答辯備忘**
- 回應開場教練問題。以八類最高機率等於 3p0 篩選，356 支真正三分未進中，s24 找對 343 支，誤報 45、漏掉 13。s25 找對 324 支，誤報 48、漏掉 32。
- 精確率分母是回傳的片數，召回率分母是所有真正符合的片數。雙 CNN 事後對照的精確率為 86.25%、召回率為 96.91%。這項應用是既有驗證結果的事後診斷，沒有用於選模。
- 主動點出研究貢獻。我們按轉播來源分組，用相同驗證片段比較各系統，逐片分析融合救回哪些錯誤，以及哪些投籃類型仍難辨識。兩組混合都通過雙 Swin 門檻，只有 s24 勝過事後加入的雙 CNN。尚未驗證整場自動搜尋或教練能省多少時間。
- 先校正 CNN s25 的全域亂數設定，鎖定規格再以未參與開發的新比賽評估。接著檢驗出手時的腳位與場線資訊能否改善中距離辨識。P18 只量到裁切會丟失籃框，沒有驗證籃框定位能提升分類表現。
- 若委員反問改找中距離未進（mp0，共 123 支）：s24 找對 66/105（精確率 62.9%、召回率 53.7%），s25 找對 67/125（精確率 53.6%、召回率 54.5%）。四類未進球檢索對照與研究貢獻摘要詳見 B6。

**Sources**
- Exp 7A paired validation report, Dec. 10, 2026, sections 1–4. The s24 report is dated Dec. 9.
- Post hoc calculation on 1,547 matched validation clips from Exp 5C and Exp 7A, runs s24 and s25. Each pair averages per-class softmax probabilities.
- Source-group sensitivity and error analysis on slides 16–17. See B2 for the seed discrepancy.
- Post hoc 3p0 analysis of the four Exp 5C and Exp 7A per_clip_logits.jsonl files, Dec. 6, 7, 9 and 10, 2026. The comparison uses the same 1,547 clips and each model’s selected checkpoint.

---

## P22｜Data and methods
*Section: REFERENCES*

**Slide Content**
- [1] Shakya et al. (2021). Basketball-51. CS & IT, 11(7), 141–153.
- [2] Zhang et al. (2024). ACA-Net. Frontiers in Neurorobotics, 18, 1471327.
- [3] Liu et al. (2022). Video Swin Transformer. CVPR, 3202–3211.
- [4] Tran et al. (2018). A Closer Look at Spatiotemporal Convolutions. CVPR.
- [5] Kay et al. (2017). The Kinetics Human Action Video Dataset. arXiv:1705.06950.
- [6] Szegedy et al. (2016). Rethinking the Inception Architecture. CVPR.
- [7] Zuiderveld (1994). Contrast Limited Adaptive Histogram Equalization. Graphics Gems IV.
- [8] Jocher et al. (2023). Ultralytics YOLOv8. github.com/ultralytics/ultralytics
- [9] Zhang et al. (2022). ByteTrack. ECCV, 1–21.

**English talk track  /  4 seconds**
> These are our main references.

**中文答辯備忘**
- 九篇對應資料集、模型、預訓練資料、標籤平滑、影像增強及偵測追蹤。數據是本專題驗證結果，具體來源列在各頁備註。

**Sources**
- [1] S. R. Shakya, C. Zhang, and Z. Zhou, "Basketball-51: A Video Dataset for Activity Recognition in the Basketball Game," CS & IT, vol. 11, no. 7, pp. 141–153, May 2021. doi: 10.5121/csit.2021.110712. (Dataset source)
- [2] Y. Zhang, F. Zhang, Y. Zhou, and X. Xu, "ACA-Net: Adaptive Context-Aware Network for Basketball Action Recognition," Frontiers in Neurorobotics, vol. 18, Art. no. 1471327, Sept. 2024. doi: 10.3389/fnbot.2024.1471327.
- [3] Z. Liu, J. Ning, Y. Cao, Y. Wei, Z. Zhang, S. Lin, and H. Hu, "Video Swin Transformer," in Proc. IEEE/CVF CVPR, 2022, pp. 3202–3211.
- [4] D. Tran, H. Wang, L. Torresani, J. Ray, Y. LeCun, and M. Paluri, "A Closer Look at Spatiotemporal Convolutions for Action Recognition," in Proc. IEEE/CVF CVPR, 2018, pp. 6450–6459.
- [5] W. Kay et al., "The Kinetics Human Action Video Dataset," arXiv preprint arXiv:1705.06950, 2017.
- [6] C. Szegedy, V. Vanhoucke, S. Ioffe, J. Shlens, and Z. Wojna, "Rethinking the Inception Architecture for Computer Vision," in Proc. IEEE CVPR, 2016, pp. 2818–2826.
- [7] K. Zuiderveld, "Contrast Limited Adaptive Histogram Equalization," in Graphics Gems IV, P. S. Heckbert, Ed. Academic Press, 1994, pp. 474–485.
- [8] G. Jocher, A. Chaurasia, and J. Qiu, Ultralytics YOLOv8, 2023. [Online]. Available: https://github.com/ultralytics/ultralytics
- [9] Y. Zhang, P. Sun, Y. Jiang, D. Yu, F. Weng, Z. Yuan, P. Luo, W. Liu, and X. Wang, "ByteTrack: Multi-Object Tracking by Associating Every Detection Box," in Proc. ECCV, 2022, pp. 1–21.

---

## P23｜Thank you — Questions and discussion

**Slide Content**
- Questions and discussion
- github.com/tsai-y/basketball-shot-fusion-3d
- Project repository

**English talk track  /  4 seconds**
> Thank you. We welcome your questions.

**中文答辯備忘**
- 正文到此結束。答辯可跳到第 24 頁 B1 八組系統完整表、第 25 頁 B2 工程檢核與 s25 亂數、第 26 頁 B3 融合成功案例、第 27 頁 B4 尺寸與平滑對照、第 28 頁 B5 盲評與框稽核、第 29 頁 B6 各類未進球檢索與研究貢獻。
- 八類 CE、類型 CE、條件結果 CE 與中距離判對數算法收在 P8 備註。衍生二元、AUC、Brier 及 ECE 口徑收在 P9 備註。

**Sources**
- Project repository, https://github.com/tsai-y/basketball-shot-fusion-3d

---

## B1 (Slide 24, Hidden Backup)｜Eight systems on the same 1,547 validation clips
*Section: BACKUP  B1*

**Slide Content**
- Losses cover the joint label, shot type and outcome given type. The mp column counts hits out of 214.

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

- Compared with Dual-Swin, s24 corrected 103 errors and added 26. In s25, the counts were 61 and 61.
- * Includes CNN s25, which shares the global seed issue in B2. Dual-CNN was added post hoc.

**English backup answer**
> Here are all eight systems. The first mixed pair led on eight-class accuracy. Two CNNs came next. We added that comparison after setting our selection rule.

**中文答辯備忘**
- 三項 CE 依序是八類、四類投籃類型、給定正確類型的進球結果。每欄獨立四捨五入。mp 是 214 支中類型判對數。Binary 是八類最大類別衍生的進球判斷。
- Dual-CNN 是事後補算，1,288／1,547 支答對。相較 Dual-CNN，混合模型 s24 多答對 17 支，s25 少答對 60 支。採逐類機率各半平均，沿用原始選模與同批影片。
- 主要對照是雙 Swin。另做每次留一來源組的權重分析，CE 為 0.5459 與 0.6176。只檢查融合權重，不能當成從頭訓練的外部驗證。

**Sources**
- Exp 7A paired validation report, Dec. 10, 2026, sections 1–4. The s24 report is dated Dec. 9.
- Post hoc calculation on 1,547 matched validation clips from Exp 5C and Exp 7A, runs s24 and s25. Each pair averages per-class softmax probabilities.

---

## B2 (Slide 25, Hidden Backup)｜Model checks and the s25 seed mismatch
*Section: BACKUP  B2*

**Slide Content**
- Swin window indexing
- Coordinate indexing corrected 24,980 of 25,600 entries in the small-window check.
- Frozen CNN statistics
- All 111 buffers in 37 BatchNorm layers matched the pretrained values.
- CNN s25 random seeds
- The head and data used s25. Global CPU seeds stayed at s24. CUDA used the head seed. The effect on scores remains unknown.

**English backup answer**
> The second CNN used the intended head and data seeds. The global CPU and CUDA settings differed from the plan. We cannot tell how much that affected the scores.

**中文答辯備忘**
- s25 的資料順序、增強與分類頭照契約設定。Python、NumPy 和 Torch CPU 的全域設定沿用 20261024，CUDA 記錄為分類頭種子 20264025。無法證明偏差完全沒有影響。
- CNN 的三分進球召回由 156／173 降到 87／173。不能將差異直接歸因於亂數偏差。後續先鎖定完整亂數狀態並驗收。
- Swin 修正縮小視窗的位置索引，完整視窗數值等價。CNN 最佳與最後模型的 37 層 BN 共 111 個統計張量與預訓練權重一致。

**Sources**
- Exp 7A paired validation report, Dec. 10, 2026, sections 1–4. The s24 report is dated Dec. 9.
- Exp 7A paired report, sections 2.1 and 2.2. Swin dynamic position index audit.

---

## B3 (Slide 26, Hidden Backup)｜How fusion recovered a made mid-range shot
*Section: BACKUP  B3*

**Slide Content**
- Validation clip v165, s24
- Fusion corrected 2 of 181 clips that both models got wrong.
- Class probabilities for three of the eight labels
- Made mid-range led at 32.4%. All makes totaled 64.0%.
- *Chart (3 of 8 classes on `mp1_v165_004917`)*: `Mid-range miss` (Swin `49.3%`, CNN `2.5%`, Fusion `25.9%`), `Made three` (Swin `1.7%`, CNN `54.5%`, Fusion `28.1%`), `Made mid-range` (Swin `39.0%`, CNN `25.7%`, Fusion `32.4%`).

**English backup answer**
> Swin chose a missed mid-range shot. The CNN chose a made three. Their average put the correct label, a made mid-range shot, first. Only two shared errors in this run ended this way.

**中文答辯備忘**
- 事後示例 mp1_v165_004917。Swin 的 mp1 約 39.0%，CNN 的 mp1 約 25.7%，平均後成為最高類別 32.4%。另外兩個首選不同，平均後分別降至 25.9% 與 28.1%。
- 圖只列三類。將四種進球類相加是 64.0%。模型都錯的 181 支只有 2 支被救回，不能以這支說明一般情況，也不能由分數推論注意位置。
- 這頁是備用案例，僅在教授追問兩個模型都錯時能否救回、或詢問進球機率如何計算時使用。主講在第 23 頁結束。

**Sources**
- Exp 7A s24, Basketball-51 validation clip mp1_v165_004917 [1]. The chart shows three of eight probabilities.
- Post hoc calculation on 1,547 matched validation clips from Exp 5C and Exp 7A, runs s24 and s25. Each pair averages per-class softmax probabilities.

---

## B4 (Slide 27, Hidden Backup)｜How input size and label smoothing affected Swin
*Section: BACKUP  B4*

**Slide Content**
- Run s24 only. Each row uses the checkpoint with the lowest unsmoothed validation CE.

| Input (H × W) | Smoothing | CE ↓ | Accuracy | Macro-F1 | mp / 214 |
| --- | --- | --- | --- | --- | --- |
| 120 × 160 | Off | 0.8030 | 71.49% | 0.6064 | 48 |
| 120 × 160 | 0.05 | 0.8440 | 70.07% | 0.5930 | 46 |
| 224 × 224 | Off | 0.8133 | 71.17% | 0.5841 | 40 |
| 224 × 224 | 0.05 | 0.7512 | 76.92% | 0.7067 | 112 |
| 240 × 320 | 0.05 | 0.6917 | 79.31% | 0.7301 | 92 |

- Smoothing helped at 224 × 224 in s24. We did not run the native input without it.
- Final training used Adam at 0.0001, an effective batch of 16 and up to 30 epochs. We stopped after five epochs without a lower validation CE.

**English backup answer**
> In the first run, smoothing helped at the square size and hurt at the smallest size. We did not train a native-size model without smoothing.

**中文答辯備忘**
- P12 呈現兩次平均，這張只看 s24。224×224 的平滑比較由 71.17% 到 76.92%。到了原尺寸整體準確率升至 79.31%，但中距離類型判對由 112 降到 92。
- 最終設定是 FP32、Adam、無權重衰減與學習率排程。每次放 1 支影片，累積 16 支更新，尾批 8 支，每輪 450 次。驗證與選模不用平滑。

**Sources**
- Swin s24 reports, Exp 3A (Dec. 4), 5A (Dec. 5), 5A-2A (Dec. 6) and 5C (Dec. 7), 2026. Label smoothing [6].

---

## B5 (Slide 28, Hidden Backup)｜What the training-set audits measured
*Section: BACKUP  B5*

**Slide Content**

| Sample | Observation | Limit |
| --- | --- | --- |
| 24 clips, one reviewer | Labels matched on 17 of 24 at 224 × 224 and 19 of 24 at native size. | The same reviewer saw the clips twice. |
| 32 clips, 4,909 frames | YOLOv8n [8] found a ball box in 61 frames (conf. ≥ 0.25). Our cut rule reset ByteTrack [9] 46 times. | Frame coverage cannot establish recall. |
| 64 frames, 16 clips | The detector matched none of the 32 labeled balls. | One detector on a small sample. |
| 25 shooter and rim pairs | A doubled crop removed the entire rim in 23 frames. | All 25 lost more than half the rim area. |

- We used these checks to decide what to keep in the frame. We changed no validation labels.

**English backup answer**
> The reviewer could mark a clip as unclear. The detector audit counted frames with a box. Only the smaller manual sample let us check whether a box actually matched a ball.

**中文答辯備忘**
- 單人盲評按全部 24 支計。腳與線皆可見的 14 支 2p 或 mp 仍有 3 支互相混淆。沒有第二位判讀者，不能估跨人一致性。
- 32 支影片中球框出現 61 幀是框出現率。64 張人工標註圖才有球框可配對。固定 25 張雙框共現的裁切測試只檢查資訊保留，不推定模型準確率。

**Sources**
- Single-reviewer training audit, 24 clips. YOLOv8n [8] and ByteTrack [9] audit, 32 clips. Pilot-64 bounding-box report.

---

## B6 (Slide 29, Hidden Backup)｜Missed-shot retrieval by type and core contributions
*Section: BACKUP  B6*

**Slide Content**
- After model selection, we searched 1,547 validation clips for 740 missed shots across four shot types.
- Both pairs had the highest recall for missed threes and the lowest for missed mid-range shots.
- * Includes CNN s25 (see B2). Metrics use pre-cut validation clips and locked eight-class argmax predictions.

| Missed-shot query (true) | Mixed s24 / Prec. / Rec. | Mixed s25* / Prec. / Rec. |
| --- | --- | --- |
| 3p0  Missed three (356) | 88.4% / 96.3% | 87.1% / 91.0% |
| ft0   Missed free throw (90) | 96.2% / 84.4% | 87.5% / 70.0% |
| 2p0  Other missed two (171) | 68.6% / 75.4% | 67.2% / 69.6% |
| mp0  Missed mid-range (123) | 62.9% / 53.7% | 53.6% / 54.5% |

- Capstone I contributions 1  Grouped evaluation protocol Source-grouped split, duplicate/conflict cleaning and locked CE selection. 2  Controlled system comparison Native-frame filtering, input size vs. smoothing and mixed vs. same-model pairs. 3  Failure & localization audit v113 error concentration (CE 1.43 → 1.22–1.26), Pilot-64 rim loss and Swin index fix.

**English backup answer**
> Both pairs found over ninety percent of missed threes, but only about half of missed mid-range shots. For missed free throws, recall ranged from seventy to eighty-four percent. Comparing all four shot types shows where a coach would still miss relevant clips.

**中文答辯備忘**
- 四類未進球共 740 支，檢索範圍是全部 1,547 支驗證片。精確率以各查詢回傳的片數為分母，召回率以該類真實片數為分母。三分未進的召回率最高（96.3%、91.0%），中距離未進最低（53.7%、54.5%）。
- 罰球未進共有 90 支，兩組各找回 76 支和 63 支，召回率為 84.4% 與 70.0%。s25 仍漏了 27 支。其他兩分未進的召回率為 75.4% 與 69.6%。這是選模後的描述性分析。
- 若委員問創新與貢獻：本組未主張新融合演算法（等權平均為既有方法），三大貢獻在於來源分組與去重評估流程、固定條件的系統與輸入比較，以及追出 v113 錯誤集中、裁切遺失籃框與 Swin3D 縮小視窗索引修正。
- 若委員問 P16 與 P17 的 v113 表面矛盾：v113 對所有模型皆最難，Dual-Swin 在 v113 絕對 CE 高達 1.4293（其餘七組僅 0.43–0.61）；混合模型雖降至 1.2591（s24）與 1.2177（s25）而降幅最大，但絕對損失仍為他組兩倍以上，且 v113 中距離召回仍僅 8/55 與 12/55（Dual-Swin 為 9/55）。

**Sources**
- Post hoc per-class retrieval on 1,547 matched validation clips from Exp 5C and Exp 7A per_clip_logits.jsonl (Dec. 6–10, 2026). Locked eight-class argmax outputs.
- v113 absolute CE breakdown (n = 211): Dual-Swin 1.4293, Mixed s24 1.2591, Mixed s25 1.2177. Remaining 7 groups (n = 1,336): Dual-Swin 0.5084.

---
