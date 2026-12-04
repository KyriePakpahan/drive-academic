#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor for EL3017 UTS Textbook Modules
(Modul-01 through Modul-05).

Extracts clean, watermark-free figures from official EL3017 lecture PDFs in
/tmp/sem6_sources/el3017/ into assets/figures/uts_m*.png and writes full
provenance metadata to assets/PROVENANCE_uts_materi.json.
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageChops

SRC_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = SRC_DIR / "assets"
FIG_DIR = ASSETS_DIR / "figures"
PROVENANCE_PATH = ASSETS_DIR / "PROVENANCE_uts_materi.json"
DEFAULT_PDF_DIR = Path("/tmp/sem6_sources/el3017")

SPECS = [
    {
        "filename": "uts_m01_sld_symbols.png",
        "source_pdf": "STE_07_Analisis-Aliran-Daya_WM.pdf",
        "page": 6,
        "dpi": 300,
        "bbox": [0.452, 0.155, 0.990, 0.655],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-07, hlm. 6)",
        "description": "Tabel simbol baku diagram satu garis (SLD) peralatan sistem tenaga listrik.",
    },
    {
        "filename": "uts_m04_ac_vs_dc.png",
        "source_pdf": "4a_Mesin_DC.pdf",
        "page": 14,
        "dpi": 300,
        "bbox": [0.004, 0.130, 0.996, 0.996],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (4a_Mesin_DC, hlm. 14)",
        "description": "Perbandingan cincin geser (slip ring) AC dan komutator cincin belah (split-ring) DC beserta bentuk gelombang GGL induksi.",
    },
    {
        "filename": "uts_m04_ripple_reduction.png",
        "source_pdf": "4a_Mesin_DC.pdf",
        "page": 16,
        "dpi": 300,
        "bbox": [0.195, 0.135, 0.805, 0.925],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (4a_Mesin_DC, hlm. 16)",
        "description": "Pengurangan riak (ripple) tegangan searah melalui penambahan jumlah kumparan jangkar dan segmen komutator.",
    },
    {
        "filename": "uts_m04_dc_construction.png",
        "source_pdf": "4a_Mesin_DC.pdf",
        "page": 24,
        "dpi": 300,
        "bbox": [0.160, 0.120, 0.840, 0.920],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (4a_Mesin_DC, hlm. 24)",
        "description": "Penampang konstruksi umum mesin DC yang memperlihatkan kutub utama, kutub bantu komutasi, belitan kompensasi, sumbu-d/q, jangkar, komutator, dan sikat.",
    },
    {
        "filename": "uts_m04_commutator_coils.png",
        "source_pdf": "4a_Mesin_DC.pdf",
        "page": 30,
        "dpi": 300,
        "bbox": [0.220, 0.195, 0.720, 0.815],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (4a_Mesin_DC, hlm. 30)",
        "description": "Koneksi kumparan jangkar pada segmen tembaga komutator dan pembagian arus sikat Ir_dc/2 di antara kutub stator.",
    },
    {
        "filename": "uts_m04_stator_photo.png",
        "source_pdf": "4a_Mesin_DC.pdf",
        "page": 31,
        "dpi": 300,
        "bbox": [0.210, 0.200, 0.815, 0.818],
        "pad_px": 16,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (4a_Mesin_DC, hlm. 31)",
        "description": "Foto fisik stator motor DC yang memperlihatkan rumah motor, inti besi, kutub magnet, dan belitan medan.",
    },
    {
        "filename": "uts_m04_rotor_photo.png",
        "source_pdf": "4a_Mesin_DC.pdf",
        "page": 32,
        "dpi": 300,
        "bbox": [0.105, 0.210, 0.942, 0.818],
        "pad_px": 16,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (4a_Mesin_DC, hlm. 32)",
        "description": "Foto fisik rotor (jangkar) motor DC dengan inti besi berlaminasi, belitan jangkar, segmen tembaga komutator, dan bantalan bola.",
    },
    {
        "filename": "uts_m04_cutaway_photo.png",
        "source_pdf": "4a_Mesin_DC.pdf",
        "page": 33,
        "dpi": 300,
        "bbox": [0.190, 0.185, 0.828, 0.815],
        "pad_px": 16,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (4a_Mesin_DC, hlm. 33)",
        "description": "Foto potongan (cutaway) motor DC yang memperlihatkan rotor, komutator, sikat grafit, pemegang sikat, dan pegas penekan.",
    },
    {
        "filename": "uts_m04_manual_starter.png",
        "source_pdf": "4a_Mesin_DC.pdf",
        "page": 67,
        "dpi": 300,
        "bbox": [0.035, 0.355, 0.655, 0.955],
        "pad_px": 22,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (4a_Mesin_DC, hlm. 67)",
        "description": "Skema rangkaian starting manual motor DC shunt menggunakan resistor asut bertingkat untuk membatasi arus mula jangkar.",
    },
    {
        "filename": "uts_m05_capability_curve.png",
        "source_pdf": "STE_07_Analisis-Aliran-Daya_WM.pdf",
        "page": 11,
        "dpi": 300,
        "bbox": [0.525, 0.140, 0.996, 0.985],
        "mask_page_rects": [[0.940, 0.895, 1.000, 1.000]],
        "pad_px": 20,
        "citation": "Sumber: Slide Kuliah EL3017 Dr. Fathin Saifur Rahman (STE-07, hlm. 11)",
        "description": "Kurva kapabilitas generator sinkron (Field Current Limit, Armature Current Limit, dan End Region Heating Limit).",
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
    with tempfile.TemporaryDirectory(prefix="el3017_uts_extract_") as tmpdir:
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
            print(f"  EXTRACTED {spec['filename']:30s} | {spec['source_pdf']:32s} p.{page:2d} | {dpi} DPI | {pw}x{ph} px")

    payload = {
        "module": "uts-materi-01-to-05",
        "figures": provenance_figures,
    }
    PROVENANCE_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote provenance registry: {PROVENANCE_PATH}")


def verify_all() -> None:
    if not PROVENANCE_PATH.is_file():
        raise SystemExit(f"FAIL: Missing provenance file {PROVENANCE_PATH}")
    data = json.loads(PROVENANCE_PATH.read_text(encoding="utf-8"))
    figures = data.get("figures", {})
    if not figures:
        raise SystemExit(f"FAIL: No figure entries in {PROVENANCE_PATH}")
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
            errors.append(f"{fname}: citation must start with 'Sumber:'")
        with Image.open(fpath) as im:
            w, h = im.size
            png_dpi = im.info.get("dpi", (0, 0))
            if w < 250 or h < 180:
                errors.append(f"{fname}: image too small ({w}x{h} px)")
            if png_dpi and min(png_dpi) < 299:
                errors.append(f"{fname}: PNG DPI metadata {png_dpi} < 300")
            print(f"  VERIFIED {fname:30s} | {meta['source_pdf']:32s} p.{meta['page']:2d} | {dpi} DPI | {w}x{h} px | OK")
    if errors:
        raise SystemExit("PROVENANCE VERIFICATION FAILED:\n  " + "\n  ".join(errors))
    print(f"PASS: All {len(figures)} UTS materi reference figures verified (>= 300 DPI).")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="Verify extracted figures and PROVENANCE_uts_materi.json.")
    ap.add_argument("--pdf-dir", type=Path, default=DEFAULT_PDF_DIR, help="Directory containing source PDFs.")
    args = ap.parse_args()
    if args.verify:
        verify_all()
    else:
        extract_all(args.pdf_dir)
        verify_all()


if __name__ == "__main__":
    main()
