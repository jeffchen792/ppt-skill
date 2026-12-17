# 交接清單：ppt_skill 公開發行版整理

> 本檔是整理過程的交接紀錄，**發布前請刪除本檔**（不要 commit 進公開 repo，或確認內容無敏感資訊後再決定）。

## 盤點分類（原 repo 共 109 個檔案）

### 可公開（已複製到本資料夾，85 個檔案）
- `.agents/skills/**`：ppt-design / data-visualization / diagram-design 三個 skill 全部規則、references、範例、assets 圖片（已目視檢查，無個資、無 email）
- `scripts/**`：配色引擎、版面引擎、模板生成、驗證、匯出等工具（1 處個資已匿名化，見下）
- `config/**`：themes.json 與 archive
- `templates/**`：T01–T06、OKLCH 示範冊、三種風格樣稿的 PPTX（個資已匿名化）＋重新產生的 PDF、互動實驗室 HTML、editorial_overview.png 展示圖（已目視檢查）
- `AGENTS.md`（已移除指向私人素材目錄的引用）、`requirements.txt`
- 新增：`README.md`（重寫）、`LICENSE`（MIT，待確認）、`SECURITY.md`、`.gitignore`（補 output/ 等）、`.github/social-preview.png`（1280×640，已目視檢查）

### 不可公開（已排除，未複製）
| 排除項目 | 原因 |
|---|---|
| `references/source/defense_ppt_final.pdf` | 含真實姓名、學校、指導教授、完整研究內容 |
| `references/source/ppt_skill_template.pptx` | 含求職職缺、個人學經歷與自我介紹 |
| `references/source/Scientific_Presentations_101_繁體中文對照.pdf` | 第三方教材，公開再散布授權未確認 |
| `references/source/原始構想.txt` | 個人構想筆記 |
| `references/style_images/`（5 張） | 第三方網站/影片截圖，含疑似個人資訊小字，授權未確認 |
| 原 `README.md` | 已重寫取代（舊版含私人素材路徑引用） |
| 原 `.gitignore` | 已重寫補強（舊版未排除 output/） |

## 匿名化處理
- `scripts/generate_templates.py` 第 525 行：真實姓名＋學校研究所 → 「王小明 · 範例大學 範例研究所」
- `templates/T01–T05` PPTX 封面署名列：同上替換；PDF 由匿名化後的 PPTX 重新產生（LibreOffice 轉檔）
- `AGENTS.md`、`.agents/skills/ppt-design/SKILL.md`、`references/layout.md`：移除指向 `references/source/`、`references/style_images/` 的引用，改為通用敘述
- 模板示範題材已換成虛構題材：多孔陶瓷氣凝膠隔熱（AX-2 / AX-5 / Pure AX，數字與結論全虛構，封面副標已標明「虛構範例」）。T01–T06、OKLCH 示範冊、diagram 範例、skill 文件範例句、README 範例句均已同步更換並重新產生 PPTX/PDF/SVG。另修正 T06 封面殘留的英文姓名/學校署名，換成範例署名。

## 個資掃描結果（commit 前）
掃描範圍：本資料夾全部檔案。關鍵字：真實姓名、學校全稱/簡稱、研究所名、Gmail、`/Users/` 本機路徑、email 樣式字串；PPTX 另以 python-pptx 抽全文檢查。
**結果：零命中。**

## 待你決定 / 待確認
1. **LICENSE**：暫用 MIT、著作權人寫 `jeffchen792`（未寫真實姓名）。確認授權方式後可改。
2. **git commit author**：暫用 `jeffchen792 <jeffchen792@users.noreply.github.com>` 佔位。請換成你的 GitHub noreply 信箱（Settings → Emails 查看）再 push，或用 `git commit --amend --reset-author` 改寫。
3. ~~模板範例題材~~：已換成虛構題材（見上），無需再決定。
4. **本 HANDOFF.md**：發布前刪除。

## 你要在 GitHub 上自己做的事
建議路線：**另開乾淨新 repo 發布本資料夾，舊 repo 轉私人**（舊 repo 歷史含個人檔案，刪檔再 push 仍可從舊 commit 取回）。

1. 建新 repo（或決定沿用舊 repo 名稱，先把舊 repo 改名/轉私人）：https://github.com/new
2. 舊 repo 轉私人：https://github.com/jeffchen792/ppt_skill/settings （Danger Zone → Change visibility）
3. 新 repo 安全設定：Settings → Code security and analysis，開啟 Secret scanning、Push protection、Dependabot alerts、Dependabot security updates、Private vulnerability reporting
   - 設定頁：https://github.com/jeffchen792/ppt_skill/settings/security_analysis （新 repo 請換成新路徑）
4. About 描述建議：
   > AI-powered presentation and poster design skill for Codex. Intelligent color pairing, typography, editorial layouts and scientific visualization.
5. Topics 建議：`codex` `ai-skills` `powerpoint` `presentation-design` `color-theory` `typography` `poster-design` `data-visualization`
6. 上傳社群預覽圖：Settings → General → Social preview，上傳 `.github/social-preview.png`
7. Main 分支保護（可選）：Settings → Branches
8. 之後本機 git 設定改用 noreply 信箱，避免私人 Gmail 進 commit 紀錄

## 完成後
整理完再發 Threads 宣傳文（文案已備好在對話中），連結指向新 repo。
