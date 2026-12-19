# PowerPoint 原生製作與工具指令

從專案根目錄執行命令。建構腳本沿用專案模組，讓使用者能修改文字、圖片、表格、圖表和連接箭頭。先用版面引擎配置空間，沿用共用函式處理 OOXML，避免逐頁手填裸座標與 XML。

## 尺寸與字體

讀取現有簡報的寬高，或用交付媒介指定英吋尺寸。建立 PPTX 時設定 `slide_width` 和 `slide_height`，並把同一組英吋數傳給 `slide_safe_rect(canvas_w=…, canvas_h=…)` 或 `content_rect(canvas_w=…, canvas_h=…)`。現成示範和無參數呼叫以 16:9 起步。換比例時重新分欄、檢查換行和圖表，而後逐頁看實際輸出。

中文在 `a:ea` 指定製作與交付環境可用的字體。跨平台可選雙方已安裝的 Noto Sans CJK TC，或為目標平台選字並檢查替代字體的換行。

## 按物件選工具

| 需求 | 模組與用法 |
| --- | --- |
| 計算內容區和防溢位 | [layout_engine.py](../../../../scripts/layout_engine.py) 的 `Rect`、`content_rect`、`VStack` 切分與堆疊。 |
| 網格和原生照片裁切 | [editorial_layout.py](../../../../scripts/editorial_layout.py) 的 `Grid.span` 分欄，`add_photo` 指定焦點與必留區。容不下時改比例或用 `fit=True`。 |
| 文字、卡片和線 | [pptx_helpers.py](../../../../scripts/pptx_helpers.py) 的 `add_text_in` 寫入中文 `a:ea`。需要分組時才用 `add_surface_card`，沿用它提供的 `fg`、`fg_muted`，預設半徑 0.30 cm。必要的 `add_rule_in` 線寬至少 1.0 pt。 |
| 圖表與流程 | `pptx_helpers.add_xy_chart` 用於線性 X 軸的 XY 散點或折線圖，`pptx_helpers.add_connector_arrow` 畫原生連接箭頭。保留比較組原色與位置。 |
| 表格、光影與材質 | [generate_templates.py](../../../../scripts/generate_templates.py) 提供 `add_editorial_table`、`add_frosted_glass_card`、`add_feathered_orb`、`add_feathered_edge_mask`。按需求選用，透明區另測合成對比。 |
| 原生線性漸層 | [gradient_fill.py](../../../../scripts/gradient_fill.py) 的 `add_linear_gradient` 可改色標。固定顆粒或折射外觀時先渲染無字底圖，再疊可編輯文字。 |

**指定色與可編輯漸層**。「指定原色鋪底」用於單色。若漸層必須保留亮黃或品牌色，先完成[漸層設定](gradients.md)，最後手動填入指定 HEX，核對下載的 JSON 中 `gradient.stops` 與原生形狀的色標。切換主題、底紙、彩度、明暗或配對會重算色標。

**講稿**預設用 `pptx_helpers.write_speaker_notes_md()` 輸出 `<deck>.notes.md`。部分 macOS Keynote 環境匯出用 `python-pptx` 寫入 `slide.notes_slide` 的檔案時可能卡住。

**框圖**嵌入時用母色系與原生形狀。交付獨立論文框圖時，轉用 [diagram-design](../../diagram-design/SKILL.md)，參考 [themes.json](../../../../config/themes.json) 中的 `diagram_palettes`，依題材選 `journal_pastel_blocks`、`biorender_pastel` 或 `biorender_molecular`，輸出 SVG 和 Draw.io。

## 僅在維護範例時重建

- `.venv/bin/python scripts/generate_templates.py --preview-only` 重建[配色實驗室](../../../../labs/palette_preview.html)與[四種模式比較](../../../../labs/moods.html)。
- `.venv/bin/python scripts/generate_templates.py --palettes-only --no-pdf` 重建配色實驗室，將 OKLCH 教學簡報存入 `output/generated-templates/`。
- `.venv/bin/python scripts/generate_templates.py --no-pdf` 會在同一個目錄額外產生六份配色測試稿，不會改動精選作品。
- `.venv/bin/python scripts/editorial_preview.py` 重建[日雜配色研究室](../../../../labs/editorial_preview.html)，包含[編排比較](../../../../labs/editorial_preview.html#layout)和[漸層背景](../../../../labs/editorial_preview.html#gradients)。

製作後依[驗證指南](validation.md)檢查實際交付格式。
