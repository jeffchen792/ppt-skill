#!/usr/bin/env python3
"""OKLCH Generative Palette Engine for Presentation_Design_System.

Replaces memorizing dozens of static Txx templates with a 3-layer pairing grammar:
  1. Four functional slots: Canvas (75-85%), Ink (10-15%), Primary (5-10%), Accent (2-5%)
  2. Four OKLCH hue-pairing relations:
       - complement   : Warm-cool complement / near-complement (delta H ~ 150-180 deg)
       - adjacent     : Adjacent warm-cool shift (delta H ~ 38-52 deg, e.g. olive-moss x amber wood)
       - split_triad  : Split-complement / restrained triad (2-3 competing series/mechanisms)
       - tonal_signal : Tonal/monochrome structure + single 3% high-clarity signal anchor
  3. Three mathematical guardrails:
       - Chroma Asymmetry (canvas C <= 0.015, muted/mineral primary C < accent C)
       - Perceptual Lightness & WCAG 2.1 floors (body >= 7.0:1, UI/accent/series >= 4.5:1)
       - Ground Undertone Coherence (pure, paper, washi, dark)

Outputs theme dicts 100% compatible with scripts/pptx_helpers.py and scripts/generate_templates.py.
"""

from __future__ import annotations

import argparse
import json
import math
from statistics import median
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
THEMES_PATH = ROOT / "config" / "themes.json"
LEGACY_ARCHIVE_PATH = ROOT / "config" / "archive" / "themes_v0.6_T01_T39.json"

MOODS = json.loads(THEMES_PATH.read_text(encoding="utf-8"))["pairing_grammar"]["moods"]

NAMED_HUES: dict[str, float] = {
    "crimson": 18.0,
    "rust": 34.0,
    "terracotta": 42.0,
    "amber": 54.0,
    "ochre": 72.0,
    "wheat": 88.0,
    "uguisu": 99.0,   # 鶯茶 / 古苔黃綠
    "olive": 112.0,
    "moss": 132.0,
    "pine": 156.0,
    "celadon": 186.0,
    "teal": 202.0,
    "cerulean": 232.0,
    "cobalt": 252.0,
    "navy": 258.0,
    "indigo": 268.0,
    "iris": 295.0,
    "mulberry": 324.0,
    "claret": 355.0,
    "slate": 245.0,
}

ARCHETYPE_ALIASES: dict[str, str] = {
    "dark": "T01_Cold_Dark_Tech",
    "paper": "T02_Morandi_Editorial",
    "editorial": "T02_Morandi_Editorial",
    "pure": "T03_Swiss_Academic",
    "academic": "T03_Swiss_Academic",
    "mist": "T04_Engineering_Slate",
    "engineering": "T04_Engineering_Slate",
    "glass": "T05_Glassmorphic_Teal",
    "hardcore": "T06_Hardcore_Tech",
}


# ---------------------------------------------------------------------------
# Perceptual Color Space Math (sRGB <-> Linear RGB <-> OKLab <-> OKLCH)
# ---------------------------------------------------------------------------

def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def hex_to_rgb01(h: str) -> tuple[float, float, float]:
    s = h.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Expected 6-digit HEX color, got {h!r}")
    return (int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0)


def rgb01_to_hex(r: float, g: float, b: float) -> str:
    ri = max(0, min(255, round(r * 255.0)))
    gi = max(0, min(255, round(g * 255.0)))
    bi = max(0, min(255, round(b * 255.0)))
    return f"#{ri:02X}{gi:02X}{bi:02X}"


def rgb01_to_oklch(r: float, g: float, b: float) -> tuple[float, float, float]:
    lr, lg, lb = _srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b)
    l = 0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb
    m = 0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb
    s = 0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb
    l_, m_, s_ = math.cbrt(max(0.0, l)), math.cbrt(max(0.0, m)), math.cbrt(max(0.0, s))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_ = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    C = math.hypot(a, b_)
    H = (math.degrees(math.atan2(b_, a)) % 360.0) if C > 1e-6 else 0.0
    return (L, C, H)


def hex_to_oklch(h: str) -> tuple[float, float, float]:
    return rgb01_to_oklch(*hex_to_rgb01(h))


def _oklch_to_linear_unclamped(L: float, C: float, H: float) -> tuple[float, float, float]:
    rad = math.radians(H % 360.0)
    a = C * math.cos(rad)
    b_ = C * math.sin(rad)
    l_ = L + 0.3963377774 * a + 0.2158037573 * b_
    m_ = L - 0.1055613458 * a - 0.0638541728 * b_
    s_ = L - 0.0894841775 * a - 1.2914855480 * b_
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    lr = +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    lg = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    lb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return (lr, lg, lb)


def _in_srgb_gamut(lr: float, lg: float, lb: float, eps: float = 1e-5) -> bool:
    return (-eps <= lr <= 1.0 + eps) and (-eps <= lg <= 1.0 + eps) and (-eps <= lb <= 1.0 + eps)


def oklch_to_hex(L: float, C: float, H: float) -> str:
    """Convert OKLCH to 6-digit HEX, binary-searching chroma to prevent hue shift on gamut clip."""
    L = max(0.0, min(1.0, float(L)))
    if L <= 0.001:
        return "#000000"
    if L >= 0.999:
        return "#FFFFFF"
    C = max(0.0, float(C))
    H = float(H) % 360.0
    lr, lg, lb = _oklch_to_linear_unclamped(L, C, H)
    if not _in_srgb_gamut(lr, lg, lb):
        lo, hi = 0.0, C
        for _ in range(24):
            mid = 0.5 * (lo + hi)
            if _in_srgb_gamut(*_oklch_to_linear_unclamped(L, mid, H)):
                lo = mid
            else:
                hi = mid
        lr, lg, lb = _oklch_to_linear_unclamped(L, lo, H)
    return rgb01_to_hex(_linear_to_srgb(lr), _linear_to_srgb(lg), _linear_to_srgb(lb))


def relative_luminance(h: str) -> float:
    r, g, b = hex_to_rgb01(h)
    lr, lg, lb = _srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b)
    return 0.2126 * lr + 0.7152 * lg + 0.0722 * lb


def contrast_ratio(h1: str, h2: str) -> float:
    l1, l2 = relative_luminance(h1), relative_luminance(h2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def hue_diff(h1: float, h2: float) -> float:
    """Shortest signed angular difference h2 - h1 in [-180, 180)."""
    return ((h2 - h1 + 180.0) % 360.0) - 180.0


def calibrate_lightness(
    L_init: float,
    C: float,
    H: float,
    surfaces: list[str],
    min_ratio: float,
    dark_ink: bool | None = None,
    safety_margin: float = 0.06,
) -> str:
    """Adjust OKLCH L minimally so the color passes WCAG min_ratio across all target surfaces."""
    target = min_ratio + safety_margin
    if dark_ink is None:
        avg_lum = sum(relative_luminance(s) for s in surfaces) / max(1, len(surfaces))
        dark_ink = avg_lum > 0.36

    cand = oklch_to_hex(L_init, C, H)
    if min(contrast_ratio(cand, s) for s in surfaces) >= target:
        return cand

    if dark_ink:
        lo, hi = 0.02, max(0.02, L_init)
        best = oklch_to_hex(lo, C, H)
        for _ in range(22):
            mid = 0.5 * (lo + hi)
            col = oklch_to_hex(mid, C, H)
            if min(contrast_ratio(col, s) for s in surfaces) >= target:
                best = col
                lo = mid  # keep lightness as close to L_init as possible
            else:
                hi = mid
        return best
    else:
        lo, hi = min(0.98, L_init), 0.985
        best = oklch_to_hex(hi, C, H)
        for _ in range(22):
            mid = 0.5 * (lo + hi)
            col = oklch_to_hex(mid, C, H)
            if min(contrast_ratio(col, s) for s in surfaces) >= target:
                best = col
                hi = mid
            else:
                lo = mid
        return best


# ---------------------------------------------------------------------------
# Pairing Grammar & Palette Derivation
# ---------------------------------------------------------------------------

def parse_hue_seed(seed: float | int | str) -> tuple[float, float | None]:
    """Parse an angle (float), named hue ('uguisu', 'cobalt'), or HEX ('#85784C') -> (H, seed_C)."""
    if isinstance(seed, (int, float)):
        return (float(seed) % 360.0, None)
    s = str(seed).strip()
    if s.startswith("#") or (len(s) == 6 and all(c in "0123456789abcdefABCDEF" for c in s)):
        hex_val = s if s.startswith("#") else f"#{s}"
        _, c, h = hex_to_oklch(hex_val)
        return (h, c)
    key = s.lower().replace("-", "_").replace(" ", "_")
    if key in NAMED_HUES:
        return (NAMED_HUES[key], None)
    return (float(s) % 360.0, None)


def _compute_paired_hues(
    primary_h: float,
    relation: str,
    accent_h_override: float | None = None,
) -> tuple[float, float, str]:
    """Return (accent_h, third_h, formula_label) under one of the 4 OKLCH pairing relations."""
    rel = relation.lower().strip()
    if rel == "complement":
        if accent_h_override is not None:
            acc_h = accent_h_override % 360.0
        else:
            # Pure 180 deg in OKLCH naturally maps cobalt (252) -> ochre (72), teal (202) -> coral-rust (22),
            # Olive-moss (135) -> berry-plum (315); the same rule applies across the color wheel.
            acc_h = (primary_h + 180.0) % 360.0
        third_h = (primary_h + 55.0) % 360.0
        label = f"冷暖互補（主色 {primary_h:.0f}° ↔ 焦點 {acc_h:.0f}°，ΔH={abs(hue_diff(primary_h, acc_h)):.0f}°）"
        return acc_h, third_h, label

    if rel in ("adjacent", "analogous", "analogous_warm_cool"):
        if accent_h_override is not None:
            acc_h = accent_h_override % 360.0
        else:
            # Shift toward warmer amber/terracotta when primary is olive/green/yellow-green (75..185),
            # or shift +46 deg otherwise so the two hues separate in temperature.
            delta = -46.0 if 75.0 <= primary_h <= 185.0 else 46.0
            acc_h = (primary_h + delta) % 360.0
        third_h = (primary_h + 180.0) % 360.0
        label = f"鄰近色溫微差（主色 {primary_h:.0f}° × 暖焦點 {acc_h:.0f}°，ΔH={abs(hue_diff(primary_h, acc_h)):.0f}°）"
        return acc_h, third_h, label

    if rel in ("split", "triad", "split_triad"):
        acc_h = (accent_h_override % 360.0) if accent_h_override is not None else (primary_h + 150.0) % 360.0
        third_h = (primary_h + 210.0) % 360.0
        label = f"分裂互補三角（{primary_h:.0f}° ／ {acc_h:.0f}° ／ {third_h:.0f}°）"
        return acc_h, third_h, label

    if rel in ("tonal", "signal", "tonal_signal", "monochrome_signal"):
        if accent_h_override is not None:
            acc_h = accent_h_override % 360.0
        else:
            # Crisp rust-vermilion signal (34 deg), or warm ochre (74 deg) if primary is already red/orange
            acc_h = 235.0 if (primary_h < 60.0 or primary_h > 335.0) else 34.0
        third_h = (primary_h + 165.0) % 360.0
        label = f"同色系低彩結構（{primary_h:.0f}°）＋ 單一 3% 信號錨點（{acc_h:.0f}°）"
        return acc_h, third_h, label

    raise ValueError(
        f"Unknown relation {relation!r}. Choose from: complement, adjacent, split_triad, tonal_signal"
    )


def _extra_series_hues(*anchors: float) -> list[float]:
    """Place each reserve hue halfway across the largest unoccupied arc."""
    occupied = list(anchors)
    extra = []
    for _ in range(3):
        occupied.sort()
        ends = occupied[1:] + [occupied[0] + 360.0]
        gaps = [round(end - start, 8) for start, end in zip(occupied, ends)]
        largest = gaps.index(max(gaps))
        hue = (occupied[largest] + gaps[largest] / 2) % 360.0
        occupied.append(hue)
        extra.append(hue)
    return extra


# Decorative fills have their own lightness. Never feed them into text or series roles.
FILL_TONES = {
    "mist": (.945, .042), "pastel": (.865, .078), "sun": (.79, .155),
    "mid": (.645, .106), "deep": (.415, .080),
}


def derive_fills(hue: float, partner: float, *, tonal=False, crisp=False):
    """Build independent OKLCH paint options and report, never assume, ink contrast."""
    fills = {}
    for key, (light, chroma) in FILL_TONES.items():
        c = chroma * (1.18 if crisp else 1.)
        color = oklch_to_hex(light, c * (.38 if tonal else 1.), hue)
        accent = oklch_to_hex(max(.46, light - .105), c * 1.15, partner)
        ink = max(("#151513", "#FFFFFF"), key=lambda v: contrast_ratio(color, v))
        fills[key] = dict(fill=color, accent=accent, ink=ink,
                          contrast=round(contrast_ratio(color, ink), 2))
    return fills


def browser_core():
    """Embed the same mood settings in each standalone offline tool."""
    js = Path(__file__).with_name("palette_core.js").read_text(encoding="utf-8")
    return "const moodProfiles = " + json.dumps(MOODS, ensure_ascii=False) + ";\n" + js


def _safe_pair(light, chroma, hue):
    """Fit text to the fill first. If neither ink passes, keep the nearest passing fill."""
    raw = oklch_to_hex(light, chroma, hue)
    inks = ("#151513", "#FFFFFF")
    ink = max(inks, key=lambda v: contrast_ratio(raw, v))
    color = raw
    if contrast_ratio(raw, ink) < 7:
        candidates = [(calibrate_lightness(light, chroma, hue, [i], 7, dark_ink=i == "#FFFFFF"), i)
                      for i in inks]
        color, ink = min(candidates, key=lambda pair: abs(hex_to_oklch(pair[0])[0] - light))
    return dict(fill=color, ink=ink, contrast=round(contrast_ratio(color, ink), 2))


def _role_paints(colors, profile, hues, surfaces, dark, tonal, split):
    """Role-specific text, headline and paint tokens, plus a safe five-step ramp."""
    matrix = {}
    for role, h in hues.items():
        muted = role == "secondary" and split and profile["display_min"] == 3
        scale = .32 if muted or (tonal and role != "accent") else 1.
        c = profile["paint_C"] * scale
        # sRGB permits much brighter saturated yellows and greens than blues and reds.
        lift = profile.get("yellow_lift", 0) * max(0, math.cos(math.radians(h - 104)))
        light = .90 if muted else profile["paint_L"] + lift
        # Legacy secondary is a lighter primary. The new secondary has its own hue.
        colors[role + "_ink"] = (colors[role] if role != "secondary" else
            calibrate_lightness(.8 if dark else .46, min(.12, c), h, surfaces, 4.5, not dark))
        colors[role + "_display"] = calibrate_lightness(
            .82 if dark else light, profile["display_C"] * scale, h, surfaces,
            profile["display_min"], not dark)
        colors[role + "_decor"] = oklch_to_hex(light, c, h)
        levels = (.955, .875, .805, profile["mid_L"], .345)
        matrix[role] = {key: _safe_pair(l, c * weight, h)
                        for key, l, weight in zip(FILL_TONES, levels, (.24, .55, .85, .90, .80))}
    return matrix


def derive_palette(
    primary_hue: float | int | str = 252.0,
    *,
    relation: str = "complement",
    ground: str = "paper",
    mood: str = "mineral",
    accent_hue: float | int | str | None = None,
    hero_style: str = "auto",
    ground_undertone_hue: float | None = None,
    name_zh: str | None = None,
    name_en: str | None = None,
) -> dict[str, Any]:
    """Derive a complete, WCAG-verified slide palette from OKLCH pairing rules."""
    p_h, p_seed_c = parse_hue_seed(primary_hue)
    a_override = parse_hue_seed(accent_hue)[0] if accent_hue is not None else None
    acc_h, third_h, rel_label = _compute_paired_hues(p_h, relation, a_override)

    g_mode = ground.lower().strip()
    m_mode = mood.lower().strip()
    if m_mode not in MOODS:
        raise ValueError(f"Unknown mood {mood!r}. Expected one of {list(MOODS)}.")
    profile = MOODS[m_mode]

    is_tonal = relation.lower().strip() in ("tonal", "signal", "tonal_signal", "monochrome_signal")
    is_dark = g_mode == "dark"

    # 1. Chroma Guardrail Profile (Chroma Asymmetry: primary C < accent C)
    if m_mode == "mineral":
        pri_c = 0.036 if is_tonal else 0.072
        acc_c = 0.122 if is_tonal else 0.116
        third_c = 0.088
    elif m_mode == "vivid":
        pri_c, acc_c, third_c = (.05 if is_tonal else .14), .185, .072
    elif m_mode == "pastel":
        pri_c, acc_c, third_c = (.034 if is_tonal else .064), .095, .067
    else:
        pri_c = 0.048 if is_tonal else 0.112
        acc_c = 0.148
        third_c = 0.118

    if p_seed_c is not None and not is_tonal and m_mode in ("mineral", "crisp"):
        # Respect seed chroma subtle character while clamping strictly inside guardrail bounds
        lo_c, hi_c = (0.052, 0.092) if m_mode == "mineral" else (0.082, 0.132)
        pri_c = max(lo_c, min(hi_c, p_seed_c))

    if hero_style == "auto":
        use_solid_hero = (m_mode == "crisp" and g_mode == "pure") or is_dark
    else:
        use_solid_hero = hero_style.lower().strip() == "solid"

    # 2. Canvas & Surface Physics
    if g_mode == "pure":
        u_h = p_h
        bg = "#FFFFFF"
        surface = "#F7F9FB"
        surface_tint = oklch_to_hex(0.952, 0.010, u_h)
        sub_block = oklch_to_hex(0.960, 0.008, u_h)
        border = oklch_to_hex(0.855, 0.014, u_h)
        plate = "#FFFFFF"
        g_label = "純白退場底"
    elif g_mode == "paper":
        u_h = 82.0 if ground_undertone_hue is None else ground_undertone_hue
        bg = oklch_to_hex(0.968, 0.011, u_h)
        surface = oklch_to_hex(0.986, 0.006, u_h)
        surface_tint = oklch_to_hex(0.936, 0.016, u_h)
        sub_block = oklch_to_hex(0.946, 0.013, p_h)
        border = oklch_to_hex(0.835, 0.018, u_h)
        plate = surface
        g_label = "暖紙人文底"
    elif g_mode in ("washi", "mist", "cool_mist"):
        if ground_undertone_hue is not None:
            u_h = ground_undertone_hue
        else:
            # Cool washi green-gray undertone for olive/earth primaries; cool slate mist for blues
            u_h = 116.0 if 45.0 <= p_h <= 170.0 else 235.0
        bg = oklch_to_hex(0.956, 0.007, u_h)
        surface = oklch_to_hex(0.985, 0.004, u_h)
        surface_tint = oklch_to_hex(0.924, 0.012, u_h)
        sub_block = oklch_to_hex(0.936, 0.010, p_h)
        border = oklch_to_hex(0.825, 0.014, u_h)
        plate = "#FFFFFF"
        g_label = "冷和紙／霧灰底"
    elif g_mode == "dark":
        u_h = p_h if ground_undertone_hue is None else ground_undertone_hue
        bg = oklch_to_hex(0.185, 0.022, u_h)
        surface = oklch_to_hex(0.232, 0.024, u_h)
        surface_tint = oklch_to_hex(0.278, 0.026, u_h)
        sub_block = oklch_to_hex(0.252, 0.024, u_h)
        border = oklch_to_hex(0.355, 0.030, u_h)
        plate = oklch_to_hex(0.958, 0.008, u_h)
        g_label = "暗場深墨底"
    else:
        raise ValueError(f"Unknown ground {ground!r}. Choose from: paper, washi, pure, dark.")

    all_surfaces = [bg, surface, surface_tint, sub_block]

    # 3. Calibrate Ink, Primary, Secondary, and Accent strictly to WCAG floors
    if not is_dark:
        text_primary = calibrate_lightness(0.22, 0.014, u_h, all_surfaces, 7.0, dark_ink=True)
        text_secondary = calibrate_lightness(0.41, 0.014, u_h, all_surfaces, 4.6, dark_ink=True)
        text_muted = calibrate_lightness(0.47, 0.012, u_h, all_surfaces, 4.5, dark_ink=True)

        primary = calibrate_lightness(0.42, pri_c, p_h, all_surfaces, 4.6, dark_ink=True)
        secondary = calibrate_lightness(0.47, max(0.03, pri_c * 0.85), p_h, all_surfaces, 4.5, dark_ink=True)
        accent = calibrate_lightness(0.47, acc_c, acc_h, all_surfaces, 4.55, dark_ink=True)
        third_col = calibrate_lightness(0.46, third_c, third_h, [bg, surface], 4.55, dark_ink=True)
        baseline_muted = calibrate_lightness(0.60, 0.014, u_h, [bg, surface], 3.05, dark_ink=True)

        if use_solid_hero:
            hero_block = oklch_to_hex(0.31, min(0.085, pri_c), p_h)
            hero_block_text = calibrate_lightness(0.97, 0.006, u_h, [hero_block], 7.0, dark_ink=False)
            hero_block_text_sec = calibrate_lightness(0.84, 0.016, p_h, [hero_block], 4.6, dark_ink=False)
        else:
            # Soft architectural/editorial hero block (merges gently with canvas, dark ink >= 7:1)
            hero_block = oklch_to_hex(0.902, min(0.026, pri_c * 0.42), p_h)
            hero_block_text = calibrate_lightness(0.20, 0.016, u_h, [hero_block], 7.0, dark_ink=True)
            hero_block_text_sec = calibrate_lightness(0.38, 0.016, u_h, [hero_block], 4.6, dark_ink=True)
            # Also guarantee primary & accent stay >= 4.5:1 if drawn inside soft hero_block
            primary = calibrate_lightness(
                hex_to_oklch(primary)[0], pri_c, p_h, all_surfaces + [hero_block], 4.55, dark_ink=True
            )
            accent = calibrate_lightness(
                hex_to_oklch(accent)[0], acc_c, acc_h, all_surfaces + [hero_block], 4.55, dark_ink=True
            )
    else:
        text_primary = calibrate_lightness(0.96, 0.008, u_h, all_surfaces, 7.0, dark_ink=False)
        text_secondary = calibrate_lightness(0.80, 0.018, u_h, all_surfaces, 4.6, dark_ink=False)
        text_muted = calibrate_lightness(0.72, 0.020, u_h, all_surfaces, 4.5, dark_ink=False)

        primary = calibrate_lightness(0.77, max(0.065, pri_c), p_h, all_surfaces, 4.6, dark_ink=False)
        secondary = calibrate_lightness(0.83, max(0.045, pri_c * 0.78), p_h, all_surfaces, 4.6, dark_ink=False)
        accent = calibrate_lightness(0.80, acc_c, acc_h, all_surfaces, 4.6, dark_ink=False)
        third_col = calibrate_lightness(0.79, third_c, third_h, [bg, surface], 4.55, dark_ink=False)
        baseline_muted = calibrate_lightness(0.56, 0.022, u_h, [bg, surface], 3.05, dark_ink=False)

        hero_block = oklch_to_hex(0.315, min(0.055, max(0.028, pri_c * 0.65)), p_h)
        hero_block_text = calibrate_lightness(0.965, 0.008, u_h, [hero_block], 7.0, dark_ink=False)
        hero_block_text_sec = calibrate_lightness(0.83, 0.018, p_h, [hero_block], 4.6, dark_ink=False)

    # 4. Assemble 6-series data_palette locked to [primary, accent, third, ...]
    # Gamut mapping can desaturate an accent more than the structural ink.
    primary_l, primary_c, _ = hex_to_oklch(primary)
    accent_c = hex_to_oklch(accent)[1]
    if primary_c >= accent_c:
        targets = all_surfaces if is_dark or use_solid_hero else all_surfaces + [hero_block]
        primary = calibrate_lightness(primary_l, accent_c * 0.9, p_h, targets, 4.55, dark_ink=not is_dark)
    extra_hues = _extra_series_hues(p_h, acc_h, third_h)
    extra_series = [
        calibrate_lightness(
            0.78 if is_dark else 0.46,
            0.085 if m_mode == "mineral" else 0.115,
            eh,
            [bg, surface],
            4.55,
            dark_ink=not is_dark,
        )
        for eh in extra_hues
    ]
    data_palette = [primary, accent, third_col, *extra_series]

    colors: dict[str, str] = {
        "bg": bg,
        "surface": surface,
        "hero_block": hero_block,
        "hero_block_text": hero_block_text,
        "hero_block_text_secondary": hero_block_text_sec,
        "sub_block": sub_block,
        "border": border,
        "text_primary": text_primary,
        "text_secondary": text_secondary,
        "text_muted": text_muted,
        "primary": primary,
        "secondary": secondary,
        "accent": accent,
        "white_figure_plate": plate,
    }
    if is_dark:
        colors["surface_elevated"] = surface_tint
    else:
        colors["surface_tint"] = surface_tint

    mood_zh = profile["label"]
    secondary_h = p_h if is_tonal else third_h
    if relation.lower().strip() in ("adjacent", "analogous", "analogous_warm_cool"):
        secondary_h = (p_h - hue_diff(p_h, acc_h)) % 360
    role_hues = dict(primary=p_h, secondary=secondary_h, accent=acc_h)
    split = relation.lower().strip() in ("split_triad", "split", "triad")
    matrix = _role_paints(colors, profile, role_hues, all_surfaces, is_dark, is_tonal, split)
    if m_mode in ("mineral", "crisp"):
        fills = derive_fills(p_h, acc_h, tonal=is_tonal, crisp=m_mode == "crisp")
    else:
        fills = {k: dict(v, accent=matrix["accent"][k]["fill"]) for k, v in matrix["primary"].items()}
    if m_mode in ("pastel", "vivid") and not is_dark and not use_solid_hero:
        tile = matrix["primary"]["pastel" if m_mode == "pastel" else "sun"]
        colors.update(hero_block=tile["fill"], hero_block_text=tile["ink"],
                      hero_block_text_secondary=tile["ink"])
    theme: dict[str, Any] = {
        "name_zh": name_zh or f"{g_label}｜{rel_label.split('（')[0]}（{mood_zh}）",
        "name_en": name_en or f"OKLCH {g_mode.title()} {relation.title()} ({m_mode.title()})",
        "pairing_formula": f"{g_label} × {rel_label} × {mood_zh}護欄（正文 ≥7:1，主色／焦點 ≥4.5:1）",
        "sibling_theme": None,
        "recommended_pages": ["封面與章節定調", "雙組或單焦點數據比較", "三線表與機制拆解"],
        "colors": colors,
        "fills": fills,
        "fills_by_role": matrix,
        "data_palette": data_palette,
        "baseline_muted": baseline_muted,
        "derivation": {
            "ground": g_mode,
            "relation": relation.lower().strip(),
            "mood": m_mode,
            "surface_strategy": profile["surface"],
            "secondary_hue_deg": round(secondary_h, 1),
            "display_min": profile["display_min"],
            "hero_style": "solid" if use_solid_hero else "soft",
            "primary_hue_deg": round(p_h, 1),
            "accent_hue_deg": round(acc_h, 1),
            "third_hue_deg": round(third_h, 1),
        },
    }
    if p_seed_c is not None:
        theme["derivation"]["seed_hex"] = "#" + str(primary_hue).strip().lstrip("#").upper()
    verify_palette(theme)
    return theme


def verify_palette(theme: dict[str, Any]) -> None:
    """Assert every WCAG contrast floor required by Presentation_Design_System."""
    c = theme["colors"]
    tint_key = "surface_tint" if "surface_tint" in c else "surface_elevated"
    for surf in ("bg", "surface", tint_key, "sub_block"):
        if contrast_ratio(c["text_primary"], c[surf]) < 7.0:
            raise ValueError(
                f"text_primary {c['text_primary']} on {surf} ({c[surf]}) < 7.0:1 "
                f"({contrast_ratio(c['text_primary'], c[surf]):.2f})"
            )
        for ink_key in ("text_secondary", "text_muted", "primary", "secondary", "accent"):
            if contrast_ratio(c[ink_key], c[surf]) < 4.5:
                raise ValueError(
                    f"{ink_key} {c[ink_key]} on {surf} ({c[surf]}) < 4.5:1 "
                    f"({contrast_ratio(c[ink_key], c[surf]):.2f})"
                )
    for role, tones in theme.get("fills_by_role", {}).items():
        for tone, pair in tones.items():
            if contrast_ratio(pair["fill"], pair["ink"]) < 7:
                raise ValueError(f"{role}/{tone} fill contrast below 7")
        for suffix, floor in (("_ink", 4.5), ("_display", theme["derivation"]["display_min"])):
            if min(contrast_ratio(c[role + suffix], c[s]) for s in ("bg", "surface", tint_key, "sub_block")) < floor:
                raise ValueError(f"{role}{suffix} contrast below {floor}")
    if contrast_ratio(c["hero_block_text"], c["hero_block"]) < 7.0:
        raise ValueError("hero_block_text on hero_block < 7.0:1")
    if contrast_ratio(c["hero_block_text_secondary"], c["hero_block"]) < 4.5:
        raise ValueError("hero_block_text_secondary on hero_block < 4.5:1")
    for surf in ("bg", "surface"):
        for idx, scol in enumerate(theme["data_palette"]):
            if contrast_ratio(scol, c[surf]) < 4.5:
                raise ValueError(f"data_palette[{idx}] {scol} on {surf} < 4.5:1")
        if contrast_ratio(theme["baseline_muted"], c[surf]) < 3.0:
            raise ValueError(f"baseline_muted on {surf} < 3.0:1")


# ---------------------------------------------------------------------------
# Image-Driven OKLCH Palette Extraction
# ---------------------------------------------------------------------------

def image_mood(pixels):
    """Classify foreground separately so a large white canvas cannot wash out a vivid seed."""
    neutral = sum(c < .02 and (l > .94 or l < .22) for l, c, _ in pixels) / len(pixels)
    fg = [(l, c) for l, c, _ in pixels if c >= .025 and .16 <= l <= .98]
    if len(fg) < len(pixels) * .005:
        return "mineral"
    if neutral > .65 and sum(c > .16 for _, c in fg) >= len(fg) * .10:
        return "vivid"
    if median(l for l, _ in fg) > .62 and median(c for _, c in fg) < .10:
        return "pastel"
    return "crisp" if median(c for _, c in fg) > .105 else "mineral"


def derive_from_image(
    image_path: str | Path,
    *,
    ground: str = "auto",
    mood: str = "auto",
    hero_style: str = "soft",
    name_zh: str | None = None,
) -> dict[str, Any]:
    """Extract dominant structural & focal hues from a reference image in OKLCH and calibrate."""
    from PIL import Image, ImageOps

    path = Path(image_path)
    with Image.open(path) as source:
        rgba = ImageOps.exif_transpose(source).convert("RGBA")
        matte = Image.new("RGBA", rgba.size, "black" if ground == "dark" else "white")
        im = Image.alpha_composite(matte, rgba).convert("RGB").resize((96, 96), Image.Resampling.BILINEAR)
    buf = im.tobytes()
    oklch_px = [
        rgb01_to_oklch(buf[i] / 255.0, buf[i + 1] / 255.0, buf[i + 2] / 255.0)
        for i in range(0, len(buf), 3)
    ]
    n_total = len(oklch_px)
    if mood == "auto":
        mood = image_mood(oklch_px)

    # 1. Detect Ground Undertone & Polarity
    undertone_h: float | None = None
    if ground == "auto":
        dark_frac = sum(1 for L, _, _ in oklch_px if L < 0.33) / n_total
        if dark_frac > 0.62:
            chosen_ground = "dark"
        elif mood == "vivid":
            chosen_ground = "pure"
        else:
            crisp_neutrals = [(L, C, H) for L, C, H in oklch_px if L > 0.68 and C < 0.018]
            light_neutrals = [(L, C, H) for L, C, H in oklch_px if L > 0.72 and C < 0.042]
            if len(crisp_neutrals) / n_total >= 0.045:
                sx = sum(C * math.cos(math.radians(H)) for _, C, H in crisp_neutrals)
                sy = sum(C * math.sin(math.radians(H)) for _, C, H in crisp_neutrals)
                nh = (math.degrees(math.atan2(sy, sx)) % 360.0) if math.hypot(sx, sy) > 1e-5 else 116.0
                chosen_ground = "washi"
                undertone_h = nh
            elif light_neutrals:
                avg_c = sum(C for _, C, _ in light_neutrals) / len(light_neutrals)
                sx = sum(C * math.cos(math.radians(H)) for _, C, H in light_neutrals)
                sy = sum(C * math.sin(math.radians(H)) for _, C, H in light_neutrals)
                nh = (math.degrees(math.atan2(sy, sx)) % 360.0) if math.hypot(sx, sy) > 1e-5 else 85.0
                chosen_ground = "washi" if (avg_c < 0.014 or 100.0 <= nh <= 275.0) else "paper"
                undertone_h = nh
            else:
                chosen_ground = "paper"
    else:
        chosen_ground = ground

    # 2. Cluster Chromatic Pixels in 24 Circular Hue Bins (15 deg each)
    n_bins = 24
    bin_w = 360.0 / n_bins
    weights = [0.0] * n_bins
    bin_pixels: list[list[tuple[float, float, float]]] = [[] for _ in range(n_bins)]

    for L, C, H in oklch_px:
        if C >= (.025 if mood == "pastel" else .032) and .16 <= L <= (.98 if mood in ("pastel", "vivid") else .90):
            b_idx = int((H % 360.0) // bin_w) % n_bins
            # Weight balances area with moderate chroma preference
            weights[b_idx] += (C ** 0.75)
            bin_pixels[b_idx].append((L, C, H))

    if sum(weights) < 1e-4:
        # Essentially monochrome image -> tonal_signal fallback
        theme = derive_palette(
            245.0,
            relation="tonal_signal",
            ground=chosen_ground,
            mood=mood,
            hero_style=hero_style,
            ground_undertone_hue=undertone_h,
            name_zh=name_zh or f"影像取色｜{path.stem}",
        )
        theme["derivation"]["source_image"] = path.name
        return theme

    # Circular 3-tap smoothing so clusters straddling a bin boundary aren't split
    smoothed = [
        0.25 * weights[(i - 1) % n_bins] + 0.50 * weights[i] + 0.25 * weights[(i + 1) % n_bins]
        for i in range(n_bins)
    ]

    def _cluster_stats(center_bin: int) -> tuple[float, int, float]:
        """Return (circular_mean_hue, pixel_count, p90_chroma) across center_bin +/- 1."""
        pts: list[tuple[float, float, float]] = []
        for offset in (-1, 0, 1):
            pts.extend(bin_pixels[(center_bin + offset) % n_bins])
        if not pts:
            return ((center_bin + 0.5) * bin_w, 0, 0.05)
        sx = sum(C * math.cos(math.radians(H)) for _, C, H in pts)
        sy = sum(C * math.sin(math.radians(H)) for _, C, H in pts)
        mean_h = math.degrees(math.atan2(sy, sx)) % 360.0
        chromas = sorted(C for _, C, _ in pts)
        p90_c = chromas[min(len(chromas) - 1, int(0.90 * len(chromas)))]
        return (mean_h, len(pts), p90_c)

    b1 = max(range(n_bins), key=lambda i: smoothed[i])
    h1, cnt1, c90_1 = _cluster_stats(b1)

    # Find strongest secondary cluster separated by at least 32 deg from h1
    candidates_b2 = [
        i for i in range(n_bins)
        if abs(hue_diff(h1, (i + 0.5) * bin_w)) >= 32.0
    ]
    b2 = max(candidates_b2, key=lambda i: smoothed[i]) if candidates_b2 else None

    if b2 is None or smoothed[b2] < 0.07 * smoothed[b1]:
        theme = derive_palette(
            h1,
            # A bright product on white is the actual subject, not a gray structural tint.
            relation="adjacent" if mood in ("vivid", "pastel") else "tonal_signal",
            ground=chosen_ground,
            mood=mood,
            hero_style=hero_style,
            ground_undertone_hue=undertone_h,
            name_zh=name_zh or f"影像推導｜{path.stem}",
        )
    else:
        h2, cnt2, c90_2 = _cluster_stats(b2)
        # Chroma Asymmetry assignment: broader/calmer hue -> Primary; smaller/punchier hue -> Accent
        if cnt2 > cnt1 * 1.15 and c90_1 > c90_2 * 1.15:
            pri_h, acc_h, pri_c_hint = h2, h1, c90_2
        elif cnt1 >= cnt2 and c90_2 >= c90_1:
            pri_h, acc_h, pri_c_hint = h1, h2, c90_1
        elif c90_1 > c90_2 * 1.35 and cnt2 >= cnt1 * 0.45:
            # Small-to-medium calm structural hue vs very vivid hue -> keep vivid hue as Accent
            pri_h, acc_h, pri_c_hint = h2, h1, c90_2
        else:
            pri_h, acc_h, pri_c_hint = h1, h2, c90_1

        sep = abs(hue_diff(pri_h, acc_h))
        if sep <= 80.0:
            rel = "adjacent"
        elif sep >= 135.0:
            rel = "complement"
        else:
            rel = "split_triad"

        # Pass seed hex at medium lightness so pri_c respects image calmness within guardrails
        pri_seed_hex = oklch_to_hex(0.55, pri_c_hint, pri_h)
        theme = derive_palette(
            pri_seed_hex,
            accent_hue=acc_h,
            relation=rel,
            ground=chosen_ground,
            mood=mood,
            hero_style=hero_style,
            ground_undertone_hue=undertone_h,
            name_zh=name_zh or f"影像推導｜{path.stem}",
        )

    theme["derivation"]["source_image"] = path.name
    return theme


# ---------------------------------------------------------------------------
# Unified Theme Resolver (Archetypes + Live Formulas + Image + Legacy Archive)
# ---------------------------------------------------------------------------

def resolve_theme(spec: str, themes_path: Path | None = None) -> dict[str, Any]:
    """Resolve an archetype ('pure'/'paper'/'T03'), formula ('washi:adjacent:100,52'), or image."""
    s = spec.strip()
    if s.startswith("image:"):
        return derive_from_image(s[len("image:"):])

    if ":" in s:
        # Formula syntax: ground:relation:hue[,accent_hue][:mood]
        parts = [p.strip() for p in s.split(":")]
        if len(parts) < 3:
            raise ValueError(f"Formula spec expects 'ground:relation:hue[,accent][:mood]', got {s!r}")
        ground, relation, hue_part = parts[0], parts[1], parts[2]
        mood = parts[3] if len(parts) >= 4 else "mineral"
        if "," in hue_part:
            ph, ah = [x.strip() for x in hue_part.split(",", 1)]
            return derive_palette(ph, accent_hue=ah, relation=relation, ground=ground, mood=mood)
        return derive_palette(hue_part, relation=relation, ground=ground, mood=mood)

    cfg_path = themes_path or THEMES_PATH
    themes = json.loads(cfg_path.read_text(encoding="utf-8"))["themes"]
    alias_target = ARCHETYPE_ALIASES.get(s.lower())
    if alias_target and alias_target in themes:
        return themes[alias_target]
    if s in themes:
        return themes[s]
    for k, v in themes.items():
        if k.split("_")[0].upper() == s.upper():
            return v

    # Transparent fallback to archived v0.6 themes so historical scripts never break
    if LEGACY_ARCHIVE_PATH.is_file():
        legacy = json.loads(LEGACY_ARCHIVE_PATH.read_text(encoding="utf-8"))["themes"]
        if s in legacy:
            return legacy[s]
        for k, v in legacy.items():
            if k.split("_")[0].upper() == s.upper():
                return v

    raise KeyError(f"Could not resolve theme spec {spec!r}")


def run_self_test() -> None:
    grounds = ("pure", "paper", "washi", "dark")
    relations = ("complement", "adjacent", "split_triad", "tonal_signal")
    moods = tuple(MOODS)
    hues = (35.0, 99.0, 155.0, 205.0, 252.0, 325.0)
    tested = 0
    for g in grounds:
        for r in relations:
            for m in moods:
                for h in hues:
                    t = derive_palette(h, relation=r, ground=g, mood=m)
                    verify_palette(t)
                    for key, (target_l, _) in FILL_TONES.items():
                        fill = t["fills"][key]
                        if m in ("mineral", "crisp") and abs(hex_to_oklch(fill["fill"])[0] - target_l) > .005:
                            raise ValueError(f"Fill lost its target lightness: {fill}")
                        if fill["contrast"] != round(contrast_ratio(fill["ink"], fill["fill"]), 2):
                            raise ValueError(f"Incorrect fill contrast: {fill}")
                    series = t["data_palette"]
                    if len(set(series)) != len(series):
                        raise ValueError(f"Repeated chart colors: {series}")
                    if hex_to_oklch(series[0])[1] >= hex_to_oklch(series[1])[1]:
                        raise ValueError(f"Accent lost chroma priority: {series[:2]}")
                    if r == "complement":
                        h_accent = t["derivation"]["accent_hue_deg"]
                        if abs(hue_diff(h, h_accent)) != 180.0:
                            raise ValueError(f"Expected opposing hues: {h}° and {h_accent}°")
                    tested += 1
    print(f"[PASS] Verified {tested} generated OKLCH palettes across 4 grounds x 4 relations x 4 moods x 6 hues.")


def _format_summary(theme: dict[str, Any]) -> str:
    c = theme["colors"]
    d = theme.get("derivation", {})
    lines = [
        f"Name     : {theme['name_zh']}",
        f"Formula  : {theme['pairing_formula']}",
    ]
    if d:
        lines.append(
            f"OKLCH    : ground={d.get('ground')} | relation={d.get('relation')} | "
            f"mood={d.get('mood')} | H_pri={d.get('primary_hue_deg')}° -> H_acc={d.get('accent_hue_deg')}°"
        )
    lines.extend([
        f"Canvas   : bg={c['bg']}  surface={c['surface']}  "
        f"tint={c.get('surface_tint') or c.get('surface_elevated')}  hero_block={c['hero_block']}",
        f"Ink      : text_primary={c['text_primary']} ({contrast_ratio(c['text_primary'], c['bg']):.1f}:1 on bg)  "
        f"text_secondary={c['text_secondary']} ({contrast_ratio(c['text_secondary'], c['bg']):.1f}:1)",
        f"Chroma   : primary={c['primary']} ({contrast_ratio(c['primary'], c['bg']):.1f}:1)  "
        f"accent={c['accent']} ({contrast_ratio(c['accent'], c['bg']):.1f}:1)",
        f"Series   : {' '.join(theme['data_palette'])}  (baseline {theme['baseline_muted']})",
    ])
    if "fills_by_role" in theme:
        for role, tones in theme["fills_by_role"].items():
            lines.append(f"{role:9}: ink={c[role+'_ink']} display={c[role+'_display']} decor={c[role+'_decor']} "
                         f"mid={tones['mid']['fill']} on-fill={tones['mid']['ink']}")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="OKLCH generative slide palette engine")
    ap.add_argument("--hue", default="252", help="Primary hue angle (0-360), name ('uguisu', 'cobalt'), or #HEX")
    ap.add_argument("--accent-hue", default=None, help="Optional explicit accent hue angle or #HEX")
    ap.add_argument(
        "--relation",
        default="complement",
        choices=["complement", "adjacent", "split_triad", "tonal_signal"],
        help="Hue pairing logic",
    )
    ap.add_argument(
        "--ground",
        default="auto",
        choices=["auto", "paper", "washi", "pure", "dark"],
        help="Canvas undertone & polarity ('auto' detects from image, else pure for vivid, paper for others)",
    )
    ap.add_argument("--mood", default="auto", choices=["auto", *MOODS], help="Chroma guardrail profile")
    ap.add_argument("--hero-style", default="auto", choices=["auto", "soft", "solid"])
    ap.add_argument("--name", default=None, help="Optional Chinese display title")
    ap.add_argument("--from-image", type=Path, default=None, help="Derive palette from a reference image")
    ap.add_argument("--resolve", default=None, help="Resolve archetype, formula string, or legacy ID")
    ap.add_argument("--self-test", action="store_true", help="Run exhaustive WCAG self-test across all modes")
    ap.add_argument("--json", action="store_true", help="Print full theme JSON")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return

    if args.resolve:
        theme = resolve_theme(args.resolve)
    elif args.from_image:
        theme = derive_from_image(
            args.from_image,
            ground=args.ground,
            mood=args.mood,
            hero_style="soft" if args.hero_style == "auto" else args.hero_style,
            name_zh=args.name,
        )
    else:
        mode = "mineral" if args.mood == "auto" else args.mood
        g = ("pure" if mode == "vivid" else "paper") if args.ground == "auto" else args.ground
        theme = derive_palette(
            args.hue,
            relation=args.relation,
            ground=g,
            mood=mode,
            accent_hue=args.accent_hue,
            hero_style=args.hero_style,
            name_zh=args.name,
        )

    if args.json:
        print(json.dumps(theme, ensure_ascii=False, indent=2))
    else:
        print(_format_summary(theme))


if __name__ == "__main__":
    main()
