# 在 PowerPoint 與 HTML 製作玻璃效果

先寫出「玻璃浮在哪個物件上、讓人做什麼」。例如相簿的前後切換鈕、跨照片的短圖說，或示範某種材質的局部特寫。若移除玻璃仍能一眼看懂，先看移除後的版本。正文、圖表尺度、座標與資料標籤優先放在穩定的實底。日雜內頁可以只用照片和紙白邊。

## 選擇做法

| 成品需求 | 做法 | 可編輯範圍 |
| --- | --- | --- |
| 交給同事改字、換底圖 | 原生 PPT 形狀，以漸層、亮邊和軟陰影表現厚度 | 形狀、文字、底圖各自可改。背景線條仍保持原狀 |
| 要看見直線在邊緣彎曲 | 在背景上預先畫出局部折射，放回 PPT 疊加文字 | 位置和背景一起固定。換圖或挪動後重新輸出 |
| 瀏覽器中會移動、捲動 | 模糊可用 CSS，需要折射則用 Canvas 或 WebGL2 | 保留 HTML 控制項、鍵盤和前景文字 |

## PowerPoint 原生做法

先讓照片的明暗交界穿過邊緣，文字區落在較均勻的一側。執行 `.venv/bin/python scripts/generate_templates.py --no-pdf` 後，可在 `output/generated-templates/T05_深海毛玻璃風.pptx` 第 5 頁查看原生卡片。手動製作時可照以下順序。

1. 插入圓角矩形。一般卡片以 0.30 cm 為起點。若是短膠囊形按鈕，半徑最多為短邊的一半。用同一個光源方向控制所有亮邊。
2. 設定線性漸層 135°。下表是 [add_frosted_glass_card](../../../../scripts/generate_templates.py) 的一般模式。表內數值是 PowerPoint 面板的**透明度**，程式的 alpha 則是不透明度，兩者相加為 100%。
3. 加 1 pt 邊線。外陰影採黑色、向下 4 pt、模糊 22 pt。深底陰影透明度 62%，淺底 91%。陰影若比文字更搶眼，先把陰影調淡。
4. 另建文字框並群組，保留編輯能力。透光時先改位置、加深或加厚襯底，再調字色。若投影後仍難讀，切換實底。

| 底色 | 第一站 | 中間站 | 最後一站 | 邊線 |
| --- | --- | --- | --- | --- |
| 深 | 0% 白，透明 85% | 52% 主色，透明 93.5% | 100% 背景色，透明 64% | 白，透明 78% |
| 淺 | 0% 白，透明 12% | 65% 白，透明 28% | 100% 主色，透明 90% | 主題邊線色，透明 22% |

沿用舊檔時可保留原有白藍漸層。深色背景的 `highlight=True` 會加強前兩站與邊線。只在背景光線夠暗時使用。

在已建立的 `slide` 和已分配的 `Rect` 區域 `rect` 中執行。將 `scripts/` 加入 Python 搜尋路徑。

```python
from palette_engine import derive_palette
from pptx_helpers import add_surface_card, add_text_in

def place_caption(slide, rect, theme, caption, *, glass=True):
    panel = add_surface_card(slide, rect, theme, "glass" if glass else "surface")
    add_text_in(slide, panel.inner, caption, font_size=18, color_hex=panel.fg, bold=True)
    return panel

theme = derive_palette("pine", ground="dark", relation="tonal_signal")
```

請在相同背景各建一份 `glass=True` 與 `glass=False` 的版面驗看。`panel.fill_hex` 在玻璃模式只代表主題參考色。`validate_pptx.py` 會略過部分透明或漸層底，通過驗證仍須檢查實際合成結果。

## 讓玻璃邊緣產生折射

開啟[互動配色工具](../../../../labs/palette_preview.html#glass)，選「Liquid Glass」。內建範例為《房間與衣櫃》的 AI 情境圖。拖曳色票經過窗框和唱片脊，對照實底、霧面、邊緣折射。鍵盤可用方向鍵移動。換圖後優先重新選定放字區域。

- 霧面將背景細節擴散。折射則依弧形邊緣的法線偏移背景取樣位置。從邊緣往中心逐漸減小偏移，保留中央文字區穩定。把文字放在取樣層上方。
- [離線範例程式](../../../../scripts/glass_preview.js) 使用 Canvas 2D，在 960 × 540 畫布上示範 19 px 的邊緣過渡和最大 21 px 的取樣位移。這些是範例參數。放大時依元件短邊等比調整，先檢查窗格是否出現雙影。
- 「下載無字底圖」會把目前玻璃與場景一起存成 PNG，適合 16∶9 試排。高解析成品需按目標畫布重新渲染。將底圖鋪滿投影片，再用原生文字框加字。移動文字後要重測。
- 需要連續動作時，把靜止、按下、移動與停住各檢查一次。播放影片可保留預錄動態，直接操作則用 HTML。

## HTML 做法

單頁網頁可先用 CSS 做霧面。以下按鈕預設為白底，支援背景模糊時才透光。替換文字並接上實際操作。

```html
<button type="button" class="glass-nav">下一張</button>
<style>
.glass-nav {
  color: #112622;
  background: #fff;
  border: 1px solid rgb(255 255 255 / 75%);
  border-radius: 999px;
  padding: .7em 1.2em;
  box-shadow: inset 0 1px 1px #fffd, 0 4px 18px #10252226;
}
@supports (backdrop-filter: blur(1px)) {
  .glass-nav {
    background: rgb(255 255 255 / 84%);
    backdrop-filter: blur(10px);
  }
}
.glass-nav:focus-visible { outline: 3px solid #175ec0; outline-offset: 3px; }
@media (prefers-reduced-transparency: reduce), (prefers-contrast: more) {
  .glass-nav { background: #fff; backdrop-filter: none; }
}
</style>
```

已有 React 專案且要用使用者提供的 Liquid Glass UI 時，依[安裝文件](https://liquidglass.onemorethink.dev/docs/installation)核對 React、Tailwind 與匯入別名，按需引入元件。以下為已匯入套件後的 JSX 用法。先用 `blur` 調細節，再用 `tint` 調覆蓋。只有背景持續移動時才需要 `live`。以同一個元件檢查 WebGL2 不可用與減少動態的情形，保留可讀的 CSS 外觀。參照[元件 API](https://liquidglass.onemorethink.dev/docs/card)與[瀏覽器支援](https://liquidglass.onemorethink.dev/docs)。

```tsx
import { GlassCard } from '@/components/liquid-glass'

export function PhotoCaption() {
  return <GlassCard blur={4} tint={0.82} className="px-5 py-3">木櫃上的紅燈</GlassCard>
}
```

## 驗收

固定字色，取**未加文字、已合成玻璃的底圖**，檢查文字區每個像素與字色的最低對比，避免平均值掩蓋一條亮窗框。預覽工具會對範例文字區執行這項檢查。投影正文目標 7∶1，次要字與控制標籤 4.5∶1。這是專案採用的目標，實際圖像、字級、透明度與投影條件仍需驗看。檢查測試檔與最終 PPT、PDF 的位置及柔影差異。

設計依據參照 [Apple Materials](https://developer.apple.com/design/human-interface-guidelines/materials)、[MDN backdrop-filter](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter) 與 [W3C 對比說明](https://www.w3.org/WAI/WCAG22/Understanding/contrast-enhanced.html)。
