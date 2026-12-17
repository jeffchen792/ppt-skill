![ppt_skill](.github/social-preview.png)

# ppt_skill

**AI 做的簡報，也可以有審美。** 一組給 AI Agent（Claude Code、Codex 等）用的簡報設計 skills：把「什麼叫好看」寫成可執行的規則，讓 Agent 產出有重點、去罐頭感、原生可編輯的 PowerPoint 簡報與科研圖表。

## 效果展示

![日雜編排改稿範例](templates/editorial_overview.png)

- `templates/` 內有 6 組版面基準（T01–T06）與 OKLCH 配色邏輯示範冊的 PPTX / PDF，可直接打開看成品。
- `templates/editorial_preview.html`、`templates/palette_preview.html` 是離線互動實驗室，下載後用瀏覽器開啟即可玩配色與編排。

## 快速開始

```bash
git clone https://github.com/jeffchen792/ppt_skill.git
cd ppt_skill
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

把這個 repo 放進你的 Agent 工作區（或把 `.agents/skills/` 複製到專案裡），然後直接對 Agent 說：

> 用 ppt-design skill，幫我把這份研究筆記做成 8 頁簡報，標題寫判斷句、配色從我附的照片取色。

Agent 會先讀 `.agents/skills/ppt-design/SKILL.md`，依三步流程（藍圖 → 設計 → 驗證）產出可編輯的 PPTX。

## 三個 Skills

1. **[ppt-design](.agents/skills/ppt-design/SKILL.md)** — 整份簡報入口：內容取捨、美術指導、OKLCH 配色推導、日雜編輯設計、Liquid Glass、PowerPoint 原生製作與 QA。
2. **[data-visualization](.agents/skills/data-visualization/SKILL.md)** — 科學繪圖與數據配色（Okabe-Ito / Viridis / Batlow、學術圖模板）。
3. **[diagram-design](.agents/skills/diagram-design/SKILL.md)** — 科研流程圖與架構框圖（SVG + Draw.io 引擎）。

## 設計原則（節錄）

- 標題寫判斷句，不寫名詞：「實驗結果」→「6F-HBC 高潛勢達約 230 mAh/g，但伴隨 31% 膨脹」。
- 配色從素材或照片取色，四個功能槽位（Canvas / Ink / Primary / Accent），正文對比 ≥ 7:1。
- 第一版不用裝飾線、外框、陰影；層級靠字體、字重、留白、對齊。
- 證據入鏡：原始數據、單位、誤差定義保留，不靠縮字塞內容。
- 交付前跑 `scripts/validate_pptx.py` 與逐頁渲染目視檢查。

## 使用範例 Prompt

```text
用 ppt-design skill 幫我做一份 10 頁研究簡報。
素材在 ./notes.md，照片在 ./photos/。
標題全部寫判斷句，配色從照片取色，不要藍色漸層模板感。
產出可編輯 PPTX，講稿存成 .notes.md。
```

```text
用 data-visualization skill 把 results.csv 畫成投稿等級的圖，
色盲友善配色，輸出 SVG 和 PNG。
```

## 隱私與安全

- Skills 與 scripts 全部在本機執行，不收集遙測、不需要 API Key。
- 唯一會把內容送出本機的，是你選用的 AI Agent 服務本身；請依該服務的隱私政策評估素材敏感度。
- `.gitignore` 已排除 `output/`、`.env*` 與個人素材目錄，避免誤傳生成的簡報與憑證。
- 安全問題回報方式見 [SECURITY.md](SECURITY.md)。

## 技術文件

- [美術指導與選稿](.agents/skills/ppt-design/references/art-direction.md)
- [配色引擎](.agents/skills/ppt-design/references/palette-engine.md) 與 [取色案例](.agents/skills/ppt-design/references/color-study.md)
- [日雜編輯設計](.agents/skills/ppt-design/references/editorial-design.md)
- [版面與字體](.agents/skills/ppt-design/references/layout.md)
- [Liquid Glass](.agents/skills/ppt-design/references/liquid-glass.md)
- [驗證與視覺審查](.agents/skills/ppt-design/references/validation.md)
- 專案協作約定見 [AGENTS.md](AGENTS.md)，主題色單一真相來源在 `config/themes.json`。

## License

[MIT](LICENSE)
