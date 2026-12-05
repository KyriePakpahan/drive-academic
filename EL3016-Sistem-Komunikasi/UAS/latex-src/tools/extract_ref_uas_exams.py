#!/usr/bin/env python3
"""
Extract >= 300 DPI reference figures for EL3016 UAS Exam Banks & Summary
and register them in assets/PROVENANCE_uas_exams.json.

Supports `--verify` to validate all extracted assets and provenance metadata.
"""
import argparse
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
from extract_ref_figures import ASSETS_DIR, extract_specs, verify_provenance_files  # noqa: E402

PROVENANCE_PATH = ASSETS_DIR / "PROVENANCE_uas_exams.json"

SPECS = [
    {
        "filename": "uas_ex01_qz_table.png",
        "source_pdf": "slides/Qz Table.pdf",
        "page": 1,
        "dpi": 300,
        "bbox": [0.10, 0.04, 0.89, 0.89],
        "pad_px": 20,
        "citation": "Sumber: Grafik Resmi Fungsi Q(z) EL3016 Sistem Komunikasi STEI ITB (Qz Table.pdf, hlm. 1).",
        "description": "Kurva resmi fungsi ekor Gaussian Q(z) untuk rentang z = 0..7 dan Q(z) = 10^0..10^-10.",
    },
    {
        "filename": "uas_ex02_nguyen_fig8_19_qam_arch.png",
        "source_pdf": "books/A First Course in Digital Communications_0521876133_.pdf",
        "page": 337,
        "dpi": 300,
        "bbox": [0.21, 0.39, 0.88, 0.88],
        "pad_px": 20,
        "citation": "Sumber: H. H. Nguyen & E. Shwedyk, A First Course in Digital Communications (Cambridge Univ. Press, 2009), Fig. 8.19, hlm. 319 (PDF hlm. 337).",
        "description": "Implementasi modulator dan demodulator korelator I/Q untuk modulasi M-QAM persegi.",
    },
    {
        "filename": "uas_ex03_nguyen_fig8_26_bw_plane.png",
        "source_pdf": "books/A First Course in Digital Communications_0521876133_.pdf",
        "page": 348,
        "dpi": 300,
        "bbox": [0.30, 0.075, 0.82, 0.38],
        "pad_px": 20,
        "citation": "Sumber: H. H. Nguyen & E. Shwedyk, A First Course in Digital Communications (Cambridge Univ. Press, 2009), Fig. 8.26, hlm. 330 (PDF hlm. 348).",
        "description": "Bidang efisiensi bandwidth (r_b/W terhadap E_b/N_0 pada P_s = 10^-5) untuk ASK, PSK, QAM, FSK, dan batas kapasitas Shannon.",
    },
    {
        "filename": "uas_ex04_sklar_fig2_23_psd.png",
        "source_pdf": "books/Bernard.Sklar - Digital Communications Fundamentas And Applications 2nd Edition.pdf",
        "page": 113,
        "dpi": 300,
        "bbox": [0.08, 0.03, 0.96, 0.415],
        "pad_px": 20,
        "citation": "Sumber: B. Sklar, Digital Communications: Fundamentals and Applications, 2nd Ed. (Prentice Hall, 2001), Fig. 2.23, hlm. 90 (PDF hlm. 113).",
        "description": "Perbandingan rapat spektral daya (PSD) ternormalisasi untuk berbagai gelombang line coding PCM (NRZ, Bi-phase/Manchester, Duobinary, Delay, Dicode).",
    },
]


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract or verify EL3016 UAS Exam Bank reference figures.")
    ap.add_argument("--verify", action="store_true", help="Verify extracted figures and PROVENANCE_uas_exams.json.")
    args = ap.parse_args()
    if args.verify:
        verify_provenance_files([PROVENANCE_PATH])
    else:
        extract_specs(SPECS, PROVENANCE_PATH, module_label="EL3016-UAS-EXAMS")
        verify_provenance_files([PROVENANCE_PATH])


if __name__ == "__main__":
    main()
