#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor & provenance verifier
for EL3016 UTS Exam Banks (bank-soal-01.tex & bank-soal-02.tex).

Extracts the official FM Universal Bandwidth Curve reference figure from the
ITB EL3016 Kuis 1 2024/2025 paper (which matches Haykin Fig. 2.19 and supplies
the uncropped horizontal axis missing in the UTS 2025 scan) into
assets/figures/uts_ex_*.png and records full provenance in
assets/PROVENANCE_uts_exams.json.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
from extract_ref_figures import (  # noqa: E402
    ASSETS_DIR,
    DEFAULT_PDF_DIR,
    extract_specs,
    verify_provenance_files,
)

PROVENANCE_PATH = ASSETS_DIR / "PROVENANCE_uts_exams.json"

SPECS = [
    {
        "filename": "uts_ex_universal_curve.png",
        "source_pdf": "kuis/[Soal]2025_Kuis1_Siskom.pdf",
        "page": 1,
        "dpi": 300,
        "bbox": [0.310, 0.550, 0.715, 0.765],
        "pad_px": 22,
        "citation": "Sumber: Naskah Resmi Kuis 1 EL3016 ITB 2024/2025 ([Soal]2025_Kuis1_Siskom.pdf, hlm. 1; adaptasi Kurva Universal Haykin Ed. 4)",
        "description": "Kurva Universal rasio lebar pita FM B_T/Delta f terhadap indeks modulasi beta (0,1 hingga 40) kriteria 1% Bessel.",
    },
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="Verify extracted UTS exam figures and PROVENANCE_uts_exams.json.")
    ap.add_argument("--pdf-dir", type=Path, default=DEFAULT_PDF_DIR, help="Source PDF root directory.")
    args = ap.parse_args()

    if args.verify:
        verify_provenance_files([PROVENANCE_PATH])
        return

    extract_specs(SPECS, PROVENANCE_PATH, module_label="EL3016 UTS Exam Banks", pdf_dir=args.pdf_dir)
    verify_provenance_files([PROVENANCE_PATH])


if __name__ == "__main__":
    main()
