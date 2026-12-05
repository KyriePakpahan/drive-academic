#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor for EL3016 UTS Textbook
Modules (Modul-01 through Modul-04).

Extracts crisp, watermark-free reference figures from Simon Haykin
(Communication Systems, 4th Ed.) and official ITB EL3016 lecture slides
(Kuliah 1, Kuliah 2e) in /tmp/sem6_sources/el3016/ into
assets/figures/uts_m*.png and writes provenance metadata to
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
HAYKIN_REL = "books/Communication Systems 4th Haykin.pdf"
KULIAH1_REL = "slides/Kuliah 1 Siskom AM.pdf"
KULIAH2E_REL = "slides/Kuliah 2e Siskom Super Heterodyne Receiver.pdf"

SPECS = [
    # Modul 01 (3 figures)
    {
        "filename": "uts_m01_am_overmod.png",
        "source_pdf": HAYKIN_REL,
        "page": 112,
        "dpi": 300,
        "bbox": [0.145, 0.060, 0.945, 0.464],
        "pad_px": 18,
        "citation": "Sumber: Simon Haykin, Communication Systems, 4th Ed., Fig. 2.3(a)--(c), hlm. 91",
        "description": "Perbandingan gelombang Full AM normal (|k_a m(t)| < 1) terhadap overmodulation (|k_a m(t)| > 1) yang menimbulkan pembalikan fasa.",
    },
    {
        "filename": "uts_m01_env_smoothing.png",
        "source_pdf": KULIAH1_REL,
        "page": 41,
        "dpi": 300,
        "bbox": [0.030, 0.395, 0.940, 0.975],
        "pad_px": 18,
        "citation": "Sumber: Slide Kuliah 1 EL3016 Sistem Komunikasi STEI-ITB (Emir M. Husni), hlm. 41",
        "description": "Operasi sinyal besar detektor selubung: penyearahan setengah gelombang dan perataan RC untuk m <= 1 dibanding distorsi saat m > 1.",
    },
    {
        "filename": "uts_m01_superhet_image.png",
        "source_pdf": KULIAH2E_REL,
        "page": 4,
        "dpi": 300,
        "bbox": [0.100, 0.125, 0.890, 0.580],
        "pad_px": 18,
        "citation": "Sumber: Slide Kuliah 2e EL3016 Sistem Komunikasi ITB (Superheterodyne Receiver Handout), hlm. 4",
        "description": "Ilustrasi masalah frekuensi bayangan (image frequency) pada penerima Superheterodyne untuk injeksi sisi bawah (low-side) dan sisi atas (high-side).",
    },
    # Modul 02 (2 figures)
    {
        "filename": "uts_m02_fm_spectra_bessel.png",
        "source_pdf": HAYKIN_REL,
        "page": 137,
        "dpi": 300,
        "bbox": [0.270, 0.055, 0.820, 0.672],
        "pad_px": 18,
        "citation": "Sumber: Simon Haykin, Communication Systems, 4th Ed., Fig. 2.24(a)--(c), hlm. 116",
        "description": "Spektrum amplitudo diskret sinyal FM ternormalisasi untuk beta = 1,0; 2,0; dan 5,0 pada frekuensi pesan tetap dan deviasi meningkat.",
    },
    {
        "filename": "uts_m02_universal_bw.png",
        "source_pdf": HAYKIN_REL,
        "page": 140,
        "dpi": 300,
        "bbox": [0.215, 0.062, 0.865, 0.355],
        "pad_px": 18,
        "citation": "Sumber: Simon Haykin, Communication Systems, 4th Ed., Fig. 2.26, hlm. 119",
        "description": "Kurva universal rasio lebar pita 1% ternormalisasi B_T / Delta f terhadap indeks modulasi beta atau rasio deviasi D pada sistem FM.",
    },
    # Modul 03 (2 figures)
    {
        "filename": "uts_m03_nb_noise_iq.png",
        "source_pdf": HAYKIN_REL,
        "page": 86,
        "dpi": 300,
        "bbox": [0.205, 0.722, 0.875, 0.918],
        "pad_px": 18,
        "citation": "Sumber: Simon Haykin, Communication Systems, 4th Ed., Fig. 1.19(a)--(b), hlm. 65",
        "description": "Skema ekstraksi (analyzer) dan sintesis (synthesizer) komponen sefasa n_I(t) serta kuadratur n_Q(t) dari proses narrowband noise.",
    },
    {
        "filename": "uts_m03_nb_noise_polar.png",
        "source_pdf": HAYKIN_REL,
        "page": 89,
        "dpi": 300,
        "bbox": [0.285, 0.060, 0.790, 0.272],
        "pad_px": 18,
        "citation": "Sumber: Simon Haykin, Communication Systems, 4th Ed., Fig. 1.21(a)--(b), hlm. 68",
        "description": "Geometri transformasi koordinat Kartesius (n_I, n_Q) ke polar selubung-fasa (r, psi) dalam penurunan distribusi Rayleigh narrowband noise.",
    },
    # Modul 04 (2 figures)
    {
        "filename": "uts_m04_fm_clicks.png",
        "source_pdf": HAYKIN_REL,
        "page": 171,
        "dpi": 300,
        "bbox": [0.220, 0.064, 0.855, 0.412],
        "pad_px": 18,
        "citation": "Sumber: Simon Haykin, Communication Systems, 4th Ed., Fig. 2.44(a)--(b), hlm. 150",
        "description": "Loncatan fasa +-2*pi pada theta(t) dan pulsa impuls click noise pada d theta/dt yang memicu efek ambang (FM threshold effect).",
    },
    {
        "filename": "uts_m04_pre_de_emphasis.png",
        "source_pdf": HAYKIN_REL,
        "page": 177,
        "dpi": 300,
        "bbox": [0.225, 0.758, 0.865, 0.915],
        "pad_px": 18,
        "citation": "Sumber: Simon Haykin, Communication Systems, 4th Ed., Fig. 2.50(a)--(b), hlm. 156",
        "description": "Realisasi rangkaian RC-penguat filter pre-emphasis pemancar dan filter RC de-emphasis penerima pada sistem siaran FM.",
    },
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--verify",
        action="store_true",
        help="Verify PROVENANCE_uts_materi.json and extracted PNGs (>= 300 DPI).",
    )
    ap.add_argument(
        "--pdf-dir",
        type=Path,
        default=DEFAULT_PDF_DIR,
        help="Root directory containing EL3016 source PDFs.",
    )
    args = ap.parse_args()

    if args.verify:
        verify_provenance_files([PROVENANCE_PATH])
    else:
        extract_specs(SPECS, PROVENANCE_PATH, module_label="uts-materi-01-to-04", pdf_dir=args.pdf_dir)
        verify_provenance_files([PROVENANCE_PATH])


if __name__ == "__main__":
    main()
