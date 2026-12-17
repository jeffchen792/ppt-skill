"""Editable PowerPoint approximation of a linear swatch ramp."""
import math
import re

from pptx.enum.shapes import MSO_SHAPE
from generate_templates import A_NS, apply_sp_ooxml


def add_linear_gradient(slide, rect, stops, direction=0):
    """Insert a native linear fill. Direction is clockwise from the positive x axis.

    Nonlinear geometry, grain, OKLab interpolation and motion are not native here.
    For a fixed visual match, use the PNG from the background lab.
    """
    if isinstance(stops, str) or not 2 <= len(stops) <= 10:
        raise ValueError("Expected 2–10 gradient colours")
    if not math.isfinite(direction):
        raise ValueError("Direction must be finite")
    if not all(isinstance(s, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", s) for s in stops):
        raise ValueError("Use six-digit #RRGGBB colours")
    angle = round(direction * 60000) % 21600000
    parts = "".join(
        f'<a:gs pos="{round(i * 100000 / (len(stops)-1))}">'
        f'<a:srgbClr val="{s[1:].upper()}"/></a:gs>'
        for i, s in enumerate(stops)
    )
    fill = (f'<a:gradFill xmlns:a="{A_NS}" rotWithShape="1">'
            f'<a:gsLst>{parts}</a:gsLst><a:lin ang="{angle}" scaled="1"/></a:gradFill>')
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *rect.to_emu())
    apply_sp_ooxml(shape, fill, f'<a:ln xmlns:a="{A_NS}"><a:noFill/></a:ln>',
                   f'<a:effectLst xmlns:a="{A_NS}"/>')
    return shape
