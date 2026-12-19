# 專案協作約定（AGENTS.md）

## 技能入口（`.agents/skills/`）

1. **整份簡報與海報／DM（主入口）**：`.agents/skills/ppt-design/SKILL.md`（內容篩選、通用設計偏好、設計語彙選樣、客製化標題字、OKLCH 配色推導邏輯、跨 Skill 優先序與 3 步工作流）
2. **科學數據繪圖**：`.agents/skills/data-visualization/SKILL.md`（獨立論文／簡報圖表與 `plot_template.py`）
3. **流程與架構框圖**：`.agents/skills/diagram-design/SKILL.md`（SVG + Draw.io 向量框圖與 `diagram_builder.py`）

## 核心協作原則

- **精選作品**：`examples/` 每份作品一個資料夾，集中放預覽 PDF、可公開的可編輯檔與 `thumbnails/` 縮圖。README 以 PDF 預覽為主要入口。互動工具和其用到的圖片放 `labs/`。換色測試、草稿與批次產出留在本機 `output/`。
- **邏輯優於死背模板**：簡報配色不再靠背誦數十組 `Txx` 編號，而是由 `scripts/palette_engine.py` 依 `config/themes.json` 的 `pairing_grammar`（4 功能槽位 × 4 種 OKLCH 色相關係 × 3 條彩度／WCAG 對比護欄）從題目或參考照片現場推導；`themes.json` 僅保留 6 組底層版面物理基準（`T01–T06`）與科研／框圖色庫（舊版 39 組封存於 `config/archive/`）。
- **先藍圖後寫程式**：製作或改版簡報前，必先完成 1 頁藍圖（母色系推導公式、結論或照片觀察、口說錨點、翻頁節奏與對照基準）。照片專題先讀[日雜編輯設計](.agents/skills/ppt-design/references/editorial-design.md)（直接比較時可沿用同一構圖）；海報、DM 或選樣先讀[設計語彙](.agents/skills/ppt-design/references/visual-vocabulary.md)與[使用者設計偏好](.agents/skills/ppt-design/references/design-preferences.md)。
- **選樣與造字獨立驗證**：離線選樣工具位於 `.agents/skills/ppt-design/scripts/vocabulary.py`（`--build` / `--apply`），僅依賴 Python 標準函式庫；海報與造字依實際媒介（縮圖辨識、印刷規格或螢幕可編輯性）驗收，無須硬套簡報產檔步驟。
- **原生可編輯優先**：用 `scripts/layout_engine.py` 與 `scripts/pptx_helpers.py` 產出原生形狀、表格、XY 圖表與連接箭頭（中文在 `a:ea` 指定交付環境有的字體）；講稿預設寫入 `<deck>.notes.md`。
- **素材保護與唯讀**：使用者提供的原始素材保持唯讀；舊檔改版先完整保留 `ppt/media/*` 圖片與既有圖表色碼。
- **驗證後才宣稱完成**：交付 PPTX 前執行 `scripts/validate_pptx.py`，按實際畫布檢查。用可用的簡報工具或 PDF 逐頁出圖，並完成零歷史視覺審查。
- **以現行檔案與使用者指令為準**：跨 Agent 接手一律使用相對路徑。
