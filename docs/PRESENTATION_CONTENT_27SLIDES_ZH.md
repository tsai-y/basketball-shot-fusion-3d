# 專題（一）口試簡報｜27 頁 4 人分段接力中文上台逐字講稿與答辯備忘（同步對齊 `v4.6` 英文簡報與單片系統雛形）

- **同步對應英文簡報檔**：[`Capstone_I_Oral_Defense_27Slides_v4_6.pptx`](Capstone_I_Oral_Defense_27Slides_v4_6.pptx)（投影片維持全英文、上台中文口頭報告，涵蓋系上全部 10 項評分指標，並於 P6 補齊 50 組來源分布、P10 強化 Swin 縮小視窗索引修正、P22 區分完整即時推論系統與六支影片離線展示版）
- **簡報結構**：**P1–P27** 為 27 頁正式主簡報（含 `P22 單片系統雛形實測截圖`、`P23 2027 研究時程`、`P24 團隊分工`、`P25 單片雛形總結與五月驗收判準`）；**B1–B6（第 28–33 頁）** 為置於 P27 之後的 6 頁 Q&A 備用頁（放映至 P27 停住，Q&A 按 `28`–`33` ＋ `Enter` 秒跳）。
- **現場實機展示備案（僅 Q&A 視需求開啟，不占 10 分鐘主講）**：
  - **學校電腦隨插即用（推薦）**：[`portable_demo_v1/Basketball_Demo_Offline_v1_0.html`](portable_demo_v1/Basketball_Demo_Offline_v1_0.html)（單檔 `4.84 MB`、免網路／免 Python／免 GPU，雙擊即播 6 支封存驗證片與雙模型切換，詳見文末 60 秒操作備案）。
  - **本機完整即時推論版（RTX 5070 Ti）**：`Demo App v1.1.1`（`http://127.0.0.1:8765/`，支援 1,547 支驗證片白名單離線／即時 FP32 雙模型推論）。
- **中文主講實測音節控時（P1–P27）**：共 **1634 個中文字**（含英文術語與數字共約 **1800 音節**），以口試穩健語速（約 225 音節／分鐘，含換頁停頓）實估 **8 分 32 秒**；加上 3 次組員交接換手（約 12 秒），全場總長約 **8 分 44 秒**，穩穩落在 10 分鐘口試上限內。
- **Q&A 同組協作與防呆原則**：
  - 各模組問題先由該棒主責人答第一層；委員深問跨模組底層程式、統計或種子檢核時，由 **第 2 棒（蔡勻凱，系統整合統籌）** 自然補充並跳 `B1 / B2`。
  - **`P21` 單人盲評交棒**：第 4 棒上台時直接點明「由第二棒配合解析度實驗執行 24 支單人盲評」，Q&A 若追問細部看片混淆，第 4 棒大方交由蔡勻凱說明即可。
  - **`P22` 推論時間口徑區分**：截圖內的 `0.379 s (live)` 是 Case 02 該次單片即時推論實測值（`Init load: 1.97 s` 為服務首次載入權重）；右側 `0.45 s per clip` 則是 `v1.0` 工程驗收於 RTX 5070 Ti 跑 16 支驗證片的平均值（不含載入權重）。主報告只講截圖，委員要求操作時於 Q&A 開啟單檔離線 Demo 示範。
  - **`P22–P25` 教練招募提問**：優先邀校隊／系籃教練或助教參與找五支片段計時；若教練人數有限，則以其他使用者列為可用性初測並誠實標註受測對象，不宣稱已證明教練實務效益。

---

## 四人分段接力總表（已鎖定正式口試順序與組員姓名）

| 棒次（組員姓名） | 負責頁碼 | 段落核心任務 | 中文字數／預估時間 | 主責 Q&A 與備用頁 |
| :--- | :---: | :--- | :---: | :--- |
| **第 1 棒（謝文傑／Wen-Chieh Hsieh）** | **P1–P6** | 動機、兩學期藍圖（含單片雛形）、八類任務、前人研究比較與來源分組切分 | 405 字／**2 分 06 秒** | P2/P6（範圍與切分）、B6（研究貢獻） |
| **第 2 棒（蔡勻凱／Yun-Kai Tsai）** | **P7–P12** | 雙分支對齊管線、原尺寸濾波、八類準則、Swin 視窗索引修正、注意力拆解與原生尺寸 | 361 字／**1 分 59 秒** | B2（動態索引修正）、B4（尺寸與平滑 s24）、P21 單人盲評與跨棒技術救場 |
| **第 3 棒（羅錦陽／Chin-Yang Lo）** | **P13–P18** | 跨架構互補、八類主結果、進球與校準指標（P15–P16）、`v113` 穩健性與中距離誤差 | 350 字／**1 分 51 秒** | B1（八系統總表）、B2（雙架構種子與 BN）、B3（雙錯救回實例） |
| **第 4 棒（胡彥緯／Yen-Wei Hu）** | **P19–P27** | 定位裁切稽核、光聖參訪落地、單片系統雛形實測、2027 片庫計畫、團隊分工、結論與致謝 | 518 字／**2 分 36 秒** | B5（訓練集稽核分母）、B6（四類未進球檢索）、P22–P25（單檔離線 Demo 與計時實驗） |

---

# 第 1 棒（謝文傑｜P1–P6）｜動機、兩學期藍圖、八類任務、前人研究比較與來源分組切分（共 405 中文字／約 2 分 06 秒）

## P1｜從籃球轉播辨識投籃類型與進球結果
*講者 1｜章節：封面｜預估 18 秒（66 中文字）*

**上台中文逐字講稿**　`[看向委員致意]`
> 各位委員、老師好。如果教練想從籃球回放找出所有「三分未進」，系統能找回多少、又會漏掉哪些？封面下方是兩學期總題目，本學期我們先完成短片辨識與裁切檢查。

**英文投影片畫面對照（Slide Content）**
- CAPSTONE I     /     TAMKANG UNIVERSITY
- Long-term project
- Instance Segmentation and Teaching-Oriented Adaptation for Vision-Language Reinforcement Learning Agents in Strategy Games
- Speaker 1: Wen-Chieh Hsieh    Speaker 2: Yun-Kai Tsai / Speaker 3: Chin-Yang Lo           Speaker 4: Yen-Wei Hu
- Advisor   Prof. Tzu-Chia Chen
- Basketball-51 [1]    /    Training frame

**中文答辯備忘（被追問時補充）**
- 第一棒（謝文傑）負責第 1–6 頁。開場直接問教練要找的片段，結尾回到同一個問題。四位報告者依序為第一棒謝文傑、第二棒蔡勻凱、第三棒羅錦陽、第四棒胡彥緯，分工依第 24 頁模組順序。
- 若教練要找三分未進的回放，我們能從一批已剪好的短片中找回多少？第 25 頁用找回、漏掉和誤報的片數回答。
- 登記題目中的策略遊戲、實例分割與教學導向學習涵蓋兩學期。本學期完成投籃辨識、機率評估與二維裁切檢查，尚未量測教學成效或教練節省的時間。
- 等權平均是既有方法。本組的工作包括按轉播來源分組、用相同片段比較系統，以及逐片追查融合錯誤和裁切遺失的線索。

---

## P2｜專題範疇與動機：回放辨識如何輔助教練檢討與兩學期藍圖
*講者 1｜章節：PROJECT SCOPE & MOTIVATION｜預估 23 秒（81 中文字）*

**上台中文逐字講稿**　`[指下方四格兩學期規劃圖]`
> 投籃類型與結果能幫教練挑選回放，但評估出手還需防守脈絡。下方實線是這學期完成的單片辨識與回播雛形；虛線則是明年一到五月的空間遮罩、片庫篩選與計時評估，整場自動偵測不在範圍內。

**英文投影片畫面對照（Slide Content）**
- How does a shot inform strategy?
- Why use broadcast footage?
- Shot type and outcome help coaches find plays to review. Judging whether a shot was a good choice also requires context, such as defensive pressure.
- A broadcast shows the court and the play without extra sensors. Camera cuts, small objects and changes in viewpoint can hide key details.
- Two-semester plan     Solid outline = completed work        Dashed outlines = proposed work
- Capstone I / Clip prototype / Replay a clip and / classify the shot
- Capstone II, Jan–Feb / Spatial cues / Test masks on / full frames
- Capstone II, Mar–Apr / Clip library / Filter by shot type / and outcome
- Capstone II, Apr–May / Evaluation / Test on new games / and time searches
- We start with pre-cut clips. Finding shots in full games remains outside this project.

**中文答辯備忘（被追問時補充）**
- 教練可用出手類型和進球結果整理回放。同樣是三分未進，可能來自空檔，也可能受到防守壓迫。這八個標籤無法判斷出手是否合理，或推論改變戰術會帶來什麼結果。
- 罰球 ft 是規則判給的出手機會，不能當作球員主動選擇的投籃位置。把它列入四類是為了沿用 Basketball-51 的標註。
- 專題一已完成雙模型單片辨識與回播雛形。使用者可從 1,547 支預切驗證片中選一支，檢視封存預測或執行推論。第 22 頁展示實際操作畫面。
- 專題二會在一、二月檢驗空間線索，三、四月擴充片庫篩選，四、五月用新場次評估辨識與檢索，另安排計時任務。整場定位、戰術優劣判定與教學成效不在本次驗收範圍。

---

## P3｜研究問題：我們能否同時辨識投籃類型與進球結果？
*講者 1｜章節：RESEARCH QUESTION｜預估 19 秒（57 中文字）*

**上台中文逐字講稿**　`[指左側 4×2 八類矩陣]`
> 我們採用 Basketball-51，把中距離 mp 與其他兩分球分開，加上三分與罰球，配進或未進共八類；三分未進是 3p0。短片約六秒，含出手後記分板變化，屬離線回放辨識。

**英文投影片畫面對照（Slide Content）**
- **8-Class Matrix**: `Miss` (`2p0`, `mp0`, `3p0`, `ft0`) × `Make` (`2p1`, `mp1`, `3p1`, `ft1`)
- Finding missed threes
- A coach wants to find missed threes (3p0). The clips last about six seconds and can show what happens after the shot.
- Four types × two outcomes
- Basketball-51 separates mid-range shots (mp) from other two-pointers (2p). The other types are threes (3p) and free throws (ft).
- Training examples from Basketball-51 [1]

**中文答辯備忘（被追問時補充）**
- 標籤尾碼 0 表示未進，1 表示進球。3p0 是三分未進。mp 和 2p 都算兩分，資料集把中距離另外列出，我們沿用其標籤，沒有自訂距離分界。
- 每支短片約六秒，可能看得到出手後的記分板、球員反應與鏡頭移動。因此結果適用於回放辨識，不能解讀成出手前預測命中率。
- 若要確認模型是否依賴記分板，可固定同一批片段與其他條件，分別遮住記分板或限制出手後可見的時間，再比較表現。

---

## P4｜前人研究與定位：既有文獻如何塑形本組實驗設計
*講者 1｜章節：PRIOR WORK & POSITIONING｜預估 25 秒（69 中文字）*

**上台中文逐字講稿**　`[依序指表格四列]`
> 前人研究上，R(2+1)D 分解空間與時間卷積，我們改吃全畫面並凍結 37 層 BatchNorm 統計量；Swin3D 以位移視窗連結跨幀特徵。因預訓練與正規化不同，屬完整系統比較；我們也測了 ACA 注意力與裁切風險。

**英文投影片畫面對照（Slide Content）**
- We compare complete systems. / Swin and the CNN use different Kinetics-400 weights [5], normalization and batch statistics.

| Prior work | What it offers | What we checked | Our decision |
| --- | --- | --- | --- |
| C3D [10] R(2+1)D-18 [4] | R(2+1)D separates spatial and temporal convolutions. | The default 112 × 112 crop in torchvision omits court context. | Use full frames and freeze running statistics in 37 BN layers. |
| ACA-Net [2] ResNet-50 | LSTA and TSCI add attention to a 2D network. | Would these modules also help Swin? | Test attention and image filtering separately. |
| Video Swin [3] Swin3D-T | Shifted windows link patches across frames. | Smaller windows exposed an indexing issue at 120 × 160. | Correct the indices and compare input sizes. |
| YOLOv8n [8] ByteTrack [9] | Detect people and balls, then track people. | YOLO missed 32 of 32 balls. Manual crops often lost the rim. | Keep the full frame. Test masks next semester. |


**中文答辯備忘（被追問時補充）**
- C3D 直接用三維卷積。R(2+1)D 則在殘差網路中把卷積拆成二維空間與一維時間兩步。112×112 是本次 torchvision 預訓練權重的預設裁切尺寸，模型也能接收 240×320 全畫面。
- 每次只送入一支影片，累積梯度不會增加單次 BatchNorm 的樣本數。因此固定 37 層預訓練統計量，縮放與平移參數仍可學習。
- ACA-Net 提供注意力模組的設計依據。我們依論文重建基準，另外設計並比較中位數濾波加 CLAHE。原論文沒有驗證本組這套前處理。
- Swin 在特定縮小視窗有 24,980/25,600 個相對位置索引錯位，修正細節見 B2。兩個分支的預訓練權重、正規化與批次統計處理也不同，分數反映整套系統的差異。

---

## P5｜從文獻到系統設計：為何保留全畫面並測試異質融合
*講者 1｜章節：FROM PRIOR WORK TO OUR DESIGN｜預估 19 秒（58 中文字）*

**上台中文逐字講稿**　`[順著流程圖實線往右指]`
> 三項實證決定了候選系統：為 Swin 保留濾波、在類型損失上升時捨棄額外注意力，並因緊密裁切常切掉籃框而保留全畫面；最後測試 Swin 加 CNN 能否勝過雙 Swin。

**英文投影片畫面對照（Slide Content）**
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

**中文答辯備忘（被追問時補充）**
- 先在 120×160 分別比較前處理。Swin 的準確率平均增加 2.65 個百分點，ACA 下降 1.16 個百分點，因此兩者採用不同設定。
- Swin 加上 LSTA 和 TSCI 後，投籃類型的損失增加。我們接著檢查輸入尺寸，想知道保留更多空間細節能否幫助辨識，尚未證實模型用了腳位或場線。
- 人工框檢查發現，放大出手者裁切範圍仍常切掉籃框。因此候選系統保留全畫面，再與事前指定的 Dual-Swin 比較。Dual-CNN 是事後補算的對照。
- 若被問到創新性，先說明兩個可以重查的工作。縮小視窗位置索引有座標核對結果，見 B2。模型互補性則有逐片配對統計，見第 13 頁。

---

## P6｜評估切分：訓練與驗證使用互不重疊的來源群組
*講者 1｜章節：EVALUATION｜預估 23 秒（74 中文字）*

**上台中文逐字講稿**　`[指左右 35 組與 8 組圓點及左下角 50 組分組說明，講完交棒給第 2 棒]`
> 同一轉播共享球衣與場線，我們將 50 組來源切為 35 組訓練、8 組驗證，其餘 7 組屬早期接觸過的歷史測試集，另排除 34 支重複與衝突片。這八組已反覆選模，獨立評估需要新比賽。以下交給第二棒。

**英文投影片畫面對照（Slide Content）**
- Each dot represents one source group
- Why group clips?
- Clips from one broadcast share court markings, uniforms and camera angles.
- What the scores mean
- 35 training groups / 7,192 clips
- 8 validation groups / 1,547 clips
- The remaining 7 groups (1,538 clips) belong to the historical test split (50 groups, 10,277 clips total).
- We removed 24 duplicate copies and excluded 10 clips with conflicting labels.
- We repeatedly selected models on these eight groups. Our project used the test set earlier. Independent evaluation requires new games.

**中文答辯備忘（被追問時補充）**
- 原始 10,311 支影片中，移除 24 份同標籤重複副本，另隔離 5 對標籤衝突片。v160 和 v166 含相同檔案，51 個代碼合併為 50 個來源組，未逐一核對正式賽程。
- 訓練 35 組共 7,192 支，驗證 8 組共 1,547 支，既有測試 7 組共 1,538 支。labelrev1 只把一支訓練片從 3p1 改為 2p1，片數不變。
- 同一轉播的球衣、地板和鏡位相近，分組可減少這些線索跨集合重複。八組驗證片反覆用於選模，既有測試集也曾在早期使用，仍須保留新比賽做獨立評估。
- 交棒時問兩個分支實際讀到哪些影格，第二棒從共用輸入和各自正規化接續。

---

# 第 2 棒（蔡勻凱｜P7–P12）｜雙分支對齊管線、原尺寸濾波、八類準則、Swin 視窗索引修正、注意力拆解與原生尺寸（共 361 中文字／約 1 分 59 秒）

## P7｜系統方法：如何為同一支影片合併兩個模型的預測
*講者 2｜章節：METHOD｜預估 21 秒（72 中文字）*

**上台中文逐字講稿**　`[接棒點頭，指中間雙分支流程圖]`
> 好，我負責 Swin 適配與共用評估管線。驗證時兩模型看相同的 50 張原尺寸濾波影格；訓練時變動抽樣並對整片套用一致翻轉與調色。兩分支各自正規化輸出機率後，等權平均取最高類。

**英文投影片畫面對照（Slide Content）**
- Swin3D-T / 8 probabilities
- 50:50 average / Pick the class with the highest probability
- 50 frames / 240 × 320 pixels
- Full frame / Median filter and CLAHE
- R(2+1)D-18 / 8 probabilities
- Class probability = 0.5 × Swin probability + 0.5 × CNN probability
- Vary the 50 sampled frames. Apply the same flip and color adjustment throughout each clip.
- Training
- Both models use the same 50 frames, each with its own normalization.
- Validation

**中文答辯備忘（被追問時補充）**
- 第二棒負責第 7–12 頁。我的工作涵蓋 Swin 適配和共用評估流程。先核對兩支模型收到相同的 50 幀，再按片段 ID、來源組、真值與八類順序對齊機率。任何一項不一致都不能直接逐列平均。
- 訓練保留首尾兩幀，中間分成 48 段各抽一幀。同一片的翻轉與調色參數一致，以免造成畫面跳動。驗證時兩個分支讀取相同的 50 幀，均勻取樣且不做隨機增強。
- 兩個分支各自使用預訓練時的正規化方式，先分別做 softmax，再把同類的兩個機率取平均。八個平均值中最高者就是預測標籤。
- 事前固定各占一半，避免在同一驗證集反覆調權重。各組雖然都有兩個模型，實際運算成本仍要另外量測。

---

## P8｜前處理：濾波改變局部對比，同時柔化細微紋理
*講者 2｜章節：METHOD｜預估 15 秒（50 中文字）*

**上台中文逐字講稿**　`[指下方籃網與記分板放大圖]`
> 看籃網與記分板放大圖：中位數濾波抑制雜訊，但會柔化細線；LAB 亮度通道 CLAHE 則增強暗部對比。實際效益我們直接看驗證集數據。

**英文投影片畫面對照（Slide Content）**
- Original
- Median filter and CLAHE
- 1   Median filter
- A 3 × 3 filter reduces isolated noise. It can also blur net strands and small digits.
- 2   Local contrast
- At native size, we apply CLAHE [7] to the L channel in LAB with a 3 × 3 grid and an OpenCV clip limit of 0.8.
- Matched close-ups show the trade-off. We check its effect on validation performance.

**中文答辯備忘（被追問時補充）**
- 左右取自同一張訓練影格，籃網與記分板的局部放大範圍一致。模型仍讀整幀，局部圖只用來看細節。
- 先用 3×3 中位數濾波抑制孤立雜訊，再對 LAB 亮度通道套用 CLAHE，網格為 3×3，對比限制值為 0.8。兩步都在縮放前完成。
- 局部對比變強可能讓暗處較清楚，但無法找回濾掉的細網線或小字。單張圖只能展示這個取捨，驗證數字見第 10 頁。
- 如何判定值不值得用？在同一模型內比較原片與前處理版本，保持其他設定一致，再看第 10 頁。兩步合用的分數無法單獨證明中位數濾波有益。

---

## P9｜評估準則：我們如何選模與比較八類系統
*講者 2｜章節：EVALUATION｜預估 17 秒（44 中文字）*

**上台中文逐字講稿**　`[指表格三項指標與下方門檻框]`
> 選模採未平滑八類 Cross-Entropy 最低的輪次，對高信心誤判懲罰更重。以雙 Swin 為事前對照，混合配對必須同時降低 CE 且不降低 Macro-F1。

**英文投影片畫面對照（Slide Content）**
- A mixed pair had to lower CE without lowering Macro-F1 relative to Dual-Swin.
- Dual-Swin averages class probabilities from runs s24 and s25. Validation uses unsmoothed labels.

| Metric | What it tells us |
| --- | --- |
| Cross-entropy (CE) | Confident errors cost more. We select the epoch with the lowest validation CE. |
| Eight-class accuracy | A prediction counts only when both shot type and outcome match. |
| Macro-F1 | Each of the eight classes contributes equally. |


**中文答辯備忘（被追問時補充）**
- 每輪用 1,547 支驗證片的真實類別機率計算負自然對數，再取平均。以未平滑八類 CE 最低的輪次為準，同分取較早輪，連續五輪沒改善就早停，最多 30 輪。
- 比較融合系統時，以 Dual-Swin 為事前對照，要求八類 CE 降低且 Macro-F1 不下降。Macro-F1 把八類 F1 等權平均。單模 CNN 對 Swin 的規則在 s24 是事後套用，s25 才事先訂定。
- 將同一類型的進球和未進機率加總，可算四類 CE。八類 CE 減去四類 CE 就是給定真實類型的條件結果 CE。中距離判對數另從八類最高機率標籤讀取類型，分母是 214。
- 曾在 120×160 嘗試條件雙分類頭，驗證 CE 為 0.8796、準確率 68.97%。同設定八類單頭為 0.8030、71.49%，因此保留單頭。
- 若委員問第二棒做了什麼分析，可用第 11 頁說明。把八類損失拆開後，能區分出手類型變差或給定類型下的結果變差，兩者會導向不同實驗。

---

## P10｜前處理與索引修正：濾波後 Swin 準確率上升、ACA 重建下降
*講者 2｜章節：PREPROCESSING｜預估 26 秒（64 中文字）*

**上台中文逐字講稿**　`[指表格 Swin 兩列與底部縮小視窗索引修正說明]`
> 在 120 乘 160 下，Swin3D 末階段視窗從 8×7×7 縮為 8×4×5；我先依三維座標修正 24,980 個錯位索引並驗證全部 25,600 筆，再以同修正比較原片與濾波。結果濾波讓 ACA 重建微降，Swin 平均升 2.65 個百分點，故保留濾波。

**英文投影片畫面對照（Slide Content）**
- Eight-class validation at 120 × 160 pixels. Compare raw and filtered inputs within each model.
- After filtering, Swin gained 2.65 percentage points and ACA lost 1.16 points.
- At 120 × 160, Swin’s final window shrinks from 8 × 7 × 7 to 8 × 4 × 5. We identified and corrected 24,980 mismatches among 25,600 relative position indices, verified all entries against 3D coordinates, and applied the same fix to both inputs (B2).

| Model | Input | CE ↓ | Accuracy ↑ | Macro-F1 ↑ |
| --- | --- | --- | --- | --- |
| ACA, one run | Raw | 1.0621 | 61.99% | 0.4870 |
| ACA, one run | Filtered | 1.0548 | 60.83% | 0.4528 |
| Swin, two-run mean | Raw | 0.8646 | 68.42% | 0.5433 |
| Swin, two-run mean | Filtered | 0.8064 | 71.07% | 0.5932 |


**中文答辯備忘（被追問時補充）**
- 我的修正針對 Swin 在 120×160 輸入下的 8×4×5 視窗。直接取 8×7×7 索引矩陣左上角會沿用舊空間步距。我依實際時空座標選取對應列與欄，沿用預訓練偏置表。
- 只在同一模型內比較原片與濾波。ACA 是一次結果，Swin 是兩次的描述性平均，不能據此把差異完全歸因於模型架構。
- ACA 的 CE 從 1.0621 微降至 1.0548，但準確率下降 1.16 個百分點，Macro-F1 下降 0.0342。Swin 兩次準確率都提高，平均增加 2.65 個百分點。
- 這項比較的輸入都是 120×160。後續原尺寸 Swin 和 CNN 沿用濾波，尚未分別驗證在 240×320 的效果。
- 如何驗證？原先 25,600 個索引中有 24,980 個與獨立座標公式不符，修正後全部相符。完整 8×7×7 視窗的輸出和梯度也與原版逐位元相同。這是索引正確性的檢驗，沒有量到修正本身帶來多少準確率提升，詳見 B2。

---

## P11｜誤差拆解：額外注意力模組提高了投籃類型損失
*講者 2｜章節：ERROR ANALYSIS｜預估 17 秒（60 中文字）*

**上台中文逐字講稿**　`[指 Change 欄位的 +0.0825 與 −0.0282]`
> 接著拆解損失：加入 ACA 注意力雖微降進球結果損失，但投籃類型損失上升更多、總損失反增，故捨棄額外注意力，轉而測試放大畫面能否保留場線線索。

**英文投影片畫面對照（Slide Content）**
- We adapted LSTA and TSCI from ACA-Net [2] for Swin at 120 × 160 in run s24.
- We dropped the extra attention because it increased total loss.
- We used true shot types only for error analysis and calculated changes before rounding.
- Could larger frames preserve foot positions and court lines?

| Validation loss | Swin | With LSTA + TSCI | Change |
| --- | --- | --- | --- |
| Shot type | 0.4863 | 0.5688 | +0.0825 |
| Outcome given the true type | 0.3167 | 0.2884 | −0.0282 |
| Total eight-class CE | 0.8030 | 0.8572 | +0.0542 |


**中文答辯備忘（被追問時補充）**
- 在 120×160 的 Swin s24 加入 LSTA 與 TSCI，前者整合不同時間長度的資訊，後者結合空間與特徵通道資訊。兩個模組一起加入，無法分別估計效果。
- 投籃類型 CE 增加 0.0825，條件結果 CE 變化為 −0.0282，八類總 CE 增加 0.0542。各差值先以未四捨五入的原始數字計算，再各自取四位小數。
- 用真實聯合類別機率除以該類型的進球與未進機率總和，可得條件機率。真實類型只用於事後拆解錯誤。類型損失增加促使我們檢查輸入尺寸，還無法指出模型忽略了哪些線索。
- 若委員問為何沒有繼續加注意力，我會先指出總 CE 變差，再解釋類型 CE 的增幅超過條件結果 CE 的降幅。這次只檢查 s24 的這個組合，其他接法仍有待評估。

---

## P12｜輸入尺寸：Swin 於原生尺寸達到最高準確率
*講者 2｜章節：INPUT SIZE｜預估 24 秒（71 中文字）*

**上台中文逐字講稿**　`[指三張同影格尺寸圖與右側表格，講完交棒給第 3 棒]`
> 同標籤平滑下，原生 240 乘 320 比方形再升約三個百分點達 77.63%，較原片累積提升逾九個百分點。因像素與長寬比同變不做單一歸因，保留原生尺寸進入融合——加入 CNN 能否補足 Swin？請第三棒說明。

**英文投影片畫面對照（Slide Content）**
- Mean accuracy across two runs
- 120 × 160
- 224 × 224
- 240 × 320
- Same frame at each input shape (H × W)
- With label smoothing of 0.05 [6], accuracy rose 3.07 percentage points from square to native frames.
- We kept the full 240 × 320 frame. Pixel count, aspect ratio and feature grid changed together (B4).

| Input | Smoothing | Accuracy |
| --- | --- | --- |
| 120 × 160 | Off | 71.07% |
| 224 × 224 | 0.05 | 74.56% |
| 240 × 320 | 0.05 | 77.63% |


**中文答辯備忘（被追問時補充）**
- 這頁是兩次的平均。224×224 和 240×320 都用 0.05 標籤平滑，準確率從 74.56% 升至 77.63%，相差 3.07 個百分點。像素數、長寬比和特徵圖網格同時改變。
- 中距離類型判對數在 s24 從 112 降到 92，在 s25 從 72 升到 116。兩次方向不同，整體準確率提高未必表示中距離也改善。
- 120×160 這列沒用平滑。原尺寸缺少關閉平滑的對照，無法單獨估計原尺寸下的平滑效果。B4 列出 s24 的組合。
- 若問實作決策，我保留全幀原尺寸和標籤平滑，讓兩種模型以相同畫面比較。交棒時問加入 CNN 能否補足 Swin 的錯誤，由第三棒以逐片配對回答。

---

# 第 3 棒（羅錦陽｜P13–P18）｜跨架構互補、八類主結果、進球與校準指標（P15–P16）、`v113` 穩健性與中距離誤差（共 350 中文字／約 1 分 51 秒）

## P13｜模型互補分析：不同模型是否能互相修正錯誤？
*講者 3｜章節：MODEL COMPARISON｜預估 19 秒（58 中文字）*

**上台中文逐字講稿**　`[接棒點頭，指表格中間 Exactly one right 欄]`
> 好，不同模型能互補嗎？當只有一個模型答對時，第一組混合配對在 232 支中保住 169 支；事後補算的雙 CNN 在另一批片段也保住 167 支，顯示同架構同樣能互補。

**英文投影片畫面對照（Slide Content）**
- Each cell shows correct predictions after fusion divided by the number of clips in that group.
- The s24 mixed pair kept 169 correct answers when only one model was right. Dual-CNN kept 167 on a different set of clips.
- Net gains over the CNN alone were 32 clips in s24 and 29 in s25. * Includes CNN s25 (see P14 and B2).

| Model pair | Both right | Exactly one right | Both wrong |
| --- | --- | --- | --- |
| Dual-Swin | 1,094 / 1,094 | 133 / 214 | 1 / 239 |
| Swin + CNN s24 | 1,134 / 1,134 | 169 / 232 | 2 / 181 |
| Swin + CNN s25* | 1,033 / 1,033 | 194 / 308 | 1 / 206 |
| Dual-CNN* (post hoc) | 1,120 / 1,120 | 167 / 232 | 1 / 195 |


**中文答辯備忘（被追問時補充）**
- 第三棒負責第 13–18 頁。先指表格中間一欄，解釋分母，再比較融合後保留多少正確答案。CNN 的 37 層 BatchNorm 固定預訓練統計量，縮放與平移參數仍參與學習。
- 每列把 1,547 支片分成兩個模型都對、恰一個對、兩個都錯。分母是該情形的片數，分子是平均機率後答對的片數。兩個模型也可能選了不同的錯誤答案。
- 只有 CNN 判對時，混合 s24 保住 94/139，只有 Swin 判對時保住 75/93。s25 依序保住 81/166 和 113/142。相對各自的 CNN 單模，融合淨增 32 和 29 支。
- 混合 s24 與 Dual-CNN 恰一個判對的片數都是 232，但影片集合不同。只看 169 與 167 的差距，無法證明不同架構比較互補。
- 兩個分支同次的資料與分類頭種子有配對。星號表示含 CNN s25，其全域亂數設定偏離該次計畫，分數影響未知。Swin 沿用既有設定，兩者的實際紀錄見 B2。

---

## P14｜八類主結果：兩組異質配對皆通過 Dual-Swin 門檻
*講者 3｜章節：EIGHT-CLASS RESULTS｜預估 22 秒（70 中文字）*

**上台中文逐字講稿**　`[指八類主結果表與下方星號註記]`
> 八類主結果中，兩組異質配對都通過雙 Swin 門檻，分別達八成四與七成九準確率，但僅第一組勝過雙 CNN。第二組救回與新增錯誤各 61 支，且 CNN 全域種子偏離計畫、影響未知，故保留為候選。

**英文投影片畫面對照（Slide Content）**
- We compared each pair with Dual-Swin on 1,547 validation clips. We added Dual-CNN afterward.
- Only s24 beat Dual-CNN on all three metrics. The s25 pair corrected 61 Dual-Swin errors and added 61, tying on accuracy.
- * CNN s25 used the planned data and head seeds. Its global seeds differed from the plan. The effect is unknown. B2 lists the settings for both model families.

| Model pair | CE ↓ | Accuracy ↑ | Macro-F1 ↑ |
| --- | --- | --- | --- |
| Dual-Swin | 0.6340 | 79.38% | 0.7390 |
| Swin + CNN s24 | 0.5452 | 84.36% | 0.7954 |
| Swin + CNN s25* | 0.6152 | 79.38% | 0.7403 |
| Dual-CNN* (post hoc) | 0.5862 | 83.26% | 0.7827 |


**中文答辯備忘（被追問時補充）**
- 對照 Dual-Swin，混合 s24 修正 103 支、新增 26 支錯誤，淨增 77 支。混合 s25 修正與新增錯誤各 61 支，總答對數同為 1,228，Macro-F1 只增加約 0.00134。
- 兩組都達到 CE 降低且 Macro-F1 不下降的門檻。改與事後加入的 Dual-CNN 比，s24 多答對 17 支，s25 少答對 60 支。只有 s24 在八類三項指標都勝出。
- 兩個分支的資料及分類頭種子依次配對。Swin 與 CNN 在 s25 的 Python、NumPy、Torch CPU 全域種子都仍為 20261024，CUDA 記錄為 20264025。Swin 沿用原規格，CNN s25 偏離計畫。
- 星號標出含 CNN s25 的結果。影響大小與方向未知，兩次比較也共用同一批驗證片，因此保留混合系統為候選，尚不能宣稱穩定勝出。這些分數僅描述兩次實驗，沒有統計顯著性結論。
- 為什麼同樣答對 1,228 支還能達標？兩組出錯的影片和給真實類別的機率不同，CE 會改變。事前條件只要求 CE 降低、Macro-F1 不下降，沒有要求準確率增加。

---

## P15｜進／未進評估準則：我們如何衡量命中排序與機率校準
*講者 3｜章節：EVALUATION｜預估 16 秒（49 中文字）*

**上台中文逐字講稿**　`[指進球指標定義表]`
> 進球評估皆由八類輸出推導：進球準確率直接讀最高機率類別；排序指標 ROC-AUC、Brier 與十區間校準誤差 ECE 則把四個進球類機率加總。

**英文投影片畫面對照（Slide Content）**
- We add the four made-shot probabilities to calculate ROC-AUC, Brier score and ECE.
- All four measures come from the eight-class scores. We used no separate binary model in this comparison.

| Metric | What it tells us |
| --- | --- |
| Make/miss accuracy ↑ | How often the top class gives the correct outcome. |
| ROC-AUC ↑ | How well the model ranks made shots above misses. |
| Brier score ↓ | The average squared error between the predicted probability and the actual outcome (0 or 1). |
| Expected calibration error (ECE) ↓ | How closely predicted probabilities match observed make rates across ten bins. |


**中文答辯備忘（被追問時補充）**
- 進球準確率直接讀八類最高機率標籤的尾碼。另把四個進球類別的機率加總，用於 ROC-AUC、Brier 與 ECE，沒有另訓練二分類器。
- ROC-AUC 衡量隨機抽一支進球和一支未進時，進球那支分數較高的比例，同分算一半。Brier 是預測進球機率與實際 0 或 1 之間的平均平方誤差。
- ECE 把進球機率分為十個等寬區間，計算各區平均預測值與實際進球率的絕對差，再按片數加權。分箱方式會影響結果。
- 若改用合計進球機率達 0.5 作決策，兩組混合會分別有 3 支與 11 支改判。這只用於事後核對，沒有更換主結果的判定方式。
- 若要舉例，B3 同一支球的第一名是 mp1，機率 32.4%。加總四個進球類別後是 64.0%。兩個數值回答的問題不同。

---

## P16｜進／未進結果：兩組異質配對提升進球排序，但校準誤差上升
*講者 3｜章節：MAKE/MISS RESULTS｜預估 21 秒（59 中文字）*

**上台中文逐字講稿**　`[指 ROC-AUC 與最後一欄 ECE]`
> 結果兩組異質配對的排序與 Brier 誤差都優於雙 Swin，但最後一欄校準誤差 ECE 反而升高，說明排序變好不代表機率更準；單看進球準確率以第一組單模 CNN 94.89% 最高。

**英文投影片畫面對照（Slide Content）**
- Compared with Dual-Swin, both mixed pairs had lower Brier scores and higher calibration error.
- CNN s24 alone led all eight systems on make/miss accuracy (94.89%). Dual-Swin had the lowest ECE (0.0188).
- * These pairs include CNN s25. See B1 for all eight systems and B2 for random seed settings.

| Model pair | Accuracy ↑ | ROC-AUC ↑ | Brier ↓ | ECE ↓ |
| --- | --- | --- | --- | --- |
| Dual-Swin | 92.05% | 0.9712 | 0.0611 | 0.0188 |
| Swin + CNN s24 | 94.57% | 0.9822 | 0.0442 | 0.0247 |
| Swin + CNN s25* | 91.98% | 0.9753 | 0.0582 | 0.0343 |
| Dual-CNN* (post hoc) | 94.83% | 0.9814 | 0.0466 | 0.0522 |


**中文答辯備忘（被追問時補充）**
- CNN s24 的 94.89% 是由八類最高機率標籤推得的進球準確率，八類準確率為 82.29%。若需求只有進球判讀，這個單模值得納入成本比較。
- 相對 Dual-Swin，兩組混合都提高 ROC-AUC、降低 Brier，但十等寬區間的 ECE 都高於 0.0188。逐片平方誤差減少和分箱後的校準落差增加可以同時發生。
- 本次只量測校準情形，沒有在驗證片上重新調整機率。混合 s25 與 Dual-CNN 都含 CNN s25，星號標記它偏離全域種子計畫。Swin 採原有規格，資料與分類頭仍有配對，影響未知。
- 若教練希望看到可信的命中機率，優先用獨立的開發資料估計校準參數，固定後再用新比賽量 Brier 和 ECE。現在的分數只能用於分析辨識表現。

---

## P17｜跨來源穩健性：`s25` 的損失優勢高度仰賴 `v113` 群組
*講者 3｜章節：ROBUSTNESS｜預估 16 秒（53 中文字）*

**上台中文逐字講稿**　`[指長條圖最左側 v113 大幅向下的橘藍雙柱]`
> 看跨組損失差值：第一組在七組改善，第二組僅四組改善；一旦排除最左邊的 v113，第二組的損失優勢就會反轉。主結果仍保留全部八組。

**英文投影片畫面對照（Slide Content）**
- CE difference by group (Swin + CNN minus Dual-Swin)
- Groups with lower CE
- s24    7 of 8
- s25    4 of 8
- Without v113, s25 had higher CE than Dual-Swin (0.5201 vs. 0.5084).
- Negative values favor fusion. The main results include all eight groups.

**中文答辯備忘（被追問時補充）**
- 每根柱是該組混合系統的八類 CE 減掉 Dual-Swin 的 CE，負值代表混合較低。s24 在八組中的七組較低，s25 只有四組。整體 CE 按片數加權。
- v113 占 211/1,547 支，混合 s25 在這組低了 0.2116。若只看其餘 1,336 支，s25 為 0.5201，反而比 Dual-Swin 的 0.5084 高 0.0117。
- v113 的改善幅度大，絕對損失仍高。Dual-Swin 在這組的 CE 為 1.4293，兩組混合降至 1.2591 和 1.2177。下一頁看的是其中一種錯誤，兩項觀察可以並存。
- 這項事後分析沿用固定預測，沒有重訓或重選輪次。主結果始終保留八組。
- 若問能否把 v113 排除，回答主表仍包含它。移除單一來源後 s25 的比較方向改變，提醒我們需要更多新場次，不能靠刪除難例取得漂亮分數。

---

## P18｜誤差集中度：超過六成的 `mp → 2p` 誤判來自 `v113`
*講者 3｜章節：ERROR ANALYSIS｜預估 18 秒（61 中文字）*

**上台中文逐字講稿**　`[指表格最後兩列 72/69 與 63.9%/60.9%，講完交棒給第 4 棒]`
> v113 只占全部中距離的四分之一，卻占超過六成把中距離誤判成其他兩分球的錯誤。鏡位與標註界線需後續複查，驗證標籤維持不動。最後請第四棒報告。

**英文投影片畫面對照（Slide Content）**
- We count mid-range shots (mp) and other two-pointers (2p) by shot type, regardless of outcome.
- Group v113 contained 55 of 214 mid-range shots (25.7%). The s24 pair identified 8 of those 55 correctly and the s25 pair identified 12.
- Camera angles and labeling criteria need review. We kept all validation labels unchanged.

| Mid-range measure | Swin + CNN s24 | Swin + CNN s25 |
| --- | --- | --- |
| Recall across 214 true mp clips | 109 / 214  (50.9%) | 115 / 214  (53.7%) |
| Precision among predicted mp clips | 109 / 157  (69.4%) | 115 / 198  (58.1%) |
| Mid-range shots mistaken for 2p | 72 | 69 |
| Share of those errors from v113 | 46 / 72  (63.9%) | 42 / 69  (60.9%) |


**中文答辯備忘（被追問時補充）**
- 本頁只問最高機率標籤的類型是否為 mp。兩次各答對 109 和 115 支，若還要求進球結果正確，就只剩 105 和 107 支。預測 mp 的片數由 s24 的 157 增至 s25 的 198，召回率上升，精確率下降。
- v113 占全部中距離的 55/214，約四分之一。若分母改成所有 mp 誤判為 2p 的片段，v113 卻占 46/72 和 42/69，兩次都超過六成。
- v113 內的中距離召回為 8/55 和 12/55，其餘七組為 101/159 和 103/159。鏡頭角度、出手分布與標註分界都值得複查，現有資料不足以裁定錯標。驗證標籤維持原樣。
- 交棒時保留一個實作問題。既然出手區域容易混淆，縮小畫面是否能幫忙？第四棒從人工框檢查說明會遺失哪些結果線索。

---

# 第 4 棒（胡彥緯｜P19–P27）｜定位裁切稽核、光聖參訪落地、單片系統雛形實測、2027 片庫計畫、團隊分工、結論與致謝（共 518 中文字／約 2 分 36 秒）

## P19｜定位稽核：出手者裁切經常切掉整個籃框標註框
*講者 4｜章節：LOCALIZATION｜預估 17 秒（54 中文字）*

**上台中文逐字講稿**　`[接棒點頭，指上方三個大數字]`
> 好，裁切球員有幫助嗎？未微調 YOLO 沒抓到任何標註球；就算把人工出手者框放大兩倍，25 張共現畫面仍有 23 張完全切掉籃框，支持保留全畫面。

**英文投影片畫面對照（Slide Content）**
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

**中文答辯備忘（被追問時補充）**
- 第四棒負責第 19–27 頁。這次用 YOLOv8n 逐幀找球與人，只把人物框送入 ByteTrack。找不到可靠球框時，無法只靠人物 ID 指認持球者或出手者。
- 從 16 支訓練片各抽 4 幀。其中 25 幀可同時人工標出出手者與籃框。以人工出手者框為中心，寬高各放大兩倍後，23/25 的裁切範圍完全沒有涵蓋人工籃框標註框，25/25 都損失超過一半的標註框面積。
- 人工球框的中位尺寸約高 11、寬 10 像素。以信心至少 0.10、IoU 至少 0.50 配對，未微調的 YOLOv8n 在 32 個球框上命中 0 個。結論只限這個模型和樣本。
- 前一項即使用人工框也會發生，與偵測器能否找到出手者是兩個問題。這次只量矩形框的幾何覆蓋，尚未量裁切對分類準確率的影響。

---

## P20｜企業參訪：光紅建聖（EZconn Corporation）參訪交流
*講者 4｜章節：INDUSTRY VISIT｜預估 13 秒（43 中文字）*

**上台中文逐字講稿**　`[指右側光聖參訪合照]`
> 參訪光紅建聖時，我們請教模糊影像意見分歧該由誰決定；講者建議：人應先對判準達成共識，再交由 AI 套用。

**英文投影片畫面對照（Slide Content）**
- November 20, 2026
- AI at work
- We learned how EZconn uses AI in its offices and factories.
- Our question
- If reviewers disagree about a blurry frame, should AI decide?
- The speakers’ advice
- People should agree on the criteria before asking AI to apply them.
- Team photo  /  EZconn Corporation Q&A session

**中文答辯備忘（被追問時補充）**
- 2026 年 11 月 20 日參訪光紅建聖（光聖）。沈毓翔工程師介紹辦公室與工廠的 AI 應用，Fiona 分享製造業的職場經驗。照片取自當天交流。
- 組員曾對模糊影格有不同判斷，因此詢問何時可以交由 AI 處理。現場建議先讓人對可判與不可判的條件取得共識，再交由系統協助。這是討論摘要，沒有逐字引用。
- 我們將這項建議用於固定資料版本、允許人工標記不確定，以及先做小規模裁切檢查。各項結果都由團隊自行量測。
- 若追問參訪如何改變實作，可接第 21 頁。判讀表允許保留不確定，避免把無法辨認腳位的畫面硬歸到某一類。

---

## P21｜企業參訪落地：我們如何將光聖建議應用於本專題
*講者 4｜章節：INDUSTRY VISIT｜預估 23 秒（75 中文字）*

**上台中文逐字講稿**　`[指表格三項落地作法，自然點明單人盲評為第二棒執行]`
> 我們據此固定分組雜湊；由第二棒配合解析度實驗對 24 支訓練片做單人盲評，不確定從首次 50 幀的 3 支降到複看全影格的 1 支，但熟悉度與幀數都可能有幫助；並以裁切試點決定保留全畫面。

**英文投影片畫面對照（Slide Content）**
- The reviewer saw 50 frames first, then all frames. Familiarity and extra frames may both have helped.

| Lesson from the visit | What we did in our project |
| --- | --- |
| Keep data consistent | We fixed the source groups and checked file hashes before comparing models. |
| Allow uncertainty | One reviewer marked 3 of 24 clips unclear at 224 × 224 and 1 of 24 on a second pass at native size. |
| Run a small pilot | The crop study showed how often the rim disappeared. We kept the full frame. |


**中文答辯備忘（被追問時補充）**
- 同一位判讀者先看每支抽樣 50 幀的 224×224 版本，再看同一批 24 支訓練片的 240×320 原尺寸全部影格。兩次都可標記不確定。
- 不確定從 3 支降至 1 支，符合資料集類型標籤的片數從 17/24 增至 19/24。第二次同時改變解析度和可見幀數，又可能受觀看順序與熟悉度影響，無法把差異單獨歸給解析度。
- 只有一位判讀者，無法估計跨人一致性。這次檢查用於辨認容易混淆的情形，沒有據此更動驗證標籤。
- 單人階段先鎖定表格再對照資料集標籤。全組曾討論判準，實際獨立判讀仍只有一人。

---

## P22｜系統雛形：單片辨識與回播原型實測畫面（`Demo App v1.1.1` 與免安裝離線展示版）
*講者 4｜章節：SYSTEM PROTOTYPE｜預估 24 秒（75 中文字）*

**上台中文逐字講稿**　`[指左側真實系統操作截圖，再依序點右側三個數據]`
> 完整系統支援 1,547 支驗證片即時推論，現場則備有六支影片的免安裝離線展示版。如左案例兩單模都錯，融合將正確的中距離進球排第一（32.4%）、進球合計 64.0%，16 支平均每片 0.45 秒；專題二將加上片庫篩選。

**英文投影片畫面對照（Slide Content）**
- The prototype recognized a made mid-range shot
- The original system supports live inference (1,547 clips); our portable demo replays saved predictions for six selected clips.
- Left: Real native `1920×1080` screenshot of `Demo App v1.1.1` (`CLIP-0340 / Case 02`, `LIVE INFERENCE`, `Fusion 50:50`, `mp1 32.4%`, `P(Make) 64.0%`, `0.379 s (live)` on RTX 5070 Ti, `SHA verified · Init load: 1.97 s`, `Match (Correct)`, full 8-class probability bars).
- **32.4%** — A made mid-range shot ranked first among eight labels.
- **64.0%** — Sum of the probabilities for the four made-shot classes.
- **0.45 s per clip** — Average for 16 clips on an RTX 5070 Ti, excluding model loading.
- Can coaches find five missed threes faster with filters than by reviewing clips one at a time?

**中文答辯備忘（被追問時補充）**
- 畫面是 `Demo App v1.1.1` 的實際操作截圖。Case 02 對應匿名編號 `CLIP-0340`（原片 `mp1_v165_004917_x264.mp4`）。播放器顯示影格，Live Inference 讀取同一支片的 50 幀，以 FP32 執行 s24 的 Swin3D-T 與 R(2+1)D-18；Offline Demo 直接顯示封存預測。兩模式都嚴格限定 1,547 支預切驗證片，絕不接觸測試集。
- 現場可先選 Case 02，切換 Swin、CNN 與 Fusion 50:50，最後再按揭曉答案。截圖為已揭曉狀態故可見原檔名；切換模型頁籤沿用同一次推論結果，換片後自動隱藏答案。
- 數值來源：Swin 首選 `mp0`（49.3%），CNN 首選 `3p1`（54.5%），等權平均後正確的 `mp1` 以 32.4% 排第一；四個進球類別合計 64.0% 僅供參考（看過出手後畫面，不能解讀成出手前命中率）。這是刻意挑選的雙錯救回案例（s24 共同錯 181 支僅救回 2 支，詳見 B3）；若委員想看失敗例子，可現場切 Case 03（`v113` 中距離誤判為其他兩分）。
- 時間口徑區分：截圖內的 `0.379 s (live)` 是這一次單片實測時間，`1.97 s` 是服務首次載入雙模型權重時間；右側 `0.45 s per clip` 是 `v1.0` 工程驗收以 RTX 5070 Ti、FP32 逐支跑八類各兩支（共 16 支）的平均時間（不含載入權重）。此推論耗時無法直接代表教練找片能快多少。
- 現場示範安排：主報告只講截圖；若委員於 Q&A 要求現場操作，可用免安裝單檔版 `Basketball_Demo_Offline_v1_0.html`（4.84 MB，雙擊瀏覽器即播 6 支驗證片）示範選片、切換模型與揭曉真值（詳見文末 60 秒操作流程）。現有雛形尚無批次片庫篩選與整場切分，留待專題二。

---

## P23｜專題（二）研究計畫（2027 年 1–5 月）：擴充片庫篩選與驗收方法
*講者 4｜章節：CAPSTONE II RESEARCH PLAN｜預估 24 秒（84 中文字）*

**上台中文逐字講稿**　`[依序指 2027 年 1–5 月三階段交付與驗收]`
> 明年一到五月先保留新比賽並核對亂數：一二月驗證空間遮罩與中距離召回；三四月替現有雛形加上批次索引與八類篩選並逐筆核對；四五月報新場次檢索並與人工計時對照，解說與排序列為選配延伸。

**英文投影片畫面對照（Slide Content）**
- How we will build and test the clip library
- In January, we will reserve new games for evaluation and verify both models’ seed settings.
- Optional research covers video captions and ranking clips using coach feedback.

| When | Required deliverable | How we will check it |
| --- | --- | --- |
| Jan–Feb Spatial cues | Annotate shooters, rims and court lines. Compare full frames with and without masks. | Measure mask overlap with IoU. Compare eight-class loss and mid-range recall. |
| Mar–Apr Clip library | Add batch indexing and filters for shot type and outcome to the prototype. | Match clip IDs for all eight filters to saved predictions. Verify playback for each result. |
| Apr–May Final evaluation | Evaluate retrieval on new games. Time coaches using both search methods. | Report precision and recall by query. Compare time, errors and completion rates. |


**中文答辯備忘（被追問時補充）**
- 一月先以比賽為單位隔離未參與開發的新場次，建立清單與去重紀錄。核對兩個分支的資料、分類頭與全域亂數設定，特別處理 CNN s25 的偏差。模型、門檻與校準方式只用開發資料決定，鎖定後才在新場次評估。
- 一至二月交付出手者與籃框的輪廓標註、場線位置及空間資訊對照報告。人工輪廓用於評估預測遮罩 IoU。以相同切分、取幀與訓練設定比較全畫面和加預測遮罩的版本，記錄八類 CE 與中距離類型召回率。漏偵時保留全畫面，照常計分。
- 遮罩若無助於辨識，照樣提交對照結果，系統沿用全畫面。下一步不以模型一定要進步為前提。
- 三至四月把單片播放器擴充為可批次建立索引的片庫。以固定片單測試四種出手類型與進、未進的八種組合。回傳的 ID 集合和數量都要符合離線篩選結果，每一筆也要能回播正確片段。無結果應顯示零筆。
- 核對篩選功能時用已保存的預測作為依據。判斷模型是否找對時才用新場次的人工標籤，按查詢列出精確率與召回率，另列八類 CE、Macro-F1、校準前後的 Brier 與 ECE。已反覆使用的驗證集與早期接觸過的測試集均不算新場次。
- 同一位教練用兩種方式搜尋不同但片數與目標比例相近的片庫，平衡使用順序。兩組都有相同播放功能，只有工具組可以依預測篩選。計時與未完成處理見第 25 頁。
- 若有餘裕才加入視覺語言模型解說，逐句核對畫面。取得教練回饋後才比較情境式多臂賭徒和固定排序，以每分鐘有用片數評估。兩項皆不影響核心交付，整場定位不在本次範圍。

---

## P24｜團隊分工：誰負責每一項跨學期交付與驗收？
*講者 4｜章節：TEAM ROLES｜預估 20 秒（70 中文字）*

**上台中文逐字講稿**　`[指四人模組分工表]`
> 四人分工延續單片雛形擴充為片庫：三位組員分責新場次資料、遮罩與雙模型寫入索引、種子校準與評估，我負責加上篩選介面與計時實驗；第二棒統籌整合，全組共同驗收。

**英文投影片畫面對照（Slide Content）**
- The team will extend the single-clip prototype into a searchable library.
- Speaker 2 leads integration. All four members will verify the results from clip import to playback.

| Speaker | Module | Capstone I (completed) | Capstone II responsibility |
| --- | --- | --- | --- |
| Wen-Chieh Hsieh (Speaker 1 · P1–P6) | Data & ACA baseline | Audited 50 source groups, rebuilt ACA and tested filters | Set aside new games and check labels and duplicates |
| Yun-Kai Tsai (Speaker 2 · P7–P12) | Swin3D-T ablation studies | Fixed window indexing, tested attention and input sizes | Test masks in Swin and connect both models to the index |
| Chin-Yang Lo (Speaker 3 · P13–P18) | 3D CNN and fusion | Froze CNN running statistics, tested fusion and calibration | Check seeds, calibrate scores and evaluate new games |
| Yen-Wei Hu (Speaker 4 · P19–P27) | Tracking and replay | Checked player crops and tested the single-clip demo | Add filters and run timed searches with coaches |


**中文答辯備忘（被追問時補充）**
- 四位報告者依序為第一棒謝文傑、第二棒蔡勻凱、第三棒羅錦陽、第四棒胡彥緯，口試棒次對應技術責任。第一棒一月交新比賽清單與去重紀錄，二月與第二棒協作標註出手者、籃框及場線。四月準備兩組難度相近的計時片庫和人工判讀答案。
- 第二棒已完成 Swin 視窗索引修正、損失拆解與輸入尺寸對照。專題二負責遮罩對照及系統整合，將現有單片雙模型輸出寫入批次索引，訂定片段 ID、類別順序和機率欄位。交付整合模組、固定測試片單和對照報告。
- 第三棒先核對種子，再用開發資料校準分數。鎖定設定後，依新比賽分別報告模型表現、檢索精確率與召回率，另附校準誤差及推論成本。
- 第四棒負責說明人物追蹤與裁切稽核、未進球檢索分析及單片雛形驗收。單片推論與回放為團隊成果。專題二再加搜尋介面及操作紀錄，三至四月與第二棒逐項核對篩選結果，五月執行配對計時。
- 四人一起驗收從匯入預切片到回播的完整流程及重現步驟。若教練招募不足，只能將其他使用者的試用列為可用性初測，不能宣稱教練已有實際效益。

---

## P25｜結論與五月預期交付成果及效益判準
*講者 4｜章節：CONCLUSIONS AND DELIVERABLES｜預估 22 秒（74 中文字）*

**上台中文逐字講稿**　`[指三張卡片與底部效益判準]`
> 總結專題一，我們找回 91% 至 96% 的三分未進、精確率約八成八，並完成可回播比較雙模型的單片雛形；五月將在新場次測試篩選，必須錯誤不增、完成率不降且更快找齊五支正確片，才算省時。

**英文投影片畫面對照（Slide Content）**
- What we can do now and what we’ll test by May
- Missed threes: Of 356 missed threes in the validation set, s24 found 343 and s25 found 324. (`Recall 91.0–96.3%` / `Precision 87.1–88.4%`)
- Eight-class results: Both pairs met the Dual-Swin criteria. Only s24 beat Dual-CNN on all three metrics. (`Accuracy: s24 84.36% / s25 79.38%`)
- Working prototype: Users can replay a clip and compare each model’s scores with the 50:50 average. (`By May, we’ll test filters on clips from new games.`)
- We will count a time saving only if coaches find five correct clips faster, with no increase in errors or drop in completion rate.

**中文答辯備忘（被追問時補充）**
- 開場問題用 1,547 支驗證片的封存預測回答。這是選模後離線分析。P22 的單片介面已能回播與比較模型，還沒有提供這批查詢。
- 在 1,547 支預切驗證片中，篩出最高機率標籤為 3p0 的片段。真正三分未進共 356 支，混合 s24 找回 343 支、誤報 45 支、漏掉 13 支。s25 找回 324 支、誤報 48 支、漏掉 32 支。
- 召回率用 356 作分母，分別為 96.3% 和 91.0%。精確率用各自回傳的 388 與 372 支作分母，分別為 88.4% 和 87.1%。這是選模後的檢索分析。
- 兩組混合都通過 Dual-Swin 門檻，只有 s24 在八類 CE、準確率和 Macro-F1 都勝過 Dual-CNN。單看三分未進，Dual-CNN 的召回率達 96.91%，精確率為 86.25%。
- 八類比較的門檻是相對 Dual-Swin 降低 CE 且 Macro-F1 不退。s25 的準確率持平、校準誤差較高，CNN s25 的全域亂數也有偏差。融合仍是候選，必須把目前 1,547 支驗證片的結果和未來新場次的評估分開。
- 五月預計交付可搜尋的預切片庫、遮罩對照報告、新場次評估與使用者計時報告。驗收包含能否重現評估流程。若工具沒有讓使用者更快找到片段，須如實報告結果和限制。
- 計時從看到任務並開始查找算起，到第五支經核對正確且不重複的片段為止。兩種方法使用同一時限，超時列未完成。先用開發片庫試做，再固定時限和記錄規則。對照採相同播放功能，人工組沒有模型篩選，工具組提供篩選。
- 時效判準為兩種方式均完成者的配對時間差中位數小於零（工具減人工），同時全部任務的平均誤選數不增加、完成率不下降。另列未完成數，無足夠完成配對時不下結論。模型批次建索引所需時間另列。此為描述性判準，不能直接推論教學成效。
- 若委員追問為何不直接選 Dual-CNN，該組在本次事後檢索找回 345 支三分未進、誤報 55 支。混合 s24 少找回 2 支，少誤報 10 支。搜尋工作能否因此變快仍待驗證。

---

## P26｜參考文獻與資料來源（References）
*講者 4｜章節：REFERENCES｜預估 5 秒（17 中文字）*

**上台中文逐字講稿**　`[簡短示意文獻頁]`
> 以上是本專題的主要資料集與參考文獻。

**英文投影片畫面對照（Slide Content）**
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

**中文答辯備忘（被追問時補充）**
- 資料與標籤來自 Basketball-51 [1]。ACA-Net [2]、Video Swin [3]、R(2+1)D [4] 和 C3D [10] 提供模型設計背景，Kinetics-400 [5] 是預訓練資料來源。
- 標籤平滑見 [6]，CLAHE 見 [7]，偵測與追蹤見 [8]、[9]。本組的前處理組合、分組驗證分數與人工框結果另列在各頁資料來源，不能當成原論文報告的結果。
- 這頁只交代主要文獻。若被問及方法來源，請指出第 4 頁對應的技術與本組實測範圍。

---

## P27｜結尾致謝與專案展示倉（Thank You）
*講者 4｜章節：Thank you｜預估 8 秒（26 中文字）*

**上台中文逐字講稿**　`[指向專案 QR Code 並鞠躬致謝]`
> 右下角為專案展示倉，感謝各位委員與老師聆聽，歡迎提問指教！

**英文投影片畫面對照（Slide Content）**
- Thank you
- Questions and discussion
- Project repository
- github.com/tsai-y/basketball-shot-fusion-3d
- **答辯備用頁快速跳轉索引（放映時輸入頁碼＋`Enter`）**：`28` → **B1**（八套系統總表）、`29` → **B2**（工程檢核與雙架構種子）、`30` → **B3**（`v165` 雙錯救回實例）、`31` → **B4**（輸入尺寸與標籤平滑 `s24`）、`32` → **B5**（訓練集人工與偵測稽核）、`33` → **B6**（四類未進球檢索與三大貢獻）。

**中文答辯備忘（被追問時補充）**
- 若問單模與融合的完整分數，請看 B1。全域種子、Swin 索引與 CNN 批次統計見 B2。兩個模型都判錯卻能救回的實例見 B3。
- 尺寸和平滑的比較見 B4，盲評及人工框的分母見 B5，四類未進球檢索與研究貢獻見 B6。若追問評估公式，八類與類型拆解見第 9 頁，進球機率與校準見第 15 頁。
- 正文到此結束。附錄依委員問題跳轉，未列入十分鐘配時。

---

# Q&A 備用投影片（B1–B6，第 28–33 頁，不納入 10 分鐘主講）

## B1（第 28 頁）｜八套系統於相同 1,547 支驗證集完整比較
*章節：BACKUP B1｜Q&A 備用頁（按 `28` ＋ `Enter` 直達）*

**Q&A 跳頁口頭應答稿**
> 這張 B1 列出全部八套系統在相同 1,547 支驗證片的完整指標：s24 異質融合在八類準確率與 CE 居冠，事後補算的 Dual-CNN 居次；若單看進球準確率則是單模 CNN s24 最高（94.89%）。

**英文投影片畫面對照（Slide Content）**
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


**中文答辯備忘（被追問時補充）**
- 三項 CE 依序為八類聯合標籤、四類投籃類型，以及給定真實類型的進球結果，各自四捨五入。mp 欄是 214 支中距離中類型判對的支數，Binary 欄讀取八類最高機率標籤的進球結果。
- 事前對照是 Dual-Swin。事後補算的 Dual-CNN 答對 1,288/1,547 支，混合 s24 比它多答對 17 支，混合 s25 少答對 60 支。每一對模型都沿用已選定的權重，逐類等權平均機率。
- 星號涵蓋 CNN s25、混合 s25 和 Dual-CNN。兩種架構的全域 CPU 種子在 s25 都仍為 20261024，CUDA 記錄為 20264025。資料和分類頭仍按次配對，Swin 沿用原規格，CNN s25 偏離計畫，影響未知。
- 另做每次留一來源組的配重分析，兩組混合 CE 為 0.5459 和 0.6176。這只檢查融合權重，沒有重新訓練整套模型，也沒有提供獨立的新比賽結果。

---

## B2（第 29 頁）｜兩次訓練之工程檢核與雙架構亂數種子紀錄
*章節：BACKUP B2｜Q&A 備用頁（按 `29` ＋ `Enter` 直達）*

**Q&A 跳頁口頭應答稿**
> B2 列出工程檢核：CNN 37 層共 111 個 BatchNorm 緩衝張量完訓後逐位元不變；Swin 在 120×160 的 8×4×5 縮小視窗共 25,600 個索引中有 24,980 筆錯位，我們改依實際三維座標選取行列，並驗證完整 8×7×7 視窗輸出與梯度完全等價。亂數方面，兩架構資料與分類頭種子皆按次配對，但全域 CPU 種子固定 20261024、CUDA 跟隨分類頭種子，與 CNN s25 原計畫衝突，需受控重跑才能量測影響。

**英文投影片畫面對照（Slide Content）**
- Frozen CNN statistics
- All 111 buffers in the 37 CNN BatchNorm layers matched the pretrained values. The scale and bias remained trainable.
- Seeds in both model families
- Both models used CPU seed 20261024 in both runs. CUDA used 20264024 for s24 and 20264025 for s25. The impact of the CNN s25 mismatch is unknown.
- Swin window indexing
- For the 8 × 4 × 5 window, all 25,600 entries matched the coordinate check after we fixed 24,980 mismatches.

**中文答辯備忘（被追問時補充）**
- 原始紀錄顯示，Swin 與 CNN 的 Python、NumPy、Torch CPU 全域種子在 s24 和 s25 都是 20261024。兩個架構的 CUDA 種子在 s24 記為 20264024，s25 記為 20264025，與各次分類頭種子相同。
- 兩種架構的資料順序、時間抽樣、空間增強和分類頭種子都按次配對。Swin 沿用既有規格，星號標記偏離全域種子計畫的 CNN s25 及含它的組合。影響未知，不能把 CNN 三分進球召回從 156/173 降至 87/173 直接歸因於此。
- Swin 的 8×4×5 縮小視窗若直接截取原索引矩陣，會有 24,980/25,600 個位置不符。我們改用實際座標取行列，完整 8×7×7 視窗的輸出與梯度仍相同。
- CNN 的 37 層 BatchNorm 各有移動平均、變異數與批次計數。最佳與最後一輪模型的 111 個緩衝張量都與預訓練值一致，縮放與平移參數仍可訓練。
- 第二棒補充。8×4×5 有 160 個位置，兩兩對應共有 160² 個索引。24,980 是位置配對錯位數，與分類答錯的影片數無關。修正只改縮小視窗的取值方式。

---

## B3（第 30 頁）｜融合如何救回一支中距離進球（`mp1_v165_004917`）
*章節：BACKUP B3｜Q&A 備用頁（按 `30` ＋ `Enter` 直達）*

**Q&A 跳頁口頭應答稿**
> 以 s24 的 mp1_v165_004917（與第 22 頁同一支驗證片）為例：Swin 首選中距離未進（49.3%），CNN 首選三分進球（54.5%），但兩者都把正確答案「中距離進球」排在第二（39.0% 與 25.7%），等權平均後即以 32.4% 勝出；四個進球類相加為 64.0%。這類雙錯救回在 s24 的 181 支共同錯誤中僅出現 2 支。

**英文投影片畫面對照（Slide Content）**
- Class probabilities for three of the eight labels
- Validation clip from v165, s24
- Fusion corrected 2 of 181 clips that both models got wrong.
- Made mid-range led at 32.4%. All makes totaled 64.0%.

**中文答辯備忘（被追問時補充）**
- 以 s24 的 mp1_v165_004917 為例，Swin 首選中距離未進，CNN 首選三分進球。兩者給正確類別中距離進球的機率分別約 39.0% 和 25.7%。
- 兩個首選不同，平均後分別降到 25.9% 和 28.1%。中距離進球以 32.4% 成為最高類別。圖只列出八類中的三類，四個進球類別加總則是 64.0%。
- 這是事後挑出的少見案例。s24 兩個模型都錯的 181 支中，只救回 2 支。分數可以說明排序如何改變，無法推斷模型注視哪個區域。
- 第 22 頁使用同一支影片說明輸出。混合機率先對兩分支各做 softmax 再平均，圖表只取前三類，總和無須等於 100%。

---

## B4（第 31 頁）｜Swin 於不同輸入尺寸與標籤平滑下之表現（`s24`）
*章節：BACKUP B4｜Q&A 備用頁（按 `31` ＋ `Enter` 直達）*

**Q&A 跳頁口頭應答稿**
> B4 單獨列出 Swin s24 的尺寸與標籤平滑組合：0.05 平滑在 224 乘 224 將準確率由 71.17% 提升至 76.92%，但在 120 乘 160 略降；原生 240 乘 320 沿用平滑達到 79.31%，未另外訓練關閉平滑的版本。

**英文投影片畫面對照（Slide Content）**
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


**中文答辯備忘（被追問時補充）**
- 這張只列 Swin s24，第 12 頁則是兩次平均。120×160 開啟 0.05 平滑後，準確率從 71.49% 降到 70.07%。224×224 則從 71.17% 提升到 76.92%。
- 同樣採用平滑時，原尺寸整體準確率升至 79.31%，但中距離類型判對數從 112 降至 92。沒有原尺寸關閉平滑的對照，無法單獨估計其效果。
- 最終使用 FP32 與 Adam，學習率 0.0001，無權重衰減或學習率排程。每次送入一支片，累積 16 支更新一次，最後一批 8 支，每輪共更新 450 次。驗證和選模都用未平滑 CE。

---

## B5（第 32 頁）｜訓練集人工盲評與偵測裁切稽核總覽
*章節：BACKUP B5｜Q&A 備用頁（按 `32` ＋ `Enter` 直達）*

**Q&A 跳頁口頭應答稿**
> B5 彙整訓練集四項稽核的分母與邊界：24 支單人盲評由第二棒執行，第二次看原尺寸全部影格多對 2 支，但受熟悉度與幀數影響；32 支追蹤僅量框出現率（61/4,909 幀）；64 幀人工標註中預訓練 YOLO 對 32 顆球命中 0 顆；25 張共現畫面放大兩倍裁切有 23 張完全切掉籃框框體。

**英文投影片畫面對照（Slide Content）**
- We used these checks to decide what to keep in the frame. We changed no validation labels.

| Sample | Observation | Limit |
| --- | --- | --- |
| 24 clips, one reviewer | Labels matched on 17/24 clips at 224 × 224 and 19/24 at native size. | The reviewer saw 50 frames first, then all frames. |
| 32 clips, 4,909 frames | YOLOv8n [8] found a ball box in 61 frames (conf. ≥ 0.25). Our cut rule reset ByteTrack [9] 46 times. | Frame coverage cannot establish recall. |
| 64 frames, 16 clips | The detector matched none of the 32 labeled balls. | One detector on a small sample. |
| 25 shooter and rim pairs | A doubled crop lost the whole rim box in 23 of 25 frames. | All 25 lost over half the rim box area. |


**中文答辯備忘（被追問時補充）**
- 同一位判讀者先看 24 支訓練片各抽 50 幀的 224×224 版本，再看原尺寸 240×320 的全部影格。含不確定在內，符合標籤由 17/24 增至 19/24。尺寸、幀數、觀看順序與熟悉度都可能影響判讀。
- 首次判讀時，腳位與場線都可見的 14 支 2p 或 mp 中，仍有 3 支互相混淆。沒有第二位獨立判讀者，無法估計跨人一致性或據此裁定錯標。
- 另取 32 支共 4,909 幀，信心至少 0.25 時有 61 幀出現球框，這是框出現率。切鏡規則重設 ByteTrack 共 46 次。只有另做人工標註的 64 幀可檢查球框是否配對成功，32 個人工球框皆未命中。
- 在 25 幀出手者與籃框同時可標註的畫面中，人工出手者框寬高各放大兩倍後，23 幀完全切掉籃框標註框，全部 25 幀都損失超過一半框面積。這只量到幾何覆蓋。

---

## B6（第 33 頁）｜四類未進球檢索表現與專題（一）三大貢獻
*章節：BACKUP B6｜Q&A 備用頁（按 `33` ＋ `Enter` 直達）*

**Q&A 跳頁口頭應答稿**
> B6 列出選模後對全部 740 支未進球的四類檢索結果：三分未進召回率最高（96.3% 與 91.0%），罰球未進為 84.4% 與 70.0%，其他兩分未進為 75.4% 與 69.6%，中距離未進最低（僅 53.7% 與 54.5%）。右欄同時整理本組專題一的三項核心工作。

**英文投影片畫面對照（Slide Content）**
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


**中文答辯備忘（被追問時補充）**
- 搜尋範圍是全部 1,547 支預切驗證片，其中未進球共 740 支。固定八類預測後才分四類計算。精確率以回傳片數為分母，召回率以該類真實片數為分母。
- 三分未進召回率為 96.3% 和 91.0%。中距離未進共 123 支，兩組只找到 66 和 67 支，召回率為 53.7% 和 54.5%。第 18 頁的 214 支另包含中距離進球。
- 罰球未進共 90 支，兩組找到 76 和 63 支。其他兩分未進共 171 支，找到 129 和 119 支。不同類型的漏報程度差很多，不能用三分球代表全部回放。
- 研究貢獻包括來源分組與去重、在固定條件下比較完整系統，以及定位錯誤來源。具體例子有 v113 的中距離混淆、人工裁切遺失籃框與 Swin 縮小視窗索引修正。等權平均本身是既有方法。
- 離線篩選用已保存的所有驗證預測，沒有開發整場比賽搜尋器。教練回看介面仍需用計時任務驗證。

---

# Q&A 現場實機操作備案（60 秒流程｜Portable Demo v1.0 免安裝單檔版）

> **使用時機**：主報告（10 分鐘內）只講 P22 截圖；若委員在 Q&A 追問「可以現場操作看看嗎？」，立刻切換至預先在學校電腦開啟的單檔 [`Basketball_Demo_Offline_v1_0.html`](portable_demo_v1/Basketball_Demo_Offline_v1_0.html)（**免網路、免 Python、免 GPU**，內嵌 6 支真實封存驗證片與完整精度 s24 預測）。

| 步驟（時間） | 操作動作 | 中文口頭說明要點 |
| :---: | :--- | :--- |
| **1（0–10 秒）** | 預設畫面 **Case 01**（`CLIP-1249`），按 **Play** | 「這是免安裝離線展示版，直接重現封存預測、不冒充現場跑 GPU。預設為匿名的 Case 01，系統正確辨識為三分未進（`3p0`，94.1%），對應我們開場想找的類型。」 |
| **2（10–30 秒）** | 點 **Case 02**（`CLIP-0340`）→ 依序點 `Swin3D-T`、`R(2+1)D-18`、`Fusion 50:50` → 按 **Reveal Ground Truth** | 「這支就是簡報 P22 與 B3 的案例。切模型頁籤時影片不會重載：Swin 判中距離未進（49.3%）、CNN 判三分進球（54.5%），但 50:50 平均後正確的中距離進球（`mp1`）以 32.4% 排第一、總進球機率 64.0%；點揭曉答案確認 Match。」 |
| **3（30–45 秒）** | 點 **Case 03**（`CLIP-1105`）→ 按 **Reveal Ground Truth** | 「我們也誠實保留失敗案例：這支來自 `v113` 群組，真值是中距離未進（`mp0`），但融合高信心誤判成其他兩分未進（`2p0`，90.7%），呼應第 18 頁分析。」 |
| **4（45–60 秒）** | 視追問點 **Case 04**（`CLIP-0746`）切 `R(2+1)D-18` 或按 **Reset Demo** | 「最後若看 Case 04 的 CNN 單模，八類最高是 `3p0`（47.3%，未進），但四類進球合計 `P(Make)` 為 50.5%，介面固定以八類 argmax 為主判定並加註提醒，不擅自用 0.5 覆寫。目前實機完整版可於 RTX 5070 Ti 即時推論 1,547 支驗證片（平均 0.45 秒／片），批次搜尋介面保留至專題二。」 |

---
