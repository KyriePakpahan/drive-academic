#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor & provenance verifier
for EL3016 Sistem Komunikasi UAS Textbook Modules (modul-01.tex .. modul-05.tex).

Extracts crisp, watermark-free regions from official ITB EL3016 lecture slides
(Kuliah 3d..6f) and primary textbook Nguyen & Shwedyk ("A First Course in
Digital Communications") in /tmp/sem6_sources/el3016/ into
assets/figures/uas_m01_*.png .. uas_m05_*.png and records full provenance in
assets/PROVENANCE_uas_materi.json.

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

DEFAULT_SOURCE_ROOT = Path("/tmp/sem6_sources/el3016")

SPECS = [
    # --- MODUL 01: Variabel Acak Gaussian, Fungsi Q, dan Deteksi Ambang AWGN ---
    {
        "filename": "uas_m01_gaussian_area.png",
        "subdir": "slides",
        "source_pdf": "Kuliah 3d Siskom Gaussian Distribution & BER.pdf",
        "page": 7,
        "dpi": 300,
        "bbox": [0.055, 0.185, 0.920, 0.915],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3016 ITB (Kuliah 3d: Gaussian Distribution & BER, hlm. 7)",
        "description": "Luas daerah di bawah PDF Gaussian baku dalam rentang +/-1 sigma (68%), +/-2 sigma (95%), dan +/-3 sigma (99,7%).",
    },
    {
        "filename": "uas_m01_demod_detect.png",
        "subdir": "slides",
        "source_pdf": "Kuliah 4d Baseband Receiver.pdf",
        "page": 4,
        "dpi": 300,
        "bbox": [0.050, 0.115, 0.955, 0.575],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3016 ITB (Kuliah 4d, hlm. 4) / Bernard Sklar Ed. 2 Gambar 3.1",
        "description": "Dua tahap dasar penerima digital di kanal AWGN: demodulasi & sampling serta deteksi pembanding ambang.",
    },
    # --- MODUL 02: Ortogonalisasi Gram-Schmidt dan Representasi Signal Space ---
    {
        "filename": "uas_m02_signal_projection.png",
        "subdir": "books",
        "source_pdf": "A First Course in Digital Communications_0521876133_.pdf",
        "page": 191,
        "dpi": 300,
        "bbox": [0.390, 0.695, 0.705, 0.900],
        "pad_px": 22,
        "citation": "Sumber: Ha H. Nguyen & Ed Shwedyk, A First Course in Digital Communications (hlm. 173, Gbr. 5.2)",
        "description": "Interpretasi geometris proyeksi dua sinyal s1(t) dan s2(t) ke pasangan basis ortonormal phi1(t) dan phi2(t).",
    },
    {
        "filename": "uas_m02_gram_schmidt_tri.png",
        "subdir": "books",
        "source_pdf": "A First Course in Digital Communications_0521876133_.pdf",
        "page": 198,
        "dpi": 300,
        "bbox": [0.320, 0.300, 0.805, 0.625],
        "pad_px": 22,
        "citation": "Sumber: Ha H. Nguyen & Ed Shwedyk, A First Course in Digital Communications (hlm. 180, Gbr. 5.10)",
        "description": "Contoh ortogonalisasi Gram-Schmidt pasangan pulsa persegi dan pulsa segitiga menjadi fungsi basis ortonormal phi1(t) dan phi2(t).",
    },
    # --- MODUL 03: Penerima Optimum, Correlator, Matched Filter, & BER ---
    {
        "filename": "uas_m03_decision_regions.png",
        "subdir": "books",
        "source_pdf": "A First Course in Digital Communications_0521876133_.pdf",
        "page": 206,
        "dpi": 300,
        "bbox": [0.365, 0.080, 0.765, 0.292],
        "pad_px": 22,
        "citation": "Sumber: Ha H. Nguyen & Ed Shwedyk, A First Course in Digital Communications (hlm. 188, Gbr. 5.14)",
        "description": "Partisi ruang sinyal dua dimensi oleh garis bisektor tegak lurus menjadi daerah keputusan untuk s1(t) dan s2(t).",
    },
    {
        "filename": "uas_m03_correlator_impl.png",
        "subdir": "slides",
        "source_pdf": "Kuliah 4e Optimum Receiver dist.pdf",
        "page": 10,
        "dpi": 300,
        "bbox": [0.145, 0.148, 0.855, 0.925],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3016 ITB (Kuliah 4e, hlm. 10) / Nguyen & Shwedyk Bab 5",
        "description": "Implementasi penerima korelator dalam bentuk jarak Euclidean minimum (atas) dan hasil kali titik plus bias energi/priori (bawah).",
    },
    {
        "filename": "uas_m03_one_mf_rotation.png",
        "subdir": "slides",
        "source_pdf": "Kuliah 4e Optimum Receiver dist.pdf",
        "page": 18,
        "dpi": 300,
        "bbox": [0.235, 0.245, 0.765, 0.915],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3016 ITB (Kuliah 4e, hlm. 18) / Nguyen & Shwedyk Bab 5",
        "description": "Rotasi basis ortonormal sebesar sudut theta sehingga dua sinyal biner dapat dideteksi memakai satu korelator atau matched filter tunggal.",
    },
    # --- MODUL 04: Formatting, Line Coding, dan Transmisi Baseband Biner ---
    {
        "filename": "uas_m04_line_codes_summary.png",
        "subdir": "slides",
        "source_pdf": "Kuliah 5a Formatting and Line Coding.pdf",
        "page": 66,
        "dpi": 300,
        "bbox": [0.045, 0.105, 0.950, 0.896],
        "pad_px": 18,
        "citation": "Sumber: Slide Kuliah EL3016 ITB (Kuliah 5a: Formatting and Line Coding, hlm. 66)",
        "description": "Ringkasan perbandingan bentuk gelombang dan aturan pengodean keluarga line codes NRZ, RZ, AMI, Bi-phase (Manchester), dan Delay Modulation.",
    },
    {
        "filename": "uas_m04_eye_diagrams.png",
        "subdir": "books",
        "source_pdf": "A First Course in Digital Communications_0521876133_.pdf",
        "page": 369,
        "dpi": 300,
        "bbox": [0.290, 0.078, 0.805, 0.715],
        "mask_page_rects": [
            [0.100, 0.375, 0.850, 0.405],
        ],
        "pad_px": 20,
        "citation": "Sumber: Ha H. Nguyen & Ed Shwedyk, A First Course in Digital Communications (hlm. 351, Gbr. 9.11--9.12)",
        "description": "Perbandingan eye diagram bebas AWGN: filter lolos rendah ideal sinc (atas) versus filter raised-cosine dengan roll-off 0,35 (bawah).",
    },
    # --- MODUL 05: Modulasi Bandpass Biner & Pengantar M-ary ---
    {
        "filename": "uas_m05_binary_passband_waves.png",
        "subdir": "slides",
        "source_pdf": "Kuliah 6c Bandpass Modulation cont dist.pdf",
        "page": 2,
        "dpi": 300,
        "bbox": [0.105, 0.145, 0.885, 0.910],
        "mask_page_rects": [
            [0.850, 0.815, 1.000, 0.950],
        ],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3016 ITB (Kuliah 6c, hlm. 2) / Ha H. Nguyen",
        "description": "Contoh gelombang termodulasi bandpass biner BASK, BPSK, dan BFSK untuk deretan bit biner yang sama.",
    },
    {
        "filename": "uas_m05_qpsk_receiver.png",
        "subdir": "slides",
        "source_pdf": "Kuliah 6c Bandpass Modulation cont dist.pdf",
        "page": 20,
        "dpi": 300,
        "bbox": [0.155, 0.145, 0.855, 0.765],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3016 ITB (Kuliah 6c, hlm. 20) / Ha H. Nguyen",
        "description": "Implementasi penerima koheren QPSK yang terurai menjadi dua cabang detektor BPSK independen pada kanal in-phase dan quadrature.",
    },
    {
        "filename": "uas_m05_power_bw_plane.png",
        "subdir": "slides",
        "source_pdf": "Kuliah 6f Mary Modulation dist.pdf",
        "page": 39,
        "dpi": 300,
        "bbox": [0.160, 0.175, 0.840, 0.912],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3016 ITB (Kuliah 6f, hlm. 39) / Nguyen & Shwedyk Bab 8",
        "description": "Bidang efisiensi daya vs efisiensi lebar pita (Power-Bandwidth Plane) pada P_e = 10^-5 untuk keluarga PSK, QAM, dan FSK beserta batas Shannon -1,6 dB.",
    },
]


def trim_whitespace(img: Image.Image, pad_px: int = 20) -> Image.Image:
    bg = Image.new(img.mode, img.size, (255, 255, 255))
    diff = ImageChops.difference(img, bg)
    bbox = diff.getbbox()
    if not bbox:
        return img
    x0, y0, x1, y1 = bbox
    cropped = img.crop((x0, y0, x1, y1))
    out = Image.new(img.mode, (cropped.width + 2 * pad_px, cropped.height + 2 * pad_px), (255, 255, 255))
    out.paste(cropped, (pad_px, pad_px))
    return out


def extract_all(source_root: Path) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    provenance_figures: dict[str, dict] = {}

    with tempfile.TemporaryDirectory(prefix="el3016_uas_ref_") as tmpdir:
        tmp = Path(tmpdir)
        for idx, spec in enumerate(SPECS, start=1):
            pdf_path = source_root / spec["subdir"] / spec["source_pdf"]
            if not pdf_path.is_file():
                sys.exit(f"FAIL: Source PDF not found: {pdf_path}")

            page = int(spec["page"])
            dpi = int(spec.get("dpi", 300))
            prefix = tmp / f"fig{idx:02d}_p{page}"
            subprocess.run(
                [
                    "pdftoppm",
                    "-png",
                    "-r",
                    str(dpi),
                    "-f",
                    str(page),
                    "-l",
                    str(page),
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
            print(f"  EXTRACTED {spec['filename']:34s} | p.{page:3d} | {dpi} DPI | {pw:4d}x{ph:4d} px")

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
            print(f"  VERIFIED {fname:34s} | p.{meta['page']:3d} | {dpi} DPI | {w:4d}x{h:4d} px | OK")

    if errors:
        sys.exit("PROVENANCE VERIFICATION FAILED:\n  " + "\n  ".join(errors))
    print(f"PASS: All {len(figures)} reference figures verified (>= 300 DPI, valid provenance).")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="Verify extracted figures and provenance JSON.")
    ap.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT, help="Root dir containing slides/ and books/.")
    args = ap.parse_args()

    if args.verify:
        verify_all()
    else:
        extract_all(args.source_root)
        verify_all()


if __name__ == "__main__":
    main()
