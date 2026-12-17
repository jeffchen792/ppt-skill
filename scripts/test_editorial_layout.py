"""Run with python scripts/test_editorial_layout.py. No files written."""
from io import BytesIO
from pathlib import Path
from unittest import TestCase, main

from pptx import Presentation
from editorial_layout import Grid, add_photo, crop_window, fit_picture
from layout_engine import LayoutOverflowError, Rect, slide_safe_rect

ROOM = Path(__file__).resolve().parents[1] / ".agents/skills/ppt-design/assets/glass-room.jpg"


class EditorialLayoutTests(TestCase):
    def test_adjacent_spans(self):
        area = slide_safe_rect()
        for columns in (6, 12):
            grid = Grid(area, columns)
            for split in range(1, columns):
                a, b = grid.span(1, split), grid.span(split + 1, columns - split)
                self.assertAlmostEqual(b.right, area.right)
                self.assertAlmostEqual(b.x - a.right, grid.gap)
                self.assertAlmostEqual(a.x, area.x)
            for first, count in [(0, 1), (1, 0), (columns, 2)]:
                with self.assertRaises(LayoutOverflowError):
                    grid.span(first, count)
        with self.assertRaises(LayoutOverflowError):
            Grid(area, gap=2)

    def test_crop_edges_and_aspect(self):
        for sz in ((300, 200), (200, 300), (90, 90)):
            for w in (1, 3, 4, 9):
                frame = Rect(0, 0, w, 3)
                for xy in ((0, 0), (.5, .15), (1, 1)):
                    r = crop_window(sz, frame, xy)
                    self.assertGreaterEqual(min(r.x, r.y), 0)
                    self.assertLessEqual(max(r.right, r.bottom), 1 + 1e-10)
                    self.assertAlmostEqual(r.w * sz[0] / (r.h * sz[1]), w / 3)
                    self.assertAlmostEqual(max(r.w, r.h), 1)

    def test_guard_and_fallback(self):
        square = Rect(0, 0, 2, 2)
        photo = (400, 200)
        r = crop_window(photo, square, (1, 0), (.03, 0, .5, 1))
        self.assertAlmostEqual(r.x, .03)
        with self.assertRaises(LayoutOverflowError):
            crop_window(photo, square, protect=(.2, 0, .8, 1))
        self.assertEqual(fit_picture(photo, square), Rect(0, .5, 2, 1))
        with self.assertRaises(ValueError):
            crop_window(photo, square, protect=(.9, 0, .1, 1))

    def test_zoom(self):
        frame = Rect(0, 0, 2, 2)
        self.assertEqual(crop_window((60, 60), frame, zoom=2), Rect(.25, .25, .5, .5))
        with self.assertRaises(LayoutOverflowError):
            crop_window((60, 60), frame, protect=(.05, .05, .95, .95), zoom=2)
        with self.assertRaises(ValueError):
            crop_window((60, 60), frame, zoom=.5)

    def test_gradient_roundtrip(self):
        from gradient_fill import add_linear_gradient
        from pptx.oxml.ns import qn
        doc = Presentation()
        slide = doc.slides.add_slide(doc.slide_layouts[6])
        stops = ["#429A71", "#A8D6BD", "#F8F4EC", "#C5D07F"]
        add_linear_gradient(slide, slide_safe_rect(), stops, -18)
        with self.assertRaises(ValueError):
            add_linear_gradient(slide, slide_safe_rect(), ["#000000", "invalid"])
        stream = BytesIO()
        doc.save(stream)
        shape = Presentation(stream).slides[0].shapes[0]
        fill = shape._element.spPr.find(qn("a:gradFill"))
        self.assertEqual([n.get("val") for n in fill.iter(qn("a:srgbClr"))],
                         [s[1:] for s in stops])
        self.assertEqual(fill.find(qn("a:lin")).get("ang"), str(342 * 60000))

    def test_pptx_roundtrip(self):
        doc = Presentation()
        slide = doc.slides.add_slide(doc.slide_layouts[6])
        box = Rect(1, 1, 6, 3)
        add_photo(slide, ROOM, box, focus=(.5, .75), protect=(.1, .27, .8, .9))
        add_photo(slide, ROOM, box, fit=True)
        stream = BytesIO()
        doc.save(stream)
        first, second = Presentation(stream).slides[0].shapes
        self.assertEqual(first.image.blob, ROOM.read_bytes())
        self.assertAlmostEqual(first.crop_top, .25, places=5)
        self.assertAlmostEqual(first.crop_bottom, 0)
        self.assertEqual(second.crop_top, 0)
        self.assertAlmostEqual(second.width / second.height, 1.5)


if __name__ == "__main__":
    main()
