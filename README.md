![ppt_skill](.github/social-preview.png)

# ppt-skill

**AI 做的簡報，也可以有審美。** 一組給 AI Agent（Claude Code、Codex 等）用的簡報、海報與視覺設計 skills：把「什麼叫好看」寫成可執行的規則，讓 Agent 產出有重點、去罐頭感、原生可編輯的 PowerPoint 簡報、海報設計提案與科研圖表。

## 12 頁能力導覽

**[下載 12 頁能力導覽（PowerPoint）](templates/PPT-Skill.pptx?raw=true)**　｜　[線上翻閱 12 頁 PDF](templates/PPT-Skill.pdf)

[<img src="docs/showcase/product.png" width="49%" alt="商業產品介紹，放大耳墊的材質">](templates/PPT-Skill.pdf#page=7) [<img src="docs/showcase/progress.png" width="49%" alt="PM 進度報告，延誤項目與期限">](templates/PPT-Skill.pdf#page=8)
[<img src="docs/showcase/research.png" width="49%" alt="科研學術簡報，同一刻度比較模擬資料">](templates/PPT-Skill.pdf#page=9) [<img src="docs/showcase/editorial.png" width="49%" alt="日雜穿搭專題，圖說對應服裝細節">](templates/PPT-Skill.pdf#page=10)
[<img src="docs/showcase/pairing.png" width="49%" alt="固定青色，比較四種配法">](templates/PPT-Skill.pdf#page=4) [<img src="docs/showcase/posters.png" width="49%" alt="活動海報，店內插畫版與戶外手寫大字版">](templates/PPT-Skill.pdf#page=11)

| 你想做什麼？ | 能力導覽示範的設計方法 | 頁次 |
| --- | --- | --- |
| 讓畫面讀起來舒服 | 從照片選色、決定用量、測試對比，再看同一段文字如何分出主次。 | 2–6 |
| 商業產品介紹 | 讓產品特寫支持標題裡的賣點，用淺底襯出主體。 | 7 |
| PM 進度報告 | 只強調有風險的那一列，方便追蹤負責人與期限。 | 8 |
| 科研學術簡報 | 兩組材料共用刻度，保留單位與讀值（模擬資料）。 | 9 |
| 日雜風專題 | 保留完整的穿搭輪廓，讓圖說跟著視線移動。 | 10 |
| 活動海報 | 依照觀看距離，選擇插畫細節或手寫大字。 | 11 |

## 範本與離線實驗室

![日雜編排改稿範例](templates/editorial_overview.png)

- `templates/` 內含 12 頁能力導覽（[`PPT-Skill.pptx`](templates/PPT-Skill.pptx) / [`PPT-Skill.pdf`](templates/PPT-Skill.pdf)）、6 組版面基準（`T01–T06`）、[OKLCH 配色邏輯與組合示範](templates/OKLCH_配色邏輯與組合示範.pdf)與三種風格樣稿，可直接打開看成品。
- [`templates/editorial_preview.html`](templates/editorial_preview.html)（含自由配色、日雜編排比較與漸層工作室）與 [`templates/palette_preview.html`](templates/palette_preview.html)（含 OKLCH 即時推導、照片拖曳取色與 Liquid Glass 實驗）是離線互動實驗室，下載後用瀏覽器開啟即可使用。

## 快速開始

```bash
git clone https://github.com/jeffchen792/ppt-skill.git
cd ppt-skill
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

把這個 repo 放進你的 Agent 工作區（或把 `.agents/skills/` 複製到專案裡），然後直接對 Agent 說：

> 用 ppt-design skill，幫我把這份研究筆記做成 8 頁簡報，標題寫判斷句、配色從我附的照片取色。

Agent 會先讀 `.agents/skills/ppt-design/SKILL.md`，依三步流程（藍圖 → 設計 → 驗證）產出可編輯的 PPTX。

## 三個 Skills

1. **[ppt-design](.agents/skills/ppt-design/SKILL.md)** — 整份簡報與海報／DM 入口：內容取捨、美術指導、設計語彙選樣、客製化標題字、OKLCH 配色推導、日雜編輯設計、Liquid Glass、PowerPoint 原生製作與 QA。
2. **[data-visualization](.agents/skills/data-visualization/SKILL.md)** — 科學繪圖與數據配色（Okabe-Ito / Viridis / Batlow、學術圖模板）。
3. **[diagram-design](.agents/skills/diagram-design/SKILL.md)** — 科研流程圖與架構框圖（SVG + Draw.io 引擎）。

## 海報、DM、客製化標題字與設計語彙選樣

- **海報實驗與同圖試字**：下載專案後，直接用瀏覽器開啟[三種海報實驗](.agents/skills/ppt-design/assets/poster-study.html)或[聲波海報同圖試字](.agents/skills/ppt-design/assets/lettering.html)。勾選「只換標題」可以固定副標、日期與地點，單看幾何粗字、乾筆手寫與原版斜體的字形差異；並可依[客製化標題字指南](.agents/skills/ppt-design/references/custom-lettering.md)將方法套用到新文案。
- **設計語彙選樣工具**：[設計語彙詞典](.agents/skills/ppt-design/references/visual-vocabulary.md)整理海報、日雜、DM、識別與包裝等 9 個案例、27 個可重用語彙及收手條件。執行以下指令可建立單檔離線選樣頁（僅使用 Python 標準函式庫，無需額外套件）：

```bash
# 產生離線選樣 HTML（自動內嵌範例照片與詞典）
python3 .agents/skills/ppt-design/scripts/vocabulary.py --build output/設計語彙選樣.html

# 匯入從選樣頁下載的 JSON，更新設計偏好檔案
python3 .agents/skills/ppt-design/scripts/vocabulary.py --apply path/to/design-vocabulary.json
```

在瀏覽器開啟 `output/設計語彙選樣.html` 點選「✓ 喜歡／× 避開」，可匯出 JSON 或一鍵複製文字摘要貼回對話，讓 AI Agent 更新[設計偏好設定](.agents/skills/ppt-design/references/design-preferences.md)（公開版已提煉為通用起手原則，不含個人偏好或私有資料）。

## 設計原則（節錄）

- 標題寫判斷句，不寫名詞：「實驗結果」→「AX-2 隔熱效率達 86%，但伴隨 18% 厚度增加」（虛構範例）。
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
用 ppt-design skill 為週末音樂市集設計海報構圖提案。
依觀看距離提供兩版方向（遠距大字 vs 近距插畫互動），並保留可編輯的日期與地點資訊。
```

```text
用 data-visualization skill 把 results.csv 畫成投稿等級的圖，
色盲友善配色，輸出 SVG 和 PNG。
```

## 隱私、安全與素材授權

- Skills 與 scripts 全部在本機執行，不收集遙測、不需要 API Key。
- 唯一會把內容送出本機的，是你選用的 AI Agent 服務本身；請依該服務的隱私政策評估素材敏感度。
- `.gitignore` 已排除 `output/`、`.env*` 與個人素材目錄（`references/source/`、`references/style_images/`），避免誤傳生成的簡報與憑證。
- 專案內含的示意照片（`assets/*.jpg` 與導覽簡報中的色卡／耳機示意圖）皆為 AI 生成之無版權標記示意素材；海報與試字 HTML 範例為原創程式繪圖與虛構活動；設計詞典內的經典作品僅提供官方網站外部參考連結，未散布任何受版權保護之原圖或字型檔。
- 安全問題回報方式見 [SECURITY.md](SECURITY.md)。

## 技術文件

- [美術指導與選稿](.agents/skills/ppt-design/references/art-direction.md)
- [設計語彙詞典（海報、DM、日雜與品牌）](.agents/skills/ppt-design/references/visual-vocabulary.md)
- [客製化標題字](.agents/skills/ppt-design/references/custom-lettering.md)
- [通用設計偏好與選樣紀錄](.agents/skills/ppt-design/references/design-preferences.md)
- [配色引擎](.agents/skills/ppt-design/references/palette-engine.md) 與 [取色案例](.agents/skills/ppt-design/references/color-study.md)
- [日雜編輯設計](.agents/skills/ppt-design/references/editorial-design.md)
- [版面與字體](.agents/skills/ppt-design/references/layout.md)
- [鋪色與漸層](.agents/skills/ppt-design/references/gradients.md) 與 [Liquid Glass](.agents/skills/ppt-design/references/liquid-glass.md)
- [驗證與視覺審查](.agents/skills/ppt-design/references/validation.md)
- 專案協作約定見 [AGENTS.md](AGENTS.md)，主題色單一真相來源在 `config/themes.json`。

## License

[MIT](LICENSE)
