#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor for EL3015 UTS Textbook
Modules (Modul-01 through Modul-05).

Extracts crisp, watermark-free reference figures from Norman S. Nise
(Control Systems Engineering, 7th Ed.) in /tmp/sem6_sources/el3015/nise/
into assets/figures/uts_m*.png and writes provenance metadata to
assets/PROVENANCE_uts_materi.json.
"""
import argparse
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
from extract_ref_figures import (  # noqa: E402
    ASSETS_DIR,
    DEFAULT_PDF_DIR,
    extract_specs,
    verify_provenance_files,
)

PROVENANCE_PATH = ASSETS_DIR / "PROVENANCE_uts_materi.json"
NISE_REL = "nise/Nise_Control_Systems_Engineering.pdf"

SPECS = [
    # Modul 01 (3 figures)
    {
        "filename": "uts_m01_antenna_azimuth.png",
        "source_pdf": NISE_REL,
        "page": 32,
        "dpi": 300,
        "bbox": [0.310, 0.135, 0.825, 0.832],
        "pad_px": 18,
        "citation": "Sumber: Norman S. Nise, Control Systems Engineering, 7th Ed., Fig. 1.8(a)--(c), hlm. 12",
        "description": "Tata letak fisik, mekanisme roda gigi-motor-potensiometer, dan skematik lengkap sistem kendali posisi azimut antena.",
    },
    {
        "filename": "uts_m01_gear_train.png",
        "source_pdf": NISE_REL,
        "page": 96,
        "dpi": 300,
        "bbox": [0.180, 0.580, 0.785, 0.742],
        "pad_px": 18,
        "citation": "Sumber: Norman S. Nise, Control Systems Engineering, 7th Ed., Fig. 2.32, hlm. 76",
        "description": "Kereta roda gigi bertingkat (gear train) beserta model inersia dan redaman ekuivalen terefleksi pada poros masukan.",
    },
    {
        "filename": "uts_m01_motor_torque_speed.png",
        "source_pdf": NISE_REL,
        "page": 101,
        "dpi": 300,
        "bbox": [0.618, 0.122, 0.892, 0.330],
        "pad_px": 18,
        "citation": "Sumber: Norman S. Nise, Control Systems Engineering, 7th Ed., Fig. 2.38, hlm. 81",
        "description": "Kurva karakteristik linear torka terhadap kecepatan sudut servomotor DC kendali jangkar pada variasi tegangan Ea.",
    },
    # Modul 02 (2 figures)
    {
        "filename": "uts_m02_antenna_funcblock.png",
        "source_pdf": NISE_REL,
        "page": 33,
        "dpi": 300,
        "bbox": [0.175, 0.118, 0.710, 0.326],
        "pad_px": 18,
        "citation": "Sumber: Norman S. Nise, Control Systems Engineering, 7th Ed., Fig. 1.8(d), hlm. 13",
        "description": "Diagram blok fungsional sistem kendali posisi azimut antena yang memetakan subsistem fisik ke sinyal kendali.",
    },
    {
        "filename": "uts_m02_mason_sfg_ref.png",
        "source_pdf": NISE_REL,
        "page": 271,
        "dpi": 300,
        "bbox": [0.475, 0.595, 0.892, 0.715],
        "mask_page_rects": [[0.470, 0.592, 0.715, 0.616]],
        "pad_px": 18,
        "citation": "Sumber: Norman S. Nise, Control Systems Engineering, 7th Ed., Fig. 5.20, hlm. 251",
        "description": "Contoh graf aliran sinyal (Signal Flow Graph) multiloop dengan jalur paralel dan pasangan lup tak bersentuhan.",
    },
    # Modul 03 (2 figures)
    {
        "filename": "uts_m03_normalized_tr.png",
        "source_pdf": NISE_REL,
        "page": 197,
        "dpi": 300,
        "bbox": [0.168, 0.184, 0.665, 0.440],
        "pad_px": 18,
        "citation": "Sumber: Norman S. Nise, Control Systems Engineering, 7th Ed., Fig. 4.16, hlm. 177",
        "description": "Kurva dan tabel waktu naik ternormalisasi (omega_n * Tr) terhadap rasio redaman zeta pada sistem orde dua underdamped.",
    },
    {
        "filename": "uts_m03_pole_motion_step.png",
        "source_pdf": NISE_REL,
        "page": 199,
        "dpi": 300,
        "bbox": [0.172, 0.112, 0.660, 0.555],
        "pad_px": 18,
        "citation": "Sumber: Norman S. Nise, Control Systems Engineering, 7th Ed., Fig. 4.19(a)--(c), hlm. 179",
        "description": "Evolusi respons tangga sistem orde dua terhadap pergerakan pole pada garis sigma konstan, omega_d konstan, dan zeta konstan.",
    },
    # Modul 04 (2 figures)
    {
        "filename": "uts_m04_stability_poles.png",
        "source_pdf": NISE_REL,
        "page": 322,
        "dpi": 300,
        "bbox": [0.320, 0.110, 0.835, 0.614],
        "pad_px": 18,
        "citation": "Sumber: Norman S. Nise, Control Systems Engineering, 7th Ed., Fig. 6.1(a)--(b), hlm. 302",
        "description": "Perbandingan peta pole bidang-s dan respons tangga sistem stabil (pole LHP) versus tidak stabil (pole RHP).",
    },
    {
        "filename": "uts_m04_sse_step_ramp.png",
        "source_pdf": NISE_REL,
        "page": 358,
        "dpi": 300,
        "bbox": [0.365, 0.110, 0.805, 0.555],
        "pad_px": 18,
        "citation": "Sumber: Norman S. Nise, Control Systems Engineering, 7th Ed., Fig. 7.2(a)--(b), hlm. 338",
        "description": "Interpretasi geometris error steady-state terhadap masukan tangga (step) dan masukan ramp.",
    },
    # Modul 05 (1 figure)
    {
        "filename": "uts_m05_departure_arrival.png",
        "source_pdf": NISE_REL,
        "page": 421,
        "dpi": 300,
        "bbox": [0.190, 0.110, 0.640, 0.668],
        "pad_px": 18,
        "citation": "Sumber: Norman S. Nise, Control Systems Engineering, 7th Ed., Fig. 8.15(a)--(b), hlm. 401",
        "description": "Geometri penjumlahan sudut vektor pole-zero pada bidang-s untuk menghitung sudut keberangkatan dan sudut kedatangan Root Locus.",
    },
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="Verify PROVENANCE_uts_materi.json and extracted PNGs (>= 300 DPI).")
    ap.add_argument("--pdf-dir", type=Path, default=DEFAULT_PDF_DIR, help="Root directory containing EL3015 source PDFs.")
    args = ap.parse_args()

    if args.verify:
        verify_provenance_files([PROVENANCE_PATH])
    else:
        extract_specs(SPECS, PROVENANCE_PATH, module_label="uts-materi-01-to-05", pdf_dir=args.pdf_dir)
        verify_provenance_files([PROVENANCE_PATH])


if __name__ == "__main__":
    main()
