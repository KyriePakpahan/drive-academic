#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor & provenance verifier
for EL3017 UAS Modul-02, Modul-04, and Modul-05.

Extracts clean, watermark-free regions from official EL3017 lecture slides
(/tmp/sem6_sources/el3017/STE_08..STE_13) into assets/figures/m02_*..m05_*.png
and records full provenance in assets/PROVENANCE_m02_m05.json.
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
PROVENANCE_PATH = ASSETS_DIR / "PROVENANCE_m02_m05.json"

DEFAULT_PDF_DIR = Path("/tmp/sem6_sources/el3017")

SPECS = [
    # --- MODUL 02: STE_08 Analisis Hubung Singkat ---
    {
        "filename": "m02_dc_offset_3ph.png",
        "source_pdf": "STE_08_Analisis-Hubung-Singkat_WM.pdf",
        "page": 6,
        "dpi": 300,
        "bbox": [0.576, 0.105, 0.942, 0.992],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-08, hlm. 6)",
        "description": "Gelombang transien arus hubung singkat tiga fasa asimetris dengan komponen DC offset pada fasa a, b, dan c.",
    },
    {
        "filename": "m02_ac_envelopes.png",
        "source_pdf": "STE_08_Analisis-Hubung-Singkat_WM.pdf",
        "page": 7,
        "dpi": 300,
        "bbox": [0.495, 0.165, 0.975, 0.875],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-08, hlm. 7)",
        "description": "Tiga periode peluruhan komponen AC simetris arus hubung singkat (subtransien, transien, dan steady-state).",
    },
    {
        "filename": "m02_sym_comp_phasors.png",
        "source_pdf": "STE_08_Analisis-Hubung-Singkat_WM.pdf",
        "page": 31,
        "dpi": 300,
        "bbox": [0.032, 0.130, 0.960, 0.748],
        "mask_page_rects": [
            [0.565, 0.390, 0.618, 0.565],
            [0.140, 0.640, 0.565, 0.748],
        ],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-08, hlm. 31)",
        "description": "Penguraian fasor tiga fasa tak seimbang menjadi komponen simetris urutan positif, negatif, dan nol.",
    },
    # --- MODUL 04: STE_09 Sistem Proteksi ---
    {
        "filename": "m04_protection_zones.png",
        "source_pdf": "STE_09_Sistem-Proteksi.pdf",
        "page": 9,
        "dpi": 300,
        "bbox": [0.000, 0.640, 1.000, 0.922],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman / GE Multilin (STE-09, hlm. 9)",
        "description": "Arsitektur zona proteksi tumpang-tindih (generator-trafo, transformator, bus, saluran transmisi, dan motor).",
    },
    {
        "filename": "m04_ieee_c37_2_table.png",
        "source_pdf": "STE_09_Sistem-Proteksi.pdf",
        "page": 11,
        "dpi": 300,
        "bbox": [0.016, 0.016, 0.608, 0.975],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-09, hlm. 11)",
        "description": "Daftar kode fungsi perangkat proteksi standar IEEE C37.2 (21, 50, 51, 67, 81, 87, dan lainnya).",
    },
    {
        "filename": "m04_tcc_sel_curves.png",
        "source_pdf": "STE_09_Sistem-Proteksi.pdf",
        "page": 34,
        "dpi": 300,
        "bbox": [0.195, 0.006, 0.775, 0.928],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman / SEL Protection Basics 2013 (STE-09, hlm. 34)",
        "description": "Perbandingan kurva waktu-arus standar (Moderately Inverse, Inverse, Very Inverse, Extremely Inverse) pada TDS = 1.",
    },
    {
        "filename": "m04_distance_zones.png",
        "source_pdf": "STE_09_Sistem-Proteksi.pdf",
        "page": 41,
        "dpi": 300,
        "bbox": [0.425, 0.125, 0.985, 0.428],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-09, hlm. 41)",
        "description": "Karakteristik waktu bertingkat Zona 1, Zona 2, dan Zona 3 pada koordinasi rele jarak (21).",
    },
    # --- MODUL 05: STE_10 SCADA, STE_12 Smart Grid, STE_13 PV & Wind ---
    {
        "filename": "m05_scada_plc_rtu.png",
        "source_pdf": "STE_10_SCADA_WM.pdf",
        "page": 9,
        "dpi": 300,
        "bbox": [0.562, 0.396, 0.918, 0.838],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman / Schneider Electric (STE-10, hlm. 9)",
        "description": "Arsitektur ruang kendali SCADA (HMI dan SCADA Server) yang terhubung ke PLC industri dan RTU gardu.",
    },
    {
        "filename": "m05_smartgrid_arch.png",
        "source_pdf": "STE_12_Smart-Grid.pdf",
        "page": 12,
        "dpi": 300,
        "bbox": [0.012, 0.145, 0.996, 0.922],
        "mask_page_rects": [
            [0.940, 0.900, 1.000, 1.000],
        ],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman / R. Baldick 2019 (STE-12, hlm. 12)",
        "description": "Arsitektur konseptual Smart Grid dengan lapisan aliran daya listrik dan lapisan komunikasi ICT dua arah.",
    },
    {
        "filename": "m05_microgrid_arch.png",
        "source_pdf": "STE_12_Smart-Grid.pdf",
        "page": 3,
        "dpi": 300,
        "bbox": [0.530, 0.195, 0.930, 0.780],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman / R. H. Lasseter 2002 (STE-12, hlm. 3)",
        "description": "Arsitektur Microgrid yang memuat Energy Manager, Power Flow Controller, dan Main Separation Device.",
    },
    {
        "filename": "m05_pv_indonesia_map.png",
        "source_pdf": "STE_13_Spatial-Planning-PV.pdf",
        "page": 18,
        "dpi": 300,
        "bbox": [0.080, 0.318, 0.602, 0.778],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. J. Furqani & Dr. Fathin S. Rahman / Solargis (STE-13 PV, hlm. 18)",
        "description": "Peta potensi daya fotovoltaik (PVOUT harian dan tahunan) wilayah Indonesia berdasarkan Global Solar Atlas.",
    },
    {
        "filename": "m05_wind_atlas_id.png",
        "source_pdf": "STE_13_Wind-Energy-Assessment.pdf",
        "page": 5,
        "dpi": 300,
        "bbox": [0.045, 0.195, 0.958, 0.865],
        "mask_page_rects": [
            [0.045, 0.600, 0.160, 0.865],
        ],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman / Global Wind Atlas (STE-13 Wind, hlm. 5)",
        "description": "Peta kecepatan angin rata-rata Indonesia (Wind Atlas) beserta diagram wind frequency rose.",
    },
    {
        "filename": "m05_wind_weibull_power.png",
        "source_pdf": "STE_13_Wind-Energy-Assessment.pdf",
        "page": 13,
        "dpi": 300,
        "bbox": [0.126, 0.195, 0.958, 0.865],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman / IRENA & Enercon 2014 (STE-13 Wind, hlm. 13)",
        "description": "Distribusi kecepatan angin Weibull (k = 1,25 dan k = 3) berdampingan dengan kurva daya turbin Enercon E82.",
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
    with tempfile.TemporaryDirectory(prefix="el3017_m02_m05_extract_") as tmpdir:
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
            print(f"  EXTRACTED {spec['filename']:30s} | {spec['source_pdf']:38s} p.{page:2d} | {dpi} DPI | {pw}x{ph} px")

    payload = {
        "modules": ["modul-02", "modul-04", "modul-05"],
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
            print(f"  VERIFIED {fname:30s} | p.{meta['page']:2d} | {dpi} DPI | {w}x{h} px | OK")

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
