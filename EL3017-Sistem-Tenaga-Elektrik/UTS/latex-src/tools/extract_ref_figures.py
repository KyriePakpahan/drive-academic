#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure provenance verifier (and dispatcher)
for EL3017 UTS Sistem Tenaga Elektrik.

Validates all assets/PROVENANCE*.json registries:
  - file exists on disk
  - dpi >= 300 (both metadata and PNG embedded DPI)
  - source_pdf, page (>0), bbox (len 4), and citation starting with 'Sumber:'
  - reasonable pixel dimensions (>= 250x180 px)
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image

SRC_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = SRC_DIR / "assets"
FIG_DIR = ASSETS_DIR / "figures"
DEFAULT_PDF_DIR = Path("/tmp/sem6_sources/el3017")


def verify_all() -> None:
    prov_files = sorted(ASSETS_DIR.glob("PROVENANCE*.json"))
    if not prov_files:
        sys.exit(f"FAIL: No PROVENANCE*.json files found in {ASSETS_DIR}")

    total_figures = 0
    errors: list[str] = []

    for prov_path in prov_files:
        data = json.loads(prov_path.read_text(encoding="utf-8"))
        figures = data.get("figures", {})
        if not figures:
            errors.append(f"{prov_path.name}: no figure entries")
            continue

        entries = figures.items() if isinstance(figures, dict) else [
            (Path(str(v.get("file", f"idx_{i}"))).name, v) for i, v in enumerate(figures)
        ]

        for fname, meta in entries:
            total_figures += 1
            fpath = SRC_DIR / meta.get("file", f"assets/figures/{fname}")
            if not fpath.is_file():
                errors.append(f"[{prov_path.name}] Missing image file: {fpath}")
                continue
            dpi = meta.get("dpi", 0)
            if not isinstance(dpi, (int, float)) or dpi < 300:
                errors.append(f"[{prov_path.name}] {fname}: DPI={dpi} (< 300)")
            if not meta.get("source_pdf"):
                errors.append(f"[{prov_path.name}] {fname}: missing source_pdf")
            if not isinstance(meta.get("page"), int) or meta["page"] <= 0:
                errors.append(f"[{prov_path.name}] {fname}: invalid page={meta.get('page')}")
            bbox = meta.get("bbox", [])
            if not isinstance(bbox, list) or len(bbox) != 4:
                errors.append(f"[{prov_path.name}] {fname}: invalid bbox={bbox}")
            cit = str(meta.get("citation", ""))
            if not cit.startswith("Sumber:"):
                errors.append(f"[{prov_path.name}] {fname}: citation must start with 'Sumber:' (got {cit!r})")

            with Image.open(fpath) as im:
                w, h = im.size
                png_dpi = im.info.get("dpi", (0, 0))
                if w < 250 or h < 180:
                    errors.append(f"[{prov_path.name}] {fname}: image too small ({w}x{h} px)")
                if png_dpi and min(png_dpi) < 299:
                    errors.append(f"[{prov_path.name}] {fname}: PNG DPI metadata {png_dpi} < 300")
                print(
                    f"  VERIFIED {fname:32s} | {meta['source_pdf']:28s} p.{meta['page']:2d} | "
                    f"{dpi} DPI | {w}x{h} px | OK"
                )

    if errors:
        sys.exit("PROVENANCE VERIFICATION FAILED:\n  " + "\n  ".join(errors))
    print(f"PASS: All {total_figures} reference figures across {len(prov_files)} provenance file(s) verified (>= 300 DPI).")


def run_extractors(pdf_dir: Path) -> None:
    tools_dir = Path(__file__).resolve().parent
    extractors = sorted(p for p in tools_dir.glob("extract_ref_*.py") if p.name != Path(__file__).name)
    for ext_script in extractors:
        print(f"Running {ext_script.name}...")
        subprocess.run([sys.executable, str(ext_script), "--pdf-dir", str(pdf_dir)], check=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="Verify all extracted figures across assets/PROVENANCE*.json.")
    ap.add_argument("--pdf-dir", type=Path, default=DEFAULT_PDF_DIR, help="Directory containing source PDFs.")
    args = ap.parse_args()

    if args.verify:
        verify_all()
    else:
        run_extractors(args.pdf_dir)
        verify_all()


if __name__ == "__main__":
    main()
