# OKLCH 配色引擎

從題目、使用場地和已選定的素材推導一個母色系。[配色設定](../../../../config/themes.json) 的 `pairing_grammar` 記錄設計目標。維護預設值時同步核對 [Python](../../../../scripts/palette_engine.py) 與 [HTML 共用核心](../../../../scripts/palette_core.js)。

## 四個功能槽位

1. **`Canvas` 底色場域（75–85%）**。決定明暗與冷暖空氣感（`pure` 純白退場／`paper` 暖紙人文／`washi` 冷和紙與冰霧／`dark` 暗場深墨）。`bg` 與次級襯塊 `surface_tint` 明度差極小（$\Delta L \approx 3\text{–}5\%$），深底的次級襯塊用 `surface_elevated`，與主底的明度差可較大。
2. **`Ink` 閱讀墨色（10–15%）**。正文 `text_primary` 與次要灰墨 `text_secondary`，帶微弱底色同向色溫（如冷松煙、深焙咖啡），不必死黑 `#000000`。
3. **`Primary` 結構主色（5–10%）**。用於標題、數據線或重點框，隨底色校準明度。大面積主題色另從原色或 `theme["fills_by_role"]` 取用。
4. **`Accent` 唯一焦點（2–5%）**。全頁只點亮**一個**最想讓人第一眼看到的例外、轉折或頁碼錨點。

可從底色 80%、文字 10%、主色 7%、焦點 3% 試起，再依圖文密度調整。這些比例是視覺權重的起點。照片已有強烈焦點時，版面可省去額外的強調色。

有照片或畫作時先確定[要保留的明暗關係、焦點和留白](color-study.md#從參考圖到版面)。封面可用 `palette_engine.py --from-image <photo>`。如需大面積亮色，固定照片和色相，比較粉彩、明亮與指定原色，再配文字。見[鋪色與漸層](gradients.md)。

## 四種配對關係

| 配對參數 (`relation`) | OKLCH 角度關係 | 適用敘事與典型視覺組合 |
| --- | --- | --- |
| **`complement`**（冷暖互補／準互補） | $\Delta H \approx 150^\circ\text{–}180^\circ$ | **單一結論＋明確例外對比**，例如 `群青／鈷藍 255° ↔ 暖赭金 75°`、`汝窯天青 202° ↔ 朱砂印 28°`、`苔綠 132° ↔ 桑紫 312°`。 |
| **`adjacent`**（鄰近色溫微差） | $\Delta H \approx \pm 35^\circ\text{–}55^\circ$ | **建築、材質與空間連貫感**，同象限靠冷暖微差與彩度高低分層（如和室襖門：`冷白和紙底 ＋ 鶯茶黃綠 94° × 陽光飴色木 48°`）。 |
| **`split_triad`**（分裂互補／三角） | $+150^\circ / +210^\circ$ | **雙主角對決＋基準／三機制並列**，三個類別都需清晰辨識度（如 `松青 205° × 珊瑚紅 355° × 琥珀 55°`）。 |
| **`tonal_signal`**（同色低彩＋單一信號） | 主結構近無彩＋1 信號色 | **硬派工程、系統拆解或單色工藝**，主結構鎖極低彩炭灰或同色深淺，僅留 3% 信號橘／朱紅／冰青定錨。 |

照片或使用者指定的焦點色會保留其色相，角度可偏離表中的預設。圖表若有多個類別，同時使用線型、點形或直標區分。

## 配色模式怎麼選

先決定色相關係，再選要保留多少明度與彩度。用[四種模式比較](../../../../labs/moods.html)固定文案與構圖，檢查第一眼落在商品、數字還是裝飾。面積比例可以隨內容調整。

| 模式 | 適合的判斷 | 先試的做法 |
| --- | --- | --- |
| `mineral` 礦物低彩 | 材質、光影和照片需要被先看見 | 降低大色塊的彩度，留住布料、木紋與紙色的差異 |
| `crisp` 清晰對比 | 圖表或資訊層級需要快速分辨 | 保留清楚的主色和墨色，讓背景安靜 |
| `vivid` 鮮明高彩 | 活動、運動或商品有強烈識別色 | 讓亮黃綠留在圖形，另算文字色。分裂互補的第三色只作低彩襯色 |
| `pastel` 柔和粉彩 | 希望明亮、輕盈，或要並列不同色相 | 用不同色相的淺色塊分區，內文用深墨，避免白字融進粉底 |

### 深豔配色

選 `ground="dark"` 與 `mood="vivid"`，給一個起始色並選色相關係。想要深色本身帶彩度時，取 `fills_by_role["primary"]["deep"]` 的 `fill` 作深底，搭配同組 `ink`。用 `colors.accent_display` 試主數字或短標。這個焦點原先是對預設底色校準的，換成深色實底後要用 `contrast_ratio` 重算，正文以 7∶1、焦點以 4.5∶1 為目標。若要留更多閱讀空間，讓小字回到 `ink`，只在結論上用鮮亮搭配色。

[深豔配色示範 PDF](../../../../examples/deep-palettes/Deep-Palettes.pdf)用深紫配黃綠、酒紅配青綠、鈷藍配琥珀，示範標題、進度和商業數字。逐頁附起始色、實底與焦點色碼。

### 角色與可讀性

- `colors.text_primary` 用於正文。主、輔、焦點三色另有 `*_ink`（次要文字或線條 ≥4.5∶1）、`*_display`（粗體大標）與 `*_decor`（不傳達關鍵資訊的圖形）。裝飾色沒有文字對比保證。
- `fills_by_role[角色][明度]` 有 `primary`、`secondary`、`accent` 三列，每列為 `mist / pastel / sun / mid / deep`。一起取 `fill`、`ink` 和 `contrast`。黑白候選字皆不足 7∶1 時，將底色往兩側搜尋，選擇明度改變較小的可行組合。舊版 `fills` 與 `colors.secondary` 保留給舊程式。
- 指定 HEX 是推導起點。若品牌色必須逐碼保留，直接用原色做圖形，再檢查放字區。指定底色優先。CLI 用 `--ground auto` 時，無照片的高彩版從白底開始，其餘從暖紙開始。
- 照片預設 `mood="auto"`。先分離極亮或極暗的低彩背景。中性底超過 65% 且前景至少一成彩度高於 0.16 時，試高彩。其餘圖中，前景明度中位數大於 0.62 且彩度中位數小於 0.10 時，試粉彩。這些是起點，可手選覆蓋。瀏覽器與 Python 重採樣略有差異，臨界影像可能得到不同建議。

## 三項檢查

1. **彩度不對稱（Chroma Asymmetry）**。嚴禁兩個高飽和色大面積對撞。淺色 `Canvas` 極低彩（$C \le 0.015$），深色約 $C=0.022$。預設採 **`mood="mineral"`（礦物／畫家低彩）** 壓穩 `Primary`（$C \approx 0.055\text{–}0.088$），僅最小面積 `Accent` 拉高彩度（$C \approx 0.11\text{–}0.13$）。其他模式按上表調整。
2. **檢查字與底，再檢查線與線**。推導器對主背景、一般卡片、次級底與襯塊校準正文 ≥7∶1、次要字與主色及焦點 ≥4.5∶1。重點卡片使用自己的前景色。圖表序列和基準線在 bg 與 surface 分別檢查 ≥4.5∶1 與 ≥3∶1。照片、漸層和玻璃要另驗最終合成。兩條線都清楚仍可能彼此難分，灰階下補上點形、線型和終值直標。
3. **底色色溫定錨（Undertone Coherence）**。有真實材質或空間照片時，優先用 `derive_from_image()` 從主視覺自動判斷冷和紙 `washi` 或暖紙 `paper` 底色並抽取主／焦點色相，避免照片與色塊色溫打架。

## 呼叫引擎

從專案根目錄執行下列指令，將 `cover_photo.jpg` 換成實際圖片路徑，或在使用 `scripts/` 模組的建構腳本中呼叫 Python 函式。回傳的 theme 可直接交給 `pptx_helpers.py`。

```bash
.venv/bin/python scripts/palette_engine.py --ground washi --relation adjacent --hue 94 --accent-hue 48
.venv/bin/python scripts/palette_engine.py --from-image cover_photo.jpg
```

```python
from palette_engine import derive_palette, derive_from_image, resolve_theme

# 1) 依色相與配對邏輯即時推導（例：冷和紙底 + 鶯茶黃綠 x 飴色木 鄰近色溫微差）
theme = derive_palette("uguisu", accent_hue=48, relation="adjacent", ground="washi", mood="mineral")

# 2) 直接從封面主視覺或實景照片自動抽取 OKLCH 配對並校準 WCAG >= 7:1
photo_theme = derive_from_image("cover_photo.jpg")
```

`derive_palette()` 的 `ground` 選純白、暖紙、冷和紙或深墨。下列名稱供 `resolve_theme()` 讀取固定基準。例如 `resolve_theme("mist")` 取出工程版面，指定推導底色時用 `ground="washi"`。

## 交付檢查

```bash
.venv/bin/python scripts/palette_engine.py --hue 125 --relation adjacent --mood vivid --json
.venv/bin/python scripts/palette_engine.py --from-image cover.jpg --mood pastel --ground paper
.venv/bin/python scripts/validate_pptx.py --mood vivid deck.pptx
```

新稿指定相同的 `--mood`。一般正文和明確標色的表格文字要求 7∶1。以 `secondary:` 或 `ink:` 開頭的圖形名稱表示次要字，要求 4.5∶1。24 pt 以上的粗體大標要求 4.5∶1，高彩模式可用 3∶1。大號正文請用 `body:` 前綴。無法讀取的繼承色、圖表、群組及照片上的字仍須看稿。未指定模式時保留原檢查方式。

有玻璃、漸層或照片時，另輸出相同尺寸和位置、隱藏文字後的背景圖 `slide_01.png` 等。加上 `--backgrounds 資料夾` 可逐像素查文字框下的最低對比，請勿使用含字截圖。高彩模式也會抽樣整張底圖，包括照片。彩度超過 0.15 的面積若超過首張 35% 或內頁 25%，只提示檢視焦點。整幅攝影可保留原色。這是專案的投影目標，不能代替實際放映檢查。

## 六種備用基準

若使用者未指定色相也無參考照片，才從 `config/themes.json` 內建的六種基準選起點。可在[配色實驗室](../../../../labs/palette_preview.html)試配。

- **`pure`（`T03_Swiss_Academic`）**。純白退場底，色彩 100% 讓給白底論文圖與 Okabe-Ito 曲線。
- **`paper`（`T02_Morandi_Editorial`）**。暖紙人文底＋柔和色塊與濃縮咖啡深墨分離。
- **`mist`（`T04_Engineering_Slate`）**。冰霧冷灰底＋純白卡＋唯一午夜炭黑重點卡（可與 `dark` 明暗交替）。
- **`dark`（`T01_Cold_Dark_Tech`）**。午夜深墨鋼藍同色系光影（暗場主講或淺底簡報的封面／章節頁）。
- **`glass`（`T05_Glassmorphic_Teal`）**。深墨松青＋135° 半透明毛玻璃卡＋香檳奶白提亮。
- **`hardcore`（`T06_Hardcore_Tech`）**。90% 消光炭黑 Bento＋單一 10% 高明度電光色（絕不混用第二亮色）。

## 既有資料的例外

- 先保留原圖、曲線與固定材料色碼。例如 AX-2 藍色在左、AX-5 橘色在右（虛構範例），之後的表格與標註照用。可傳入 `derive_palette(primary_hue="#...")` 讓其他元素呼應原圖，推導後的色票不覆蓋原始編碼。
- 雙機制對照優先試 `complement` 或 `split_triad`，主角取 `data_palette[0]` 和 `data_palette[1]`，基準組用 `baseline_muted`。連續或發散量尺見[依資料尺度選色](color-study.md)。
