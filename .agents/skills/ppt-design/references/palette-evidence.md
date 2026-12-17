# 歷史取色與偏好資料怎麼用

## 有真人評分的原色票

[O’Donovan、Agarwala、Hertzmann（2011）的研究與原始檔](https://dgp.toronto.edu/~donovan/color/)提供五色色票的線上評分。[研究全文](https://dgp.toronto.edu/~donovan/color/colorcomp.pdf)說明抽樣設計。原始資料採 [CC BY-NC-SA 2.5 CA](https://creativecommons.org/licenses/by-nc-sa/2.5/ca/)。引用資料與再散布時保留姓名、授權及修改說明。

從 colorCode.zip 的 data/mturkData.mat 讀取每列 ids、data、targets。把 RGB 乘 255 四捨五入成 HEX，保持五色原順序。用原始平均分 targets 排序，未用 userNormalizedTargets。共 10,743 筆、10,672 個相異 ID，中位數 3.00，最高 537 筆中最低約 3.5143。六組樣本的 ID 均各出現一次。從前 5% 內人工挑出三色系的明暗變化，並非全榜前六。確切 ID、分數和原始色票見 [封存色票](../../../../config/archive/themes_v0.6_T01_T39.json)的 `palette_source`，五分制分數僅描述原組。

簡報另配文字、底色和圖線。T21 留下薄荷底、加深字色。T22 調暗底色，保留淺蕨綠。T23 用麥黃作色塊。T24 保留杏黃，轉成深底。T25 用石榴紅作標題。T26 以最深的漆紅鋪底。這些應用沒有再接受群眾評選。評分無法推論台灣受眾、商業效益或特定簡報的偏好。

## 歷史與色彩研究

T27–T29 的 palette_source 逐一記錄館方連結及觀察。三者分別借用乳白底配綠釉琥珀、同色明暗、大片紅色。色相、面積與 HEX 均為簡報設計選擇。T15–T20 參見 [作品紀錄](color-study.md)。[和田三造《配色事典》](https://www.seigensha.com/books/978-4-86152-247-5/)提供歷史配色範例，無人氣名次。

[Schloss 與 Palmer](https://doi.org/10.3758/s13414-010-0027-0)區分喜好與和諧。近似色能形成連續感，互補色可以標示焦點，但色相差 180° 不能保證人人喜歡。[Ou 等人](https://doi.org/10.1002/col.20648)的雙色研究發現不同群體的喜好有差異。針對特定受眾，固定版面換色，分開問「第一眼看到什麼」與「更喜歡哪一版」。

依 [WCAG 文字對比](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)計算實底比值。一般字 4.5:1、大字 3:1 可供簡報參考，投影環境仍要實測。[資訊另加標籤或形狀](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)。
