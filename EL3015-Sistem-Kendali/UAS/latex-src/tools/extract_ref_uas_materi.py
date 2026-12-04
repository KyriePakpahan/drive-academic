#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor & provenance verifier
for EL3015 Sistem Kendali UAS Textbook Modules (modul-01.tex .. modul-05.tex).

Extracts clean, watermark-free regions from official ITB EL3015 lecture slides
(Dr. Carmadi Machbub / Norman S. Nise 7th Ed.) in /tmp/sem6_sources/el3015/slides/
into assets/figures/uas_m01_*.png .. uas_m05_*.png and records full provenance
in assets/PROVENANCE_uas_materi.json.

Usage:
    python3 tools/extract_ref_uas_materi.py
    python3 tools/extract_ref_uas_materi.py --verify
"""
from __future__ import annotations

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
PROVENANCE_PATH = ASSETS_DIR / "PROVENANCE_uas_materi.json"

DEFAULT_PDF_DIR = Path("/tmp/sem6_sources/el3015/slides")

SPECS = [
    # --- MODUL 01: Desain Kompensator melalui Root Locus ---
    {
        "filename": "uas_m01_opamp_active_table.png",
        "source_pdf": "08d_design_via_root_locus.pdf",
        "page": 29,
        "dpi": 300,
        "bbox": [0.015, 0.030, 0.945, 0.950],
        "mask_page_rects": [
            [0.895, 0.915, 0.950, 0.960],
            [0.000, 0.880, 0.070, 1.000],
        ],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (08d, hlm. 29) / Nise Ed. 7 Tabel 9.10a",
        "description": "Realisasi rangkaian aktif Op-Amp inverting untuk pengendali P, I, D, PI, PD, dan PID.",
    },
    {
        "filename": "uas_m01_opamp_lead_lag.png",
        "source_pdf": "08d_design_via_root_locus.pdf",
        "page": 30,
        "dpi": 300,
        "bbox": [0.145, 0.230, 0.845, 0.760],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (08d, hlm. 30) / Nise Ed. 7 Tabel 9.10b",
        "description": "Realisasi rangkaian aktif Op-Amp inverting untuk kompensator Lag dan Lead beserta fungsi alihnya.",
    },
    # --- MODUL 02: Analisis Domain Frekuensi (Bode & Nyquist) ---
    {
        "filename": "uas_m02_cauchy_mapping.png",
        "source_pdf": "09b_nyquistcriterion.pdf",
        "page": 9,
        "dpi": 300,
        "bbox": [0.045, 0.495, 0.985, 0.870],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (09b, hlm. 9) / Nise Ed. 7 Bab 10.3",
        "description": "Pemetaan argumen Cauchy dari kontur A pada bidang-s menuju kontur B pada bidang 1+G(s)H(s) beserta relasi N = P - Z.",
    },
    {
        "filename": "uas_m02_nyquist_detour.png",
        "source_pdf": "09b_nyquistcriterion.pdf",
        "page": 20,
        "dpi": 300,
        "bbox": [0.185, 0.145, 0.805, 0.555],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (09b, hlm. 20) / Nise Ed. 7 Bab 10.4",
        "description": "Lekukan setengah lingkaran kecil (detour) pada kontur Nyquist di sekitar pole open-loop pada sumbu imajiner.",
    },
    # --- MODUL 03: Margin Kestabilan & Desain Kompensator Domain Frekuensi ---
    {
        "filename": "uas_m03_pm_vs_zeta.png",
        "source_pdf": "10b_analysis_via_bodeplot.pdf",
        "page": 14,
        "dpi": 300,
        "bbox": [0.030, 0.235, 0.605, 0.900],
        "mask_page_rects": [
            [0.000, 0.880, 0.070, 1.000],
        ],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (10b, hlm. 14) / Nise Ed. 7 Bab 10.10",
        "description": "Kurva hubungan kuantitatif antara phase margin (derajat) terhadap rasio redaman zeta sistem orde-2 standar.",
    },
    {
        "filename": "uas_m03_bw_vs_zeta.png",
        "source_pdf": "10b_analysis_via_bodeplot.pdf",
        "page": 17,
        "dpi": 300,
        "bbox": [0.050, 0.020, 0.730, 0.980],
        "mask_page_rects": [
            [0.455, 0.955, 0.550, 1.000],
            [0.000, 0.880, 0.070, 1.000],
        ],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (10b, hlm. 17) / Nise Ed. 7 Gbr. 10.41",
        "description": "Grafik hasil kali bandwidth lup tertutup terhadap Ts, Tp, dan Tr sebagai fungsi rasio redaman zeta.",
    },
    {
        "filename": "uas_m03_bode_error_constants.png",
        "source_pdf": "10b_analysis_via_bodeplot.pdf",
        "page": 32,
        "dpi": 300,
        "bbox": [0.100, 0.045, 0.625, 0.950],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (10b, hlm. 32) / Nise Ed. 7 Bab 10.12",
        "description": "Pembacaan konstanta error steady-state Kp, Kv, dan Ka langsung dari asimtot frekuensi rendah diagram Bode.",
    },
    # --- MODUL 04: Pengenalan Sistem Kendali Digital, ZOH, & Transformasi-Z ---
    {
        "filename": "uas_m04_antenna_analog_digital.png",
        "source_pdf": "12_digitalcontrol_ztransform.pdf",
        "page": 2,
        "dpi": 300,
        "bbox": [0.015, 0.240, 0.985, 0.715],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (12, hlm. 2) / Nise Ed. 7 Gbr. 13.1",
        "description": "Konversi arsitektur sistem kendali posisi azimut antena dari pengendali analog menuju sistem kendali digital berbasis komputer dan ADC/DAC.",
    },
    {
        "filename": "uas_m04_adc_quantization.png",
        "source_pdf": "12_digitalcontrol_ztransform.pdf",
        "page": 6,
        "dpi": 300,
        "bbox": [0.050, 0.155, 0.935, 0.585],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (12, hlm. 6) / Nise Ed. 7 Gbr. 13.4",
        "description": "Tahapan konversi analog-ke-digital (ADC): sinyal analog kontinu, penahanan orde-nol (sample-and-hold) beserta kuantisasi, dan pengkodean biner.",
    },
    {
        "filename": "uas_m04_zoh_model.png",
        "source_pdf": "12_digitalcontrol_ztransform.pdf",
        "page": 10,
        "dpi": 300,
        "bbox": [0.185, 0.175, 0.810, 0.700],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (12, hlm. 10) / Nise Ed. 7 Gbr. 13.8",
        "description": "Pemodelan sampler ideal dan Zero-Order Hold (ZOH) yang merekonstruksi deretan impuls menjadi sinyal bertangga.",
    },
    {
        "filename": "uas_m04_aliasing.png",
        "source_pdf": "Extra_Digital_Control.pdf",
        "page": 9,
        "dpi": 300,
        "bbox": [0.220, 0.190, 0.735, 0.515],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (Extra Digital Control, hlm. 9)",
        "description": "Fenomena aliasing saat sinyal sinusoidal berfrekuensi tinggi s disampling terlalu lambat sehingga terbaca sebagai sinyal alias s_a berfrekuensi rendah.",
    },
    # --- MODUL 05: Kestabilan, Respons Transien Diskrit, & PID Digital ---
    {
        "filename": "uas_m05_sz_stability_map.png",
        "source_pdf": "13_digitalcontrol_2_stability.pdf",
        "page": 4,
        "dpi": 300,
        "bbox": [0.485, 0.420, 0.990, 0.915],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (13, hlm. 4) / Nise Ed. 7 Gbr. 13.14",
        "description": "Pemetaan daerah kestabilan dari belahan kiri bidang-s (LHP) ke interior lingkaran satuan |z| < 1 pada bidang-z melalui z = exp(sT).",
    },
    {
        "filename": "uas_m05_zplane_contours.png",
        "source_pdf": "13_digitalcontrol_2_stability.pdf",
        "page": 21,
        "dpi": 300,
        "bbox": [0.460, 0.015, 0.992, 0.935],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3015 ITB Dr. Carmadi Machbub (13, hlm. 21) / Nise Ed. 7 Gbr. 13.18",
        "description": "Peta kontur bidang-z yang menampilkan lingkaran konsentris Ts/T konstan, sinar radial Tp/T konstan, dan spiral logaritmik rasio redaman zeta konstan.",
    },
]


def trim_whitespace(img: Image.Image, pad_px: int = 20, threshold: int = 248) -> Image.Image:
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
    with tempfile.TemporaryDirectory(prefix="el3015_uas_materi_extract_") as tmpdir:
        tmp = Path(tmpdir)
        for idx, spec in enumerate(SPECS):
            pdf_path = pdf_dir / spec["source_pdf"]
            if not pdf_path.is_file():
                raise FileNotFoundError(f"Missing source PDF: {pdf_path}")

            page = int(spec["page"])
            dpi = int(spec["dpi"])
            prefix = tmp / f"fig{idx:02d}_p{page}"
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
            rendered = sorted(tmp.glob(f"fig{idx:02d}_p{page}-*.png"))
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
            print(f"  EXTRACTED {spec['filename']:34s} | {spec['source_pdf']:34s} p.{page:2d} | {dpi} DPI | {pw}x{ph} px")

    payload = {
        "modules": ["modul-01", "modul-02", "modul-03", "modul-04", "modul-05"],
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
            print(f"  VERIFIED {fname:34s} | p.{meta['page']:2d} | {dpi} DPI | {w}x{h} px | OK")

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
