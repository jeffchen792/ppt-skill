"""Shared print-style grid and focal crops for PPTX and HTML. No pixel edits."""
from __future__ import annotations

import math
from dataclasses import dataclass

from PIL import Image

from layout_engine import Rect, LayoutOverflowError


@dataclass(frozen=True)
class Grid:
    """Even columns in an existing slide rectangle. Indices start at 1."""
    area: Rect
    columns: int = 12
    gap: float = 0.20

    def __post_init__(self):
        if (not isinstance(self.columns, int) or self.columns < 1 or self.gap < 0
                or self.area.h <= 0 or self.area.w <= (self.columns - 1) * self.gap
                or not all(map(math.isfinite, (self.gap, self.area.w, self.area.h)))):
            raise LayoutOverflowError("Invalid area, column count or gutter")

    def span(self, first: int, count: int) -> Rect:
        if (not isinstance(first, int) or not isinstance(count, int)
                or first < 1 or count < 1 or first + count - 1 > self.columns):
            raise LayoutOverflowError("Span outside grid")
        step = (self.area.w + self.gap) / self.columns
        return Rect(self.area.x + step * (first - 1), self.area.y,
                    step * count - self.gap, self.area.h)


def crop_window(size, frame: Rect, focus=(0.5, 0.5), protect=None, zoom=1.) -> Rect:
    """Return a normalized source window for aspect-fill, or raise if unsafe.

    zoom >= 1 enlarges the filled image. focus is the desired center. protect=(left, top, right, bottom) must fit
    inside the crop. Callers can widen the frame or use fit_picture instead.
    """
    w, h = size
    x, y = focus
    if not all(math.isfinite(v) and v > 0 for v in (w, h, frame.w, frame.h)):
        raise ValueError("Positive dimensions required")
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise ValueError("Normalize focus to 0..1")
    ratio = (frame.w / frame.h) / (w / h)
    if not math.isfinite(zoom) or zoom < 1:
        raise ValueError("Zoom must be at least 1")
    cw, ch = min(1., ratio) / zoom, min(1., 1. / ratio) / zoom
    left, top, right, bottom = (0., 0., 1., 1.) if protect is None else protect
    if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
        raise ValueError("Invalid subject bounds")

    def origin(center, length, low, high):
        lo, hi = 0., 1. - length
        if protect is not None:
            lo, hi = max(lo, high - length), min(hi, low)
            if lo > hi + 1e-10:
                raise LayoutOverflowError("Protected subject would be cut. Resize the frame or fit.")
        return max(lo, min(hi, center - length / 2))

    return Rect(origin(x, cw, left, right), origin(y, ch, top, bottom), cw, ch)


def fit_picture(size, frame: Rect) -> Rect:
    """Contain the whole photo, centered with the original aspect ratio."""
    w, h = size
    if not all(math.isfinite(v) and v > 0 for v in (w, h, frame.w, frame.h)):
        raise ValueError("Positive dimensions required")
    scale = min(frame.w / w, frame.h / h)
    return Rect(frame.x + (frame.w - w * scale) / 2, frame.y + (frame.h - h * scale) / 2,
                w * scale, h * scale)


def add_photo(slide, path, frame: Rect, *, focus=(.5, .5), protect=None, fit=False, zoom=1.):
    """Keep the original source as a native, recroppable PowerPoint picture."""
    with Image.open(path) as im:
        if im.getexif().get(274, 1) != 1:
            raise ValueError("Use an upright copy with normalized EXIF orientation")
        size = im.size
    if fit:
        frame = fit_picture(size, frame)
    window = crop_window(size, frame, focus, protect, 1. if fit else zoom)
    pic = slide.shapes.add_picture(str(path), *frame.to_emu())
    pic.crop_left, pic.crop_top = window.x, window.y
    pic.crop_right, pic.crop_bottom = max(0., 1. - window.right), max(0., 1. - window.bottom)
    return pic
