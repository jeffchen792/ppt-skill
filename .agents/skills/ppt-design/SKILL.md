---
name: ppt-design
description: >-
  Create, redesign or review PowerPoint and HTML presentations. Use for art
  direction, visual tension and comparing layout variants (美術指導、視覺張力、選稿),
  scientific charts, Japanese magazine layouts (日雜、住宅、City Boy), typography,
  image-based OKLCH palettes, painting-inspired colour, gradients and Liquid Glass.
  Also use for visual preference selection, posters, flyers and custom title lettering
  (設計語彙、海報、DM、客製化標題字、手繪刊頭).
---

# PPT Design｜簡報設計

讓聽眾看懂這一頁要說的事，讓講者能據此說下去。先判斷任務範圍，按需要讀下方指南。

- **設計選樣、海報或 DM**，讀[設計語彙](references/visual-vocabulary.md)，依實際媒介驗收，免走簡報產檔步驟。
- **只問配色、構圖或評稿**，直接處理該問題。沒有渲染圖時，說明哪些判斷仍待看稿。
- **只改文案或數值**，沿用已核准的風格與母片，檢查受影響的圖文及跨頁對照。
- **製作或改版整份簡報**，依下列三步進行。遵守使用者指定的內容、品牌、格式與交付方式。

## 1. 讀素材，先定一頁藍圖

先決定交付尺寸。沿用現有簡報或使用者指定的比例。全新投影稿無指定時可用 16:9，也可依用途選 4:3、正方形、直式或自訂尺寸。

直接讀原始 PDF、CSV、圖片或舊簡報。專案的 使用者提供的原始素材保持唯讀，路徑以專案根目錄為準。
改版前先盤點並完整保留 `ppt/media/*`、實驗與模擬圖片、既有曲線色碼。處理母片、隱藏頁、公式或跨軟體問題時讀[舊檔與 Keynote 相容性](references/legacy-pptx.md)。

先寫精簡藍圖，再寫產檔程式。藍圖供製作使用，不另加到觀眾看到的簡報。

- 全篇定一個母色系，寫下底色冷暖、主色來源、配對關係和對照組的共同基準。
- 新專題用一句話定美術方向。說明觀眾第一眼看什麼、第二眼找什麼、哪些證據必須入鏡。
- 逐頁列結論或照片觀察、口說錨點、翻頁時的新資訊，以及要分流到講稿或附錄的內容。

### 內容取捨

- 研究與決策頁用判斷、取捨或有答案的提問作標題。把「Results」「實驗結果分析」這類純名詞改成「AX-2 隔熱效率達 86%，但伴隨 18% 厚度增加」（虛構範例）這類可查證的結論。
- 可依 SCQA 從預期、瓶頸、物理或工程成因推進到解法與代價。避免時間流水帳及「顯著提升」「全面優化」「賦能」「多維度解析」「展現卓越潛力」等空話，交代假設與限制。
- 照片頁用畫面能回答的問題，圖說補充關係、用途或差異。先定取景和閱讀順序，再從照片取色。
- 每頁口說錨點以 3–5 點為上限。刪重述與裝飾性英文眉標、橫幅、口號和無關大數字，保留必要引用。封面省略頁碼，長篇按需設章節頁。
- 不靠縮字塞內容。保留原始數據、單位、比例尺、RMSE、R²、誤差定義（SD 或 SEM）、參考態及必要註解。

## 2. 依內容設計，按需讀模組

新設計先讀[使用者設計偏好](references/design-preferences.md)，未勾選的項目不推定喜惡。
先用現有字體、字重、留白、對齊與裁切建立順序。第一版預設不用裝飾線、外框、陰影或光暈。
線條用來分辨資料或關係，陰影只處理難辨的重疊層次。拿掉後同樣清楚，就採用較簡潔的版本。

### 選擇設計指南

同一任務只讀相關條目。若已能從素材和既有規格做決定，無須依序讀完整張表。

| 當前要做的判斷 | 讀取指南 |
| --- | --- |
| 新專題定調、視覺張力、比較多稿 | [美術指導與選稿](references/art-direction.md) |
| 字體、對齊、圖文比例、表格、圓角、視覺標竿 | [版面與字體](references/layout.md) |
| 封面造字、刊頭、海報手繪字、同圖試字 | [客製化標題字](references/custom-lettering.md) |
| 日雜、住宅、City Boy、品牌型錄、照片敘事與翻頁 | [日雜編輯設計](references/editorial-design.md) |
| 主色推導、OKLCH 配對、底色、對比門檻或引擎 API | [配色引擎](references/palette-engine.md) |
| 從畫家、照片、雜誌或「質感」要求找配色依據 | [參考圖與取色案例](references/color-study.md) |
| 歷史來源、受歡迎程度或評分能否推論到受眾 | [研究證據與限制](references/palette-evidence.md) |
| 主題偏暗、大面積亮色、漸層與顆粒底圖 | [鋪色與漸層](references/gradients.md) |
| Liquid Glass、毛玻璃、折射或照片上浮動標記 | [玻璃效果](references/liquid-glass.md) |

主角不清楚時，先試放大、非對稱或跨欄，保住對齊線和必要證據。對等比較維持共同尺度。
關鍵頁有幾種合理方向時，固定內容，先渲染代表頁再選稿。淘汰失真、缺證據或不可讀的稿，再比較資訊傳達、視覺重心、配色和全篇一致性。效果相當時選簡潔易改的一版。

### 配色與跨 Skill 優先序

先分底色、閱讀墨色、結構主色和焦點色，再依題材選色相關係。從素材或指定色推導，沒有線索時才用六種基準。依情境選 `mineral`、`crisp`、`vivid` 或 `pastel`，拿不準就用[同版比較](../../../labs/moods.html)選稿。新稿用 `fills_by_role` 成對取底色和字色，純裝飾色不排文字。按[角色與對比檢查](references/palette-engine.md#交付檢查)驗證。

1. 既有論文圖與固定材料色碼優先。全篇圖表、表格、標註的同一組保持同色同側，雙主角都要可辨，僅基準組退為中性灰虛線。
2. 白底實驗圖占頁面至少 30% 時用 `pure`、`washi` 或 `paper` 淺底，暗底只留給封面或過場。
3. 獨立科學圖交給 [data-visualization](../data-visualization/SKILL.md)，獨立 SVG 或 Draw.io 框圖交給 [diagram-design](../diagram-design/SKILL.md)。嵌入 PowerPoint 的框圖優先用原生形狀與連接箭頭。

### 製作

- **PowerPoint** 依[原生製作與工具指令](references/powerpoint.md)使用版面引擎及可編輯物件。中文在 `a:ea` 明確指定交付環境有的字體，講稿預設存為 `<deck>.notes.md`。
- **HTML** 保留文字與控制項的可操作性。動態或折射效果要有靜態後備，另測窄螢幕、縮放、鍵盤與減少動態設定。

## 3. 驗證實際交付物

交付前依[驗證與視覺審查](references/validation.md)選擇對應格式的檢查。選稿不能取代定稿驗證。

- 縮至四分之一看重心，灰階看層級，回全尺寸檢查中文孤字、標點、標籤與證據。跨頁核對構圖節奏、尺度、顏色和位置。
- 看最終合成底色。投影正文對比至少 7∶1，次要字與主色至少 4.5∶1。照片、玻璃和漸層要在實際放字區重測。
- 交付 PPTX 必跑 `scripts/validate_pptx.py` 至 `[PASS]`、逐項檢視警告，用手邊的簡報工具或既有 PDF 逐頁出圖並目視，完成一次全新零歷史獨立視覺審查。修正後重驗。
- 交付時說明已完成的驗證與尚未確認的限制。
