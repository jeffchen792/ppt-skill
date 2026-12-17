"""Compile an offline A/B inspector using the slide grid, crops and palette."""
from pathlib import Path
import base64
import json

from PIL import Image
from editorial_layout import Grid, crop_window, fit_picture
from layout_engine import CANVAS_W as W, CANVAS_H as H, Rect, slide_safe_rect
from palette_engine import browser_core, derive_palette

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / ".agents/skills/ppt-design/assets"
GRID = Grid(slide_safe_rect())
IMAGES = {
    "glass-room": "窗邊的紅燈、木櫃、唱片與藤籃",
    "fit": "兩人穿同色藍襯衫和卡其褲，右邊袖身和褲管更寬",
    "summer": "白上衣、深色短褲和白襪的夏日穿搭",
    "rugby": "條紋上衣配寬卡其長褲，褲腳堆在鞋面",
}


def frame(col, n, y, h):
    span = GRID.span(col, n)
    return Rect(span.x, y, span.w, h)


def percent(r, width=W, height=H):
    return [round(100 * v / base, 6) for v, base in zip(
        (r.x, r.y, r.w, r.h), (width, height, width, height))]


def photo(key, box, focus=(.5, .5), *, protect=None, fit=False, zoom=1.):
    with Image.open(ASSETS / (key + ".jpg")) as im:
        size = im.size
    if fit:
        box = fit_picture(size, box)
    window = crop_window(size, box, focus, protect, zoom)
    return dict(src=key, box=percent(box), alt=IMAGES[key],
                image=percent(Rect(-window.x, -window.y, 1, 1), window.w, window.h))


def copy(box, kind, words):
    return dict(box=percent(box), kind=kind, words=words)


def studies():
    room = photo("glass-room", Rect(0, .52, GRID.span(1, 8).right - GRID.gap, 6.46), protect=(.09, .17, .93, .95))
    wall = frame(1, 12, .45, 4.54)
    fit = frame(5, 8, .58, 6.12)
    street = [photo(key, frame(col, 4, .55, 5.1), protect=(.26, .035, .71, .98))
              for key, col in [("summer", 5), ("rugby", 9)]]
    for edited in (False, True):
        yield [
            [room,
             copy(frame(9, 4, 1.69, 1.65), "title" if edited else "title rust", "紅燈擺在\n靠窗那頭"),
             copy(frame(9, 4, 4.12, 1.52), "body", "陶瓶放在木櫃另一端。\n樹影落在書堆後方的牆上。")],
            [photo("glass-room", wall, (.653, .665 if edited else .41), zoom=1.61,
                   protect=(.42, .49, .92, .80) if edited else None),
             copy(frame(1, 7, 5.62, 1.04), "title", "一格唱片，兩只藤籃"),
             copy(frame(8, 5, 5.66, 1.07), "body", "唱片直著排，藤籃並肩放。\n木櫃的中隔板把兩種紋理分開。")],
            [copy(frame(1, 4, 1.42, 1.84), "title", "藍襯衫，\n要多寬？"),
             copy(frame(1, 4, 4.10, 1.71), "body", "右邊的肩線落到上臂，\n袖口蓋過手腕，\n褲管一路寬到鞋面。"),
             photo("fit", fit, fit=True) if edited else
             photo("fit", frame(5, 8, 1.50, 4.28), (.5, .41))],
            [copy(frame(1, 4, 1.56, 1.85), "title", "褲腳落在\n哪裡？"),
             copy(frame(1, 4, 4.04, 1.15), "body", "走上街，看看寬褲和球鞋\n之間留了多少空間。"),
             *street,
             copy(frame(5, 4, 5.83 if edited else 6.44, .46), "caption", "短褲蓋膝，白襪露出一截。"),
             copy(frame(9, 4, 5.83 if edited else 6.44, .46), "caption", "長褲堆在鞋面，襪子藏起來。")],
        ]


def build():
    colors = derive_palette(242, accent_hue=34, ground="paper", mood="mineral")["colors"]
    payload = dict(colors=colors, versions=list(studies()),
                   grid=[percent(GRID.span(i, 1)) for i in range(1, 13)],
                   photos={k: "data:image/jpeg;base64," + base64.b64encode(
                       (ASSETS / (k + ".jpg")).read_bytes()).decode("ascii") for k in IMAGES})
    html = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    html = html.replace("__PALETTE_CORE__", browser_core())
    for marker, filename in [("__GRADIENT__", "gradient_studio.js"),
                             ("__COLOR_STUDIO__", "color_studio.js")]:
        html = html.replace(marker, Path(__file__).with_name(filename).read_text(encoding="utf-8"))
    dest = ROOT / "labs/editorial_preview.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html.replace("/*DATA*/", json.dumps(payload, ensure_ascii=False,
                    separators=(",", ":"))), encoding="utf-8")
    print(dest)


if __name__ == "__main__":
    build()
