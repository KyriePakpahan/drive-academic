#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor & provenance verifier
for EL3015 UTS Exam Banks (bank-soal-01.tex & bank-soal-02.tex).

Extracts physical system illustrations from official ITB EL3015 UTS exam papers
(/tmp/sem6_sources/el3015/uts/) into assets/figures/uts_ex_*.png and records
full provenance in assets/PROVENANCE_uts_exams.json.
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
        "filename": "uts_ex_uts2021_belt_printer.png",
        "source_pdf": "uts/2021_UTSGenap2_EL3015.pdf",
        "page": 1,
        "dpi": 300,
        "bbox": [0.220, 0.495, 0.865, 0.718],
        "pad_px": 22,
        "citation": "Sumber: Naskah Resmi Ujian 1 EL3015 ITB 2020/2021 (2021_UTSGenap2_EL3015.pdf, hlm. 1)",
        "description": "Skema fisik mekanisme kendali belt printer (motor, pulley, pegas belt, massa m, sensor, dan pengendali).",
    },
    {
        "filename": "uts_ex_uts2025_f4c_phantom.png",
        "source_pdf": "uts/2025_UTSGenap_EL3015.pdf",
        "page": 2,
        "dpi": 300,
        "bbox": [0.085, 0.105, 0.485, 0.215],
        "mask_page_rects": [[0.415, 0.186, 0.485, 0.205]],
        "pad_px": 22,
        "citation": "Sumber: Naskah Resmi UTS EL3015 ITB 2024/2025 (2025_UTSGenap_EL3015.pdf, hlm. 2)",
        "description": "Ilustrasi fisik kendali sudut pitch (pitch up dan pitch down) pesawat McDonnell F-4C Phantom melalui defleksi elevator.",
    },
    {
        "filename": "uts_ex_uts2026_robot_arm.png",
        "source_pdf": "uts/2026_UTSGenap_EL3015.pdf",
        "page": 1,
        "dpi": 300,
        "bbox": [0.175, 0.365, 0.855, 0.488],
        "pad_px": 22,
        "citation": "Sumber: Naskah Resmi UTS EL3015 ITB 2025/2026 (2026_UTSGenap_EL3015.pdf, hlm. 1)",
        "description": "Ilustrasi fisik sistem robot lengan tunggal 1-DoF digerakkan motor DC melalui transmisi roda gigi N1:N2.",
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

    extract_specs(SPECS, PROVENANCE_PATH, module_label="EL3015 UTS Exam Banks", pdf_dir=args.pdf_dir)
    verify_provenance_files([PROVENANCE_PATH])


if __name__ == "__main__":
    main()
