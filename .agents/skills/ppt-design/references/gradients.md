# 主題色明度與顆粒漸層

[打開自由配色](../../../../labs/editorial_preview.html#colors)或[漸層背景](../../../../labs/editorial_preview.html#gradients)。需要瀏覽器開啟下載後的 HTML。這套離線工具從 [Vanta Supply Gradients](https://vanta.supply/vault/gradients) 公開展示的形狀、色彩、顆粒和動態控制得到靈感。專案以自己的函數計算色場並混色，沒有載入第三方程式或素材。

## 先分辨顏色的工作

- **原色**。使用者指定的 HEX、照片中的檸檬黃或淺綠可直接鋪底。需要精確色碼時選「指定原色鋪底」。背景與標題分開處理，保留品牌原色。
- **大面積色**。想要明亮低彩，先提升 OKLCH 的 L，再調 C。對同一個 H 試淺霧、粉彩、明亮、中調、深色五個明度。粉彩和深色都可以低彩。選色盤以 30° 間隔取樣 12 個 H。還可輸入任意 HEX。這些單色起點可以和四種配對自由組合。
- **文字與圖表**。淺紙底的 `colors.primary` 從 L=0.42 起算，深底從 0.77 起算。其用途是標題、細線和圖表。新稿用 `fills_by_role`，每格都有相配的 `ink`。指定原色和舊版 `fills` 可能仍達不到投影正文 7∶1，需移字到實底。
- **照片有自己的顏色**。先拿掉外加焦點色，再比較 3% 和 8%。例如帽子已是亮黃，試讓紙面帶一點同色的淺黃，先看衣服和面孔是否仍清楚。若希望色塊主導，就把整塊做黃，標題換深墨。比較時固定相片、字和裁切。

```python
from palette_engine import derive_palette, contrast_ratio

theme = derive_palette("#A8D6BD", relation="adjacent", ground="paper")
paint = theme["fills_by_role"]["primary"]["pastel"]  # mist, pastel, sun, mid, deep
bg, ink = paint["fill"], paint["ink"]
if contrast_ratio(ink, bg) < 7:
    bg, ink = theme["colors"]["bg"], theme["colors"]["text_primary"]
```

## 讓形狀引導視線

先用靜態版本，顆粒調零，確認黑白層級再加質感。日雜生活照片有豐富紋理時，可只在扉頁或照片旁的留白使用漸層。圖表底、表格和照片上的長文保留實底。若會搶走視線，回到單色。

| 想讓觀眾看見什麼 | 起手做法 | 常見修正 |
| --- | --- | --- |
| 一條視線從左下走向右上 | 先試流動色帶，用方向調整明亮區 | 避開主標字身，顏色轉折太硬就增加柔化 |
| 淺色紙面和柔軟光感 | 雲霧交融搭鄰近色，選柔和，少量顆粒 | 保留亮部的色差，避免整張變灰或全白 |
| 天色、遠近或上下分界 | 水平暮光，設定接近 0°，將文字放到穩定的一側 | 最亮的一帶留給畫面，不放小字 |
| 突出單一物件 | 弧形光暈繞過物件輪廓 | 先確認物件比光暈醒目，移除其他陰影 |
| 日後需要自行改色 | 線性漸層，兩至四個色標 | 色相差很大時中間加紙白或有色過渡，檢查中段是否髒灰 |

**預覽與輸出**。先選主題色與配色關係，再選明暗分布。四個色標均可手動改，切換主題、底紙、彩度、明暗或關係會重算。混色沿 OKLab 的直線插值，超出螢幕色域時降低彩度。顆粒在混色後加入。播放預設關閉，動態版用於 HTML，保留暫停選項。左側檢查區橫向為畫布的 6–46%，縱向為 22–78%。檢查值只適用該區、該幀的黑字或白字。換位置或把色塊、玻璃疊上去後要重測。

## 放入 PowerPoint

1. **保留外觀**。暫停在想要的畫面，下載 1920 × 1080 無字 PNG，置入 16∶9 投影片底層，另加原生文字。需要重用配色時下載 JSON，保存 `gradient.stops`、方向、顆粒與相位等設定。
2. **保留可編輯色標**。用 [gradient_fill.py](../../../../scripts/gradient_fill.py) 產生原生線性矩形。先加底、再加字。PowerPoint 自行插值，原生色標僅近似色序和方向。雲霧、弧光、顆粒、動態及瀏覽器的柔化效果請用前一種方式保留靜態外觀。

```python
from gradient_fill import add_linear_gradient
from layout_engine import Rect, CANVAS_W, CANVAS_H

g = recipe["gradient"]  # recipe 為下載的漸層 JSON 解析結果
add_linear_gradient(slide, Rect(0, 0, CANVAS_W, CANVAS_H), g["stops"], g["direction"])
```
