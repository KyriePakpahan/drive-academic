#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor & provenance verifier
for EL3017 UAS Exam Banks & Mock Exam (bank-soal-01, bank-soal-02, simulasi-uas).

Extracts clean, watermark-free regions from official EL3017 lecture slides
(/tmp/sem6_sources/el3017/STE_09_Sistem-Proteksi.pdf and
STE_13_Wind-Energy-Assessment.pdf) into assets/figures/uas_ex_*.png and records
full provenance in assets/PROVENANCE_uas_exams.json.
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
PROVENANCE_PATH = ASSETS_DIR / "PROVENANCE_uas_exams.json"

DEFAULT_PDF_DIR = Path("/tmp/sem6_sources/el3017")

SPECS = [
    {
        "filename": "uas_ex_prot_zones.png",
        "source_pdf": "STE_09_Sistem-Proteksi.pdf",
        "page": 9,
        "dpi": 300,
        "bbox": [0.000, 0.642, 1.000, 0.922],
        "mask_page_rects": [[0.450, 0.915, 0.700, 1.000]],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-09, hlm. 9; GE Multilin)",
        "description": "Diagram zona proteksi tumpang-tindih sistem generator, transformator, bus, saluran transmisi, dan motor.",
    },
    {
        "filename": "uas_ex_c37_2_codes.png",
        "source_pdf": "STE_09_Sistem-Proteksi.pdf",
        "page": 11,
        "dpi": 300,
        "bbox": [0.015, 0.018, 0.608, 0.978],
        "pad_px": 18,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-09, hlm. 11; Standar IEEE C37.2)",
        "description": "Daftar kode fungsi perangkat proteksi standar IEEE C37.2 (21, 27, 50, 51, 59, 67, 81, 87).",
    },
    {
        "filename": "uas_ex_sel_curves.png",
        "source_pdf": "STE_09_Sistem-Proteksi.pdf",
        "page": 34,
        "dpi": 300,
        "bbox": [0.195, 0.005, 0.785, 0.935],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-09, hlm. 34; SEL Protection Basics, 2013)",
        "description": "Perbandingan kurva waktu-arus standar (Moderately Inverse, Inverse, Very Inverse, Extremely Inverse) pada TDS = 1.",
    },
    {
        "filename": "uas_ex_wind_curve.png",
        "source_pdf": "STE_13_Wind-Energy-Assessment.pdf",
        "page": 13,
        "dpi": 300,
        "bbox": [0.582, 0.200, 0.956, 0.862],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-13 Wind Energy Assessment, hlm. 13; Enercon 2014)",
        "description": "Kurva daya turbin angin Enercon E82-3000 dan E82-2000 yang menunjukkan cut-in speed, rated power, dan cut-out speed.",
    },
]


def trim_whitespace(img: Image.Image, pad_px: int = 20, threshold: int = 248) -> Image.Image:
    """Tightly crop near-white margins while preserving a uniform white border."""
    rgb = img.convert("RGB")
    bg = Image.new("RGB", rgb.size, (255, 255, 255))
    diff = ImageChops.difference(rgb, bg).convert("L")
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
    with tempfile.TemporaryDirectory(prefix="el3017_uas_ex_") as tmpdir:
        tmp = Path(tmpdir)
        for idx, spec in enumerate(SPECS, 1):
            pdf_path = pdf_dir / spec["source_pdf"]
            if not pdf_path.is_file():
                raise FileNotFoundError(f"Missing source PDF: {pdf_path}")

            page = int(spec["page"])
            dpi = int(spec["dpi"])
            prefix = tmp / f"fig{idx}_p{page}"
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
            rendered = sorted(tmp.glob(f"fig{idx}_p{page}-*.png"))
            if not rendered:
                raise RuntimeError(f"pdftoppm produced no output for {spec['source_pdf']} page {page}")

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
            print(f"  EXTRACTED {spec['filename']:28s} | {spec['source_pdf']} p.{page:2d} | {dpi} DPI | {pw}x{ph} px")

    payload = {
        "module": "uas-exams",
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
        if "Sumber:" not in cit:
            errors.append(f"{fname}: citation must include 'Sumber:' (got {cit!r})")

        with Image.open(fpath) as im:
            w, h = im.size
            png_dpi = im.info.get("dpi", (0, 0))
            if w < 300 or h < 200:
                errors.append(f"{fname}: image too small ({w}x{h} px)")
            if png_dpi and min(png_dpi) < 299:
                errors.append(f"{fname}: PNG DPI metadata {png_dpi} < 300")
            print(f"  VERIFIED {fname:28s} | {meta['source_pdf']} p.{meta['page']:2d} | {dpi} DPI | {w}x{h} px | OK")

    if errors:
        sys.exit("PROVENANCE VERIFICATION FAILED:\n  " + "\n  ".join(errors))
    print(f"PASS: All {len(figures)} UAS exam reference figures verified (>= 300 DPI, valid provenance).")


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
