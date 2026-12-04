#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor & provenance verifier
for EL3017 UAS Modul-01 (Analisis Aliran Daya).

Extracts clean, watermark-free regions from official EL3017 lecture slides
(/tmp/sem6_sources/el3017/STE_07_Analisis-Aliran-Daya_WM.pdf) into
assets/figures/*.png and records full provenance in assets/PROVENANCE_m01.json.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageChops

SRC_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = SRC_DIR / "assets"
FIG_DIR = ASSETS_DIR / "figures"
PROVENANCE_PATH = ASSETS_DIR / "PROVENANCE_m01.json"

DEFAULT_PDF_DIR = Path("/tmp/sem6_sources/el3017")
SOURCE_PDF_NAME = "STE_07_Analisis-Aliran-Daya_WM.pdf"

# Normalized [x0, y0, x1, y1] bounding boxes verified watermark-free on STE_07
SPECS = [
    {
        "filename": "m01_sld_symbols.png",
        "source_pdf": SOURCE_PDF_NAME,
        "page": 6,
        "dpi": 300,
        "bbox": [0.452, 0.155, 0.990, 0.655],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-07, hlm. 6)",
        "description": "Tabel simbol baku single-line diagram (SLD) peralatan sistem tenaga listrik.",
    },
    {
        "filename": "m01_capability_curve.png",
        "source_pdf": SOURCE_PDF_NAME,
        "page": 11,
        "dpi": 300,
        "bbox": [0.525, 0.140, 0.996, 0.985],
        "mask_page_rects": [[0.940, 0.895, 1.000, 1.000]],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-07, hlm. 11)",
        "description": "Kurva kapabilitas generator sinkron (Field Current Limit, Armature Current Limit, End Region Heating Limit).",
    },
    {
        "filename": "m01_digsilent_2bus.png",
        "source_pdf": SOURCE_PDF_NAME,
        "page": 28,
        "dpi": 300,
        "bbox": [0.565, 0.010, 0.855, 0.992],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-07, hlm. 28)",
        "description": "Hasil verifikasi simulasi DIgSILENT PowerFactory untuk sistem 2-bus.",
    },
    {
        "filename": "m01_jacobian_decoupled.png",
        "source_pdf": SOURCE_PDF_NAME,
        "page": 55,
        "dpi": 300,
        "bbox": [0.138, 0.270, 0.822, 0.875],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-07, hlm. 55)",
        "description": "Struktur matriks Jacobian Fast Decoupled dengan penyederhanaan J12 ≈ 0 dan J21 ≈ 0.",
    },
]


def trim_whitespace(img: Image.Image, pad_px: int = 20, threshold: int = 248) -> Image.Image:
    """Tightly crop near-white margins while preserving a uniform white border."""
    rgb = img.convert("RGB")
    bg = Image.new("RGB", rgb.size, (255, 255, 255))
    diff = ImageChops.difference(rgb, bg).convert("L")
    # Pixels darker than (255 - threshold) are treated as foreground
    mask = diff.point(lambda p: 255 if p > (255 - threshold) else 0)
    bbox = mask.getbbox()
    if not bbox:
        return rgb
    x0, y0, x1, y1 = bbox
    cropped = rgb.crop((x0, y0, x1, y1))
    out = Image.new("RGB", (cropped.width + 2 * pad_px, cropped.height + 2 * pad_px), (255, 255, 255))
    out.paste(cropped, (pad_px, pad_px))
    return out


def extract_all(pdf_dir: Path) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    provenance_figures: dict[str, dict] = {}
    with tempfile.TemporaryDirectory(prefix="el3017_extract_") as tmpdir:
        tmp = Path(tmpdir)
        for spec in SPECS:
            pdf_path = pdf_dir / spec["source_pdf"]
            if not pdf_path.is_file():
                raise FileNotFoundError(f"Missing source PDF: {pdf_path}")

            page = int(spec["page"])
            dpi = int(spec["dpi"])
            prefix = tmp / f"p{page}"
            subprocess.run(
                [
                    "pdftoppm",
                    "-png",
                    "-r", str(dpi),
                    "-f", str(page),
                    "-l", str(page),
                    str(pdf_path),
                    str(prefix),
                ],
                check=True,
                capture_output=True,
            )
            rendered = sorted(tmp.glob(f"p{page}-*.png"))
            if not rendered:
                raise RuntimeError(f"pdftoppm produced no output for page {page}")

            with Image.open(rendered[0]) as im:
                im = im.convert("RGB")
                w, h = im.size
                for mrect in spec.get("mask_page_rects", []):
                    mx0, my0, mx1, my1 = (
                        int(round(mrect[0] * w)),
                        int(round(mrect[1] * h)),
                        int(round(mrect[2] * w)),
                        int(round(mrect[3] * h)),
                    )
                    im.paste((255, 255, 255), (mx0, my0, mx1, my1))
                x0, y0, x1, y1 = spec["bbox"]
                crop_box = (
                    int(round(x0 * w)),
                    int(round(y0 * h)),
                    int(round(x1 * w)),
                    int(round(y1 * h)),
                )
                sub = im.crop(crop_box)
                clean = trim_whitespace(sub, pad_px=spec.get("pad_px", 20))
                out_path = FIG_DIR / spec["filename"]
                clean.save(out_path, format="PNG", dpi=(dpi, dpi), optimize=True)
                pw, ph = clean.size

            provenance_figures[spec["filename"]] = {
                "file": f"assets/figures/{spec['filename']}",
                "source_pdf": spec["source_pdf"],
                "page": page,
                "dpi": dpi,
                "bbox": spec["bbox"],
                "pixel_size": [pw, ph],
                "citation": spec["citation"],
                "description": spec["description"],
            }
            print(f"  EXTRACTED {spec['filename']:30s} | page {page:2d} | {dpi} DPI | {pw}x{ph} px")

    payload = {
        "module": "modul-01",
        "figures": provenance_figures,
    }
    PROVENANCE_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote provenance registry: {PROVENANCE_PATH}")


def verify_all() -> None:
    if not PROVENANCE_PATH.is_file():
        sys.exit(f"FAIL: Missing provenance file {PROVENANCE_PATH}")

    data = json.loads(PROVENANCE_PATH.read_text(encoding="utf-8"))
    figures = data.get("figures", {})
    if not figures:
        sys.exit(f"FAIL: No figure entries in {PROVENANCE_PATH}")

    errors = []
    for fname, meta in figures.items():
        fpath = SRC_DIR / meta.get("file", f"assets/figures/{fname}")
        if not fpath.is_file():
            errors.append(f"Missing image file: {fpath}")
            continue
        dpi = meta.get("dpi", 0)
        if not isinstance(dpi, (int, float)) or dpi < 300:
            errors.append(f"{fname}: DPI={dpi} (< 300)")
        if not meta.get("source_pdf"):
            errors.append(f"{fname}: missing source_pdf")
        if not isinstance(meta.get("page"), int) or meta["page"] <= 0:
            errors.append(f"{fname}: invalid page={meta.get('page')}")
        bbox = meta.get("bbox", [])
        if not isinstance(bbox, list) or len(bbox) != 4:
            errors.append(f"{fname}: invalid bbox={bbox}")
        cit = str(meta.get("citation", ""))
        if not cit.startswith("Sumber:"):
            errors.append(f"{fname}: citation must start with 'Sumber:' (got {cit!r})")

        with Image.open(fpath) as im:
            w, h = im.size
            png_dpi = im.info.get("dpi", (0, 0))
            if w < 300 or h < 200:
                errors.append(f"{fname}: image too small ({w}x{h} px)")
            if png_dpi and min(png_dpi) < 299:
                errors.append(f"{fname}: PNG DPI metadata {png_dpi} < 300")
            print(f"  VERIFIED {fname:30s} | page {meta['page']:2d} | {dpi} DPI | {w}x{h} px | OK")

    if errors:
        sys.exit("PROVENANCE VERIFICATION FAILED:\n  " + "\n  ".join(errors))
    print(f"PASS: All {len(figures)} reference figures verified (>= 300 DPI, valid provenance).")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="Verify extracted figures and provenance JSON.")
    ap.add_argument("--pdf-dir", type=Path, default=DEFAULT_PDF_DIR, help="Directory containing source PDFs.")
    args = ap.parse_args()

    if args.verify:
        verify_all()
    else:
        extract_all(args.pdf_dir)
        verify_all()


if __name__ == "__main__":
    main()
