"""
Export PowerPoint (.pptx) files to matching PDF (.pdf) files and optional per-slide PNGs.

PPTX conversion is optional. Export to PDF from any presentation editor and pass
that PDF straight to this script. For automated PPTX conversion, auto mode
tries installed Keynote on macOS and LibreOffice when available.

PNG engine priority (when `--pngs <out_dir>` is given):
  1. macOS native PDFKit via JXA (`osascript -l JavaScript`) — exact Apple Quartz fidelity, ~1.5s
  2. `pdftoppm` (Poppler)
  3. `pypdfium2` (Python)
  4. Ghostscript (`gs`)

Usage:
  .venv/bin/python scripts/export_pdf.py path/to/deck.pptx [more.pptx ...]
  .venv/bin/python scripts/export_pdf.py path/to/deck.pptx --pngs out_pngs [--dpi 150]
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def _escape_applescript_str(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def _export_via_keynote(pptx_path: Path, pdf_path: Path, timeout: int = 45) -> bool:
    if not Path("/Applications/Keynote.app").exists():
        return False
    in_str = _escape_applescript_str(str(pptx_path.resolve()))
    out_str = _escape_applescript_str(str(pdf_path.resolve()))
    script = f'''
set inFile to POSIX file "{in_str}"
set outFile to POSIX file "{out_str}"
tell application "Keynote"
    set doc to open inFile
    export doc to outFile as PDF
    close doc saving no
end tell
'''
    res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)
    if res.returncode != 0:
        raise RuntimeError(f"Keynote export failed: {res.stderr.strip()}")
    return pdf_path.exists() and pdf_path.stat().st_size > 0


def _export_via_soffice(pptx_path: Path, pdf_path: Path, timeout: int = 60) -> bool:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return False
    out_dir = pdf_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), str(pptx_path)],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0:
        raise RuntimeError(f"LibreOffice export failed: {res.stderr.strip()}")
    generated = out_dir / f"{pptx_path.stem}.pdf"
    if generated.resolve() != pdf_path.resolve() and generated.exists():
        generated.replace(pdf_path)
    return pdf_path.exists() and pdf_path.stat().st_size > 0


def export_pptx_to_pdf(
    pptx_path: str | Path, pdf_path: str | Path | None = None, *, backend: str = "auto"
) -> Path:
    """Convert PPTX with an installed backend and replace the destination only on success."""
    src = Path(pptx_path).resolve()
    if not src.is_file():
        raise FileNotFoundError(f"PPTX not found: {src}")
    dst = Path(pdf_path).resolve() if pdf_path else src.with_suffix(".pdf")
    if src == dst:
        raise ValueError("PDF output must differ from the input PPTX")
    dst.parent.mkdir(parents=True, exist_ok=True)

    converters = {"keynote": _export_via_keynote, "libreoffice": _export_via_soffice}
    if backend != "auto" and backend not in converters:
        raise ValueError(f"Unknown PDF backend: {backend}")
    names = list(converters) if backend == "auto" else [backend]
    failures = []
    for name in names:
        if name == "keynote" and sys.platform != "darwin":
            failures.append("keynote: available only on macOS")
            continue
        # Separate temporary paths keep old PDFs and partial exports out of fallback attempts.
        with TemporaryDirectory(prefix=".ppt-pdf-", dir=dst.parent) as tmp:
            staged = Path(tmp) / (src.stem + ".pdf")
            try:
                if not converters[name](src, staged) or not staged.is_file():
                    failures.append(f"{name}: unavailable or did not produce a PDF")
                    continue
                with staged.open("rb") as stream:
                    if stream.read(5) != b"%PDF-":
                        failures.append(f"{name}: output is not a PDF")
                        continue
                staged.replace(dst)
                return dst
            except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
                failures.append(f"{name}: {exc}")

    raise RuntimeError(
        "Automatic PDF export failed. Export to PDF in your presentation editor "
        "and pass the PDF to this script for PNGs. " + " | ".join(failures)
    )


_JXA_PDFKIT_SCRIPT = r'''
ObjC.import("Foundation");
ObjC.import("Quartz");
ObjC.import("AppKit");

function run(argv) {
    var pdfPath = argv[0];
    var outDir = argv[1];
    var dpi = parseFloat(argv[2] || "150");
    var scale = dpi / 72.0;

    var url = $.NSURL.fileURLWithPath(pdfPath);
    var doc = $.PDFDocument.alloc.initWithURL(url);
    if (doc.isNil()) {
        throw new Error("Failed to open PDF: " + pdfPath);
    }
    var fm = $.NSFileManager.defaultManager;
    fm.createDirectoryAtPathWithIntermediateDirectoriesAttributesError(outDir, true, $(), null);

    var n = doc.pageCount;
    var digits = Math.max(2, String(n).length);
    for (var i = 0; i < n; i++) {
        var page = doc.pageAtIndex(i);
        var box = page.boundsForBox($.kPDFDisplayBoxMediaBox);
        var w = Math.max(1, Math.round(box.size.width * scale));
        var h = Math.max(1, Math.round(box.size.height * scale));

        var rep = $.NSBitmapImageRep.alloc
            .initWithBitmapDataPlanesPixelsWidePixelsHighBitsPerSampleSamplesPerPixelHasAlphaIsPlanarColorSpaceNameBytesPerRowBitsPerPixel(
                null, w, h, 8, 4, true, false, $.NSDeviceRGBColorSpace, 0, 0
            );
        rep.setSize($.NSMakeSize(w, h));
        $.NSGraphicsContext.saveGraphicsState;
        var ctx = $.NSGraphicsContext.graphicsContextWithBitmapImageRep(rep);
        $.NSGraphicsContext.setCurrentContext(ctx);
        var cg = ctx.CGContext;
        $.NSColor.whiteColor.setFill;
        $.NSRectFill($.NSMakeRect(0, 0, w, h));
        $.CGContextScaleCTM(cg, scale, scale);
        page.drawWithBoxToContext($.kPDFDisplayBoxMediaBox, cg);
        $.NSGraphicsContext.restoreGraphicsState;

        var png = rep.representationUsingTypeProperties($.NSBitmapImageFileTypePNG, $());
        var num = String(i + 1);
        while (num.length < digits) num = "0" + num;
        png.writeToFileAtomically(outDir + "/slide_" + num + ".png", true);
    }
    return String(n);
}
'''


def _pdf_to_pngs_jxa(pdf_path: Path, out_dir: Path, dpi: int, timeout: int = 90) -> list[Path]:
    res = subprocess.run(
        ["/usr/bin/osascript", "-l", "JavaScript", "-", str(pdf_path), str(out_dir), str(dpi)],
        input=_JXA_PDFKIT_SCRIPT,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0:
        raise RuntimeError(f"macOS PDFKit render failed: {res.stderr.strip()}")
    return sorted(out_dir.glob("slide_*.png"))


def _pdf_to_pngs_pdftoppm(pdf_path: Path, out_dir: Path, dpi: int, timeout: int = 90) -> list[Path]:
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        return []
    prefix = out_dir / "_raw_slide"
    res = subprocess.run(
        [pdftoppm, "-png", "-r", str(dpi), str(pdf_path), str(prefix)],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0:
        raise RuntimeError(f"pdftoppm failed: {res.stderr.strip()}")
    raw = sorted(out_dir.glob("_raw_slide-*.png"), key=lambda p: int(p.stem.rsplit("-", 1)[-1]))
    digits = max(2, len(str(len(raw))))
    out: list[Path] = []
    for idx, src in enumerate(raw, 1):
        dst = out_dir / f"slide_{idx:0{digits}d}.png"
        src.replace(dst)
        out.append(dst)
    return out


def _pdf_to_pngs_pypdfium2(pdf_path: Path, out_dir: Path, dpi: int) -> list[Path]:
    try:
        import pypdfium2 as pdfium  # type: ignore
    except ImportError:
        return []
    doc = pdfium.PdfDocument(str(pdf_path))
    scale = dpi / 72.0
    digits = max(2, len(str(len(doc))))
    out: list[Path] = []
    for idx in range(len(doc)):
        img = doc[idx].render(scale=scale).to_pil()
        dst = out_dir / f"slide_{idx + 1:0{digits}d}.png"
        img.save(dst)
        out.append(dst)
    return out


def _pdf_to_pngs_gs(pdf_path: Path, out_dir: Path, dpi: int, timeout: int = 90) -> list[Path]:
    gs = shutil.which("gs")
    if not gs:
        return []
    res = subprocess.run(
        [
            gs, "-dSAFER", "-dBATCH", "-dNOPAUSE", "-q",
            "-sDEVICE=png16m", f"-r{dpi}",
            "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4",
            f"-sOutputFile={out_dir / 'slide_%02d.png'}",
            str(pdf_path),
        ],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Ghostscript failed: {res.stderr.strip()}")
    return sorted(out_dir.glob("slide_*.png"))


def export_pdf_to_pngs(pdf_path: str | Path, out_dir: str | Path, dpi: int = 150) -> list[Path]:
    """Rasterize every page of a PDF to slide_01.png, slide_02.png, ... inside `out_dir`."""
    src = Path(pdf_path).resolve()
    if not src.exists():
        raise FileNotFoundError(f"PDF not found: {src}")
    dst_dir = Path(out_dir).resolve()
    dst_dir.mkdir(parents=True, exist_ok=True)
    renderers = [_pdf_to_pngs_pdftoppm, _pdf_to_pngs_pypdfium2, _pdf_to_pngs_gs]
    if sys.platform == "darwin" and Path("/usr/bin/osascript").exists():
        renderers.insert(0, _pdf_to_pngs_jxa)

    failures = []
    for renderer in renderers:
        with TemporaryDirectory(prefix=".pdf-png-", dir=dst_dir) as tmp:
            try:
                pngs = renderer(src, Path(tmp), dpi=dpi)
            except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
                failures.append(str(exc))
                continue
            if pngs:
                for stale in dst_dir.glob("slide_*.png"):
                    stale.unlink()
                for png in pngs:
                    png.replace(dst_dir / png.name)
                return sorted(dst_dir.glob("slide_*.png"))

    detail = " | ".join(failures)
    raise RuntimeError(
        "PDF-to-PNG failed. Try PDFKit, Poppler, pypdfium2 or Ghostscript. " + detail
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export PowerPoint (.pptx) files to PDF and optional per-slide PNGs."
    )
    parser.add_argument("files", nargs="+", help="One or more .pptx (or .pdf) files")
    parser.add_argument("--pngs", metavar="OUT_DIR", help="Render per-slide PNGs (slide_01.png, ...) into OUT_DIR")
    parser.add_argument("--dpi", type=int, default=150, help="PNG rendering resolution in DPI (default: 150)")
    parser.add_argument(
        "--backend", choices=("auto", "keynote", "libreoffice"), default="auto",
        help="Optional PPTX-to-PDF converter selection (ignored for PDF input)",
    )
    args = parser.parse_args()
    if args.dpi <= 0:
        parser.error("--dpi must be positive")

    any_err = False
    multi = len(args.files) > 1
    for arg in args.files:
        src = Path(arg)
        try:
            if src.suffix.lower() == ".pdf":
                pdf = src.resolve()
                if not pdf.exists():
                    raise FileNotFoundError(f"PDF not found: {pdf}")
            else:
                pdf = export_pptx_to_pdf(src, backend=args.backend)
                kb = pdf.stat().st_size / 1024.0
                print(f"[PDF] {pdf.name} ({kb:.1f} KB)")

            if args.pngs:
                target_dir = Path(args.pngs) / src.stem if multi else Path(args.pngs)
                pngs = export_pdf_to_pngs(pdf, target_dir, dpi=args.dpi)
                print(f"[PNG] {len(pngs)} slides -> {target_dir} ({', '.join(p.name for p in pngs)})")
        except Exception as exc:
            print(f"[ERR] {src.name}: {exc}", file=sys.stderr)
            any_err = True
    return 1 if any_err else 0


if __name__ == "__main__":
    raise SystemExit(main())
