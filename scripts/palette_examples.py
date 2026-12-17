"""Logic-driven OKLCH pairing showcase deck and interactive workbench compiler."""

from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Any

from pptx.enum.chart import XL_MARKER_STYLE

from generate_templates import (
    PP_ALIGN,
    Pt,
    add_page_number,
    add_rounded_rect,
    set_slide_bg,
)
from layout_engine import VStack, content_rect, slide_safe_rect
from palette_engine import browser_core, contrast_ratio, derive_palette, hex_to_oklch
from pptx_helpers import (
    MSO_ANCHOR,
    add_rule_in,
    add_surface_card,
    add_text_in,
    add_xy_chart,
)

# Six representative formula recipes demonstrating all 4 OKLCH pairing logics across 4 grounds
# (zero T10/T20/T30 template IDs — every case is derived live by palette_engine.derive_palette).
SHOWCASE_RECIPES: list[dict[str, Any]] = [
    {
        "tag": "鄰近色溫微差｜冷和紙底",
        "title": "和室襖門：鶯茶黃綠 × 陽光飴色木",
        "kwargs": dict(
            primary_hue=94.0,
            accent_hue=48.0,
            relation="adjacent",
            ground="washi",
            mood="mineral",
            hero_style="soft",
            name_zh="鄰近色溫微差｜鶯茶與飴色木",
        ),
        "why": "同在暖黃至橄欖象限（94° 與 48°，ΔH=46°），靠冷白和紙底平衡溫度，並以「低彩古苔大結構＋較高彩飴木小焦點」拉出層次。",
        "chart_story": (
            "下午 4 點，有木格柵的房間比無遮陽低 3.2°C",
            "量測時間（時）",
            "室內溫度（°C）",
            ("木格柵遮陽", [24.0, 25.1, 26.6, 27.4, 26.8]),
            ("無外遮陽", [24.1, 26.2, 28.9, 29.6, 30.0]),
            "-3.2°C",
            "下午 4 點尖峰溫差",
        ),
    },
    {
        "tag": "冷暖互補｜暖紙人文底",
        "title": "古典畫作平衡：深群青 × 暖赭金",
        "kwargs": dict(
            primary_hue=255.0,
            relation="complement",
            ground="paper",
            mood="mineral",
            hero_style="soft",
            name_zh="冷暖互補｜群青與赭金",
        ),
        "why": "OKLCH 色環正對面（255° ↔ 75°，ΔH=180°）：冷靜的群青負責標題與主序列，暖赭金只標示唯一轉折或例外。",
        "x_values": (1, 2, 3, 5, 7),
        "chart_story": (
            "一週後，間隔練習組的答對率高 27 個百分點",
            "練習結束後天數",
            "答對率（%）",
            ("間隔練習", [94, 89, 85, 81, 76]),
            ("集中練習", [96, 78, 64, 55, 49]),
            "76%",
            "第 7 天保留率",
        ),
    },
    {
        "tag": "冷暖準互補｜冷霧青瓷底",
        "title": "器物與印泥：汝窯天青 × 朱砂印紅",
        "kwargs": dict(
            primary_hue=202.0,
            accent_hue=28.0,
            relation="complement",
            ground="washi",
            mood="mineral",
            hero_style="soft",
            name_zh="冷暖準互補｜天青與朱印",
        ),
        "why": "大面積冷霧與低彩松青建立安靜空氣感，僅在最關鍵處落下一枚 3% 面積的暖朱紅錨點（202° ↔ 28°）。",
        "chart_story": (
            "精簡欄位後，第四輪新手註冊完成率升至 84%",
            "測試輪次",
            "完成率（%）",
            ("精簡版流程", [54, 68, 77, 84]),
            ("原版流程", [54, 57, 59, 60]),
            "+24",
            "第四輪完成率差距（個百分點）",
        ),
    },
    {
        "tag": "分裂互補三角｜純白學術底",
        "title": "多機制對決：松青 × 珊瑚紅 × 琥珀金",
        "kwargs": dict(
            primary_hue=205.0,
            relation="split_triad",
            ground="pure",
            mood="crisp",
            hero_style="solid",
            name_zh="分裂互補三角｜學術雙主角對照",
        ),
        "why": "白底完全退場以相容論文原圖；從互補點向兩側劈開（205° / 355° / 55°），讓兩組競爭機制都保有清晰辨識度。",
        "x_values": (10, 20, 30, 40, 50),
        "chart_story": (
            "第 50 圈，AX-2 組的隔熱效率達 84%",
            "熱循環圈數",
            "隔熱效率（%）",
            ("AX-2 梯度組", [88, 87, 86, 85, 84]),
            ("AX-5 對照組", [62, 59, 56, 54, 52]),
            "84%",
            "第 50 圈維持隔熱效率",
        ),
    },
    {
        "tag": "同色低彩＋單一信號｜冷銀灰底",
        "title": "工業儀表秩序：無彩冷炭灰 ＋ 3% 信號橘",
        "kwargs": dict(
            primary_hue=245.0,
            accent_hue=35.0,
            relation="tonal_signal",
            ground="washi",
            mood="mineral",
            hero_style="solid",
            name_zh="單一信號｜冷炭灰與信號橘",
        ),
        "why": "把結構主色彩度壓低至近無彩色（C≈0.036），全頁零雜色干擾，讓唯一的信號橘（35°）擁有最高視線優先權。",
        "chart_story": (
            "批次快取上線後，P99 推論延遲由 42 ms 降至 11 ms",
            "壓測負載階段",
            "P99 延遲（ms）",
            ("新版快取架構", [16, 14, 12, 11]),
            ("舊版直連架構", [19, 27, 35, 42]),
            "11 ms",
            "高負載 P99 推論延遲",
        ),
    },
    {
        "tag": "暗場冷暖互補｜深墨底",
        "title": "暗場演講呼吸：午夜靛藍 × 香檳琥珀",
        "kwargs": dict(
            primary_hue=250.0,
            accent_hue=78.0,
            relation="complement",
            ground="dark",
            mood="mineral",
            hero_style="solid",
            name_zh="暗場互補｜夜靛與香檳金",
        ),
        "why": "深墨底帶同色相微冷色溫（L≈0.185），前景自動拉高明度確保 ≥7:1 清晰度，以香檳琥珀取代刺眼螢光黃。",
        "chart_story": (
            "晚間 9 點，聲音互動區有 95 人在場",
            "觀察整點（時）",
            "在場人數（人）",
            ("聲音互動區", [32, 52, 64, 86, 95]),
            ("靜態光影區", [58, 82, 74, 66, 59]),
            "95 人",
            "晚間 9 點尖峰人流",
        ),
    },
]


def _label(
    slide,
    rect,
    text: str,
    size: float,
    color: str,
    bold: bool = False,
    font: str = "Helvetica",
    right: bool = False,
    line_spacing: float = 1.18,
    v_anchor=MSO_ANCHOR.MIDDLE,
):
    return add_text_in(
        slide,
        rect,
        text,
        font,
        size,
        color,
        bold,
        PP_ALIGN.RIGHT if right else PP_ALIGN.LEFT,
        line_spacing=line_spacing,
        v_anchor=v_anchor,
    )


def _swatch(slide, rect, color: str, border: str | None = None) -> None:
    add_rounded_rect(slide, *rect.to_emu(), color, border_hex=border, border_width=Pt(1.0), radius_cm=0.18)


def _new_page(prs, theme: dict[str, Any], title: str | None = None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    c = theme["colors"]
    set_slide_bg(slide, c["bg"])
    if title:
        head = VStack(slide_safe_rect()).place_box(0.84)
        _label(slide, head, title, 26, c["text_primary"], True)
        add_rule_in(slide, head.x, head.bottom + 0.12, head.w, c["border"])
        add_page_number(slide, theme, f"{len(prs.slides):02}")
    return slide


def _build_formula_slide(prs, recipe: dict[str, Any], theme: dict[str, Any]) -> None:
    c = theme["colors"]
    d = theme["derivation"]
    slide = _new_page(prs, theme, recipe["title"])
    top_band, area_bar, role_strip, tip_box = content_rect().split_v([22, 34, 28, 16], gap=0.20)

    kicker, desc = top_band.split_v([34, 66], gap=0.04)
    _label(
        slide,
        kicker,
        f"{recipe['tag']}　｜　OKLCH 主色 {d['primary_hue_deg']:.0f}° × 焦點 {d['accent_hue_deg']:.0f}°",
        13.5,
        c["accent"],
        True,
    )
    _label(slide, desc, recipe["why"], 15.5, c["text_secondary"], False, line_spacing=1.32)

    # Keep the sample swatches wide enough to show their labels and HEX codes.
    b_canvas, b_pri, b_acc = area_bar.split_h([70, 18, 12], gap=0.14)
    _swatch(slide, b_canvas, c["hero_block"], c["border"])
    c_in = b_canvas.inset(0.24, 0.18)
    r1, r2 = c_in.split_v([38, 62], gap=0.04)
    _label(slide, r1, "底色與襯塊（色票示意）", 13, c["hero_block_text_secondary"], True)
    _label(
        slide,
        r2,
        f"正文對比 {contrast_ratio(c['text_primary'], c['bg']):.1f}:1　／　色塊文字 {contrast_ratio(c['hero_block_text'], c['hero_block']):.1f}:1",
        15.5,
        c["hero_block_text"],
        True,
        font="Menlo",
    )

    _swatch(slide, b_pri, c["primary"])
    p_in = b_pri.inset(0.16, 0.16)
    pr1, pr2 = p_in.split_v([42, 58], gap=0.02)
    p_fg = c["bg"] if contrast_ratio(c["bg"], c["primary"]) >= 4.5 else "#FFFFFF"
    _label(slide, pr1, "結構主色", 12, p_fg, True)
    _label(slide, pr2, c["primary"], 15, p_fg, True, font="Menlo")

    _swatch(slide, b_acc, c["accent"])
    a_in = b_acc.inset(0.14, 0.16)
    ar1, ar2 = a_in.split_v([42, 58], gap=0.02)
    a_fg = c["bg"] if contrast_ratio(c["bg"], c["accent"]) >= 4.5 else "#FFFFFF"
    _label(slide, ar1, "焦點色", 11.5, a_fg, True)
    _label(slide, ar2, c["accent"], 13.5, a_fg, True, font="Menlo")

    tint_role = "surface_tint" if "surface_tint" in c else "surface_elevated"
    roles = [
        ("底色 bg", "bg"),
        ("卡片 surface", "surface"),
        ("次級襯底", tint_role),
        ("主墨色 ink", "text_primary"),
        ("結構主色", "primary"),
        ("唯一焦點", "accent"),
    ]
    swatches = [(name, c[key]) for name, key in roles]
    if d["relation"] == "split_triad":
        swatches[-3:] = [
            ("結構主色", c["primary"]),
            ("第二色", c["accent"]),
            ("第三色", theme["data_palette"][2]),
        ]
    for slot, (r_name, hex_color) in zip(role_strip.split_h([1] * len(swatches), gap=0.16), swatches):
        band, cap, hex_line = slot.split_v([48, 25, 27], gap=0.03)
        _swatch(slide, band, hex_color, c["border"] if hex_color in (c["bg"], c["surface"], c[tint_role]) else None)
        _, C_val, _ = hex_to_oklch(hex_color)
        _label(slide, cap, f"{r_name} (C={C_val:.2f})", 11.5, c["text_secondary"])
        _label(slide, hex_line, hex_color, 13, c["text_primary"], True, font="Menlo")

    _label(slide, tip_box, f"推導公式：{theme['pairing_formula']}", 13.5, c["text_muted"])


def _build_chart_slide(prs, recipe: dict[str, Any], theme: dict[str, Any]) -> None:
    title, xlabel, ylabel, s_a, s_b, hero_val, hero_reason = recipe["chart_story"]
    c = theme["colors"]
    slide = _new_page(prs, theme, title)
    body, foot = content_rect().split_v([90, 10], gap=0.16)
    chart_rect, aside_rect = body.split_h([66, 34], gap=0.42)

    start_x = 12 if "時間" in xlabel else (17 if "整點" in xlabel else 1)
    unit_suffix = "%" if "％" in ylabel or "%" in ylabel else ""
    x_values = recipe.get("x_values", tuple(range(start_x, start_x + len(s_a[1]))))
    x_step = 10 if x_values[-1] == 50 else 1
    series = [
        dict(
            name=name,
            points=list(zip(x_values, vals)),
            end_label=f"{name} {vals[-1]}{unit_suffix}",
        )
        for name, vals in (s_a, s_b)
    ]
    start_idx = len(slide.shapes)
    plot = add_xy_chart(
        slide,
        chart_rect,
        series,
        theme,
        x_title=xlabel,
        y_title=ylabel,
        show_legend=False,
        end_label_pct=22,
        x_range=(x_values[0], x_values[-1], x_step),
        y_range=(0, 100, 20) if unit_suffix else None,
    )
    plot.value_axis.major_gridlines.format.line.color.rgb = plot.value_axis.format.line.color.rgb
    for ax in (plot.value_axis, plot.category_axis):
        ax.tick_labels.font.size = Pt(12)
    for sh in list(slide.shapes)[start_idx:]:
        if sh.has_text_frame and sh.text:
            for paragraph in sh.text_frame.paragraphs:
                paragraph.font.size = Pt(12)
    for line, style in zip(plot.series, ("CIRCLE", "DIAMOND")):
        line.marker.style = getattr(XL_MARKER_STYLE, style)
        line.marker.size = 8
        line.marker.format.fill.solid()
        line.marker.format.fill.fore_color.rgb = line.format.line.color.rgb
        line.marker.format.line.color.rgb = line.format.line.color.rgb

    hero = add_surface_card(slide, aside_rect, theme, "hero", pad_x=0.30, pad_y=0.32)
    _, num_box, cap_box, _ = hero.inner.split_v([22, 36, 22, 20], gap=0.04)
    num_col = c["accent"] if contrast_ratio(c["accent"], hero.fill_hex) >= 4.5 else hero.fg
    _label(slide, num_box, hero_val, 46, num_col, True, "Palatino Linotype")
    _label(slide, cap_box, hero_reason, 15.5, hero.fg_muted, False, line_spacing=1.28)
    _label(
        slide,
        foot,
        f"{recipe['tag']}　｜　示意數據" + ("，圖表採用三色中的兩色" if theme["derivation"]["relation"] == "split_triad" else ""),
        11.5,
        c["text_muted"],
    )


def build_pairing_logic_book(prs) -> None:
    """Build the 13-slide OKLCH pairing grammar demonstration deck."""
    derived = [(r, derive_palette(**r["kwargs"])) for r in SHOWCASE_RECIPES]
    cover_theme = derived[0][1]
    c0 = cover_theme["colors"]
    cover = _new_page(prs, cover_theme)
    left, right = slide_safe_rect().split_h([58, 42], gap=0.36)
    _, kicker, title, sub, _, foot = left.split_v([20, 9, 24, 18, 19, 10], gap=0.04)
    _label(cover, kicker, "OKLCH PERCEPTUAL PAIRING GRAMMAR", 12.5, c0["accent"], True, "Menlo")
    _label(cover, title, "簡報配色的排列與依據", 40, c0["text_primary"], True)
    _label(
        cover,
        sub,
        "先安排底色、文字、主色與焦點，\n再依色相、彩度與明度推導新色組。",
        17.5,
        c0["text_secondary"],
        False,
        line_spacing=1.38,
    )
    _label(cover, foot, "scripts/palette_engine.py  ·  WCAG >= 7:1 自動校準", 13, c0["primary"], True, "Menlo")

    for row_rect, (_, th) in zip(right.split_v([1] * len(derived), gap=0.08), derived):
        tc = th["colors"]
        for cell, col in zip(
            row_rect.split_h([54, 24, 14, 8], gap=0),
            (tc["bg"], tc["hero_block"], tc["primary"], tc["accent"]),
        ):
            add_rounded_rect(cover, *cell.to_emu(), col, border_hex=tc["border"], border_width=Pt(0.75), radius_cm=0)

    for recipe, th in derived:
        _build_formula_slide(prs, recipe, th)
        _build_chart_slide(prs, recipe, th)

    for slide in prs.slides:
        for shape in slide.shapes:
            if not shape.has_chart:
                shape.shadow.inherit = False


def write_preview(
    themes: dict[str, Any],
    out_dir: Path,
    diagram_palettes: dict[str, Any] | None = None,
    pairing_grammar: dict[str, Any] | None = None,
) -> None:
    """Compile scripts/palette_preview.html -> labs/palette_preview.html."""
    source = Path(__file__).with_name("palette_preview.html")
    glass_js = source.with_name("glass_preview.js").read_text(encoding="utf-8")
    room = source.parents[1] / ".agents/skills/ppt-design/assets/glass-room.jpg"
    room_data = base64.b64encode(room.read_bytes()).decode("ascii")
    themes_json = json.dumps(themes, ensure_ascii=False).replace("<", r"\u003c")
    diag_json = json.dumps(diagram_palettes or {}, ensure_ascii=False).replace("<", r"\u003c")
    gram_json = json.dumps(pairing_grammar or {}, ensure_ascii=False).replace("<", r"\u003c")
    html = (
        source.read_text(encoding="utf-8")
        .replace("__PALETTE_CORE__", browser_core())
        .replace("__GLASS_DEMO__", glass_js.replace("__GLASS_IMAGE__", room_data))
        .replace("__THEMES__", themes_json)
        .replace("__DIAGRAMS__", diag_json)
        .replace("__GRAMMAR__", gram_json)
    )
    (out_dir / source.name).write_text(html, encoding="utf-8")
    gallery = source.with_name("moods.html")
    (out_dir / gallery.name).write_text(
        gallery.read_text(encoding="utf-8").replace("__PALETTE_CORE__", browser_core())
        .replace("__STREET_PHOTO__", base64.b64encode(room.with_name("rugby.jpg").read_bytes()).decode("ascii")),
        encoding="utf-8",
    )
