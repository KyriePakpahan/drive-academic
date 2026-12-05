#!/usr/bin/env python3
"""
High-resolution (>= 300 DPI) reference figure extractor & provenance verifier
for EL3016 Sistem Komunikasi.

Provides reusable extraction helpers (`trim_whitespace`, `extract_specs`,
`verify_provenance_files`) and supports `--verify` across all
`assets/PROVENANCE*.json` files.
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
DEFAULT_PDF_DIR = Path("/tmp/sem6_sources/el3016")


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


def extract_specs(specs: list[dict], provenance_path: Path, module_label: str, pdf_dir: Path = DEFAULT_PDF_DIR) -> None:
    """Render and crop normalized bbox specs at >= 300 DPI and write provenance JSON."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    provenance_figures: dict[str, dict] = {}
    with tempfile.TemporaryDirectory(prefix="el3016_extract_") as tmpdir:
        tmp = Path(tmpdir)
        for spec in specs:
            pdf_path = Path(spec["source_pdf"])
            if not pdf_path.is_absolute():
                pdf_path = pdf_dir / spec["source_pdf"]
            if not pdf_path.is_file():
                raise FileNotFoundError(f"Missing source PDF: {pdf_path}")

            page = int(spec["page"])
            dpi = int(spec.get("dpi", 300))
            if dpi < 300:
                raise ValueError(f"DPI must be >= 300 for {spec['filename']} (got {dpi})")

            prefix = tmp / f"{Path(spec['filename']).stem}_p{page}"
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
            rendered = sorted(tmp.glob(f"{prefix.name}-*.png"))
            if not rendered:
                raise RuntimeError(f"pdftoppm produced no output for {pdf_path} page {page}")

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
                clean = trim_whitespace(sub, pad_px=int(spec.get("pad_px", 20)))
                out_path = FIG_DIR / spec["filename"]
                clean.save(out_path, format="PNG", dpi=(dpi, dpi), optimize=True)
                pw, ph = clean.size

            provenance_figures[spec["filename"]] = {
                "file": f"assets/figures/{spec['filename']}",
                "source_pdf": str(spec["source_pdf"]),
                "page": page,
                "dpi": dpi,
                "bbox": spec["bbox"],
                "pixel_size": [pw, ph],
                "citation": spec["citation"],
                "description": spec.get("description", ""),
            }
            print(f"  EXTRACTED {spec['filename']:34s} | page {page:3d} | {dpi} DPI | {pw}x{ph} px")

    payload = {
        "module": module_label,
        "figures": provenance_figures,
    }
    provenance_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote provenance registry: {provenance_path}")


def verify_provenance_files(provenance_files: list[Path] | None = None) -> None:
    """Verify all assets/PROVENANCE*.json entries exist on disk and meet >= 300 DPI."""
    if provenance_files is None:
        provenance_files = sorted(ASSETS_DIR.glob("PROVENANCE*.json")) if ASSETS_DIR.exists() else []
    if not provenance_files:
        print(f"INFO: No PROVENANCE*.json files yet in {ASSETS_DIR}.")
        return

    errors: list[str] = []
    total = 0
    for prov_path in provenance_files:
        data = json.loads(prov_path.read_text(encoding="utf-8"))
        figures = data.get("figures", {})
        for fname, meta in figures.items():
            total += 1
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
            if "Sumber:" not in cit:
                errors.append(f"[{prov_path.name}] {fname}: citation must contain 'Sumber:' (got {cit!r})")

            with Image.open(fpath) as im:
                w, h = im.size
                png_dpi = im.info.get("dpi", (0, 0))
                if w < 250 or h < 150:
                    errors.append(f"[{prov_path.name}] {fname}: image too small ({w}x{h} px)")
                if png_dpi and min(png_dpi) < 299:
                    errors.append(f"[{prov_path.name}] {fname}: PNG DPI metadata {png_dpi} < 300")
                print(f"  VERIFIED {fname:34s} | page {meta['page']:3d} | {dpi} DPI | {w}x{h} px | OK")

    if errors:
        sys.exit("PROVENANCE VERIFICATION FAILED:\n  " + "\n  ".join(errors))
    print(f"PASS: All {total} reference figures across {len(provenance_files)} provenance file(s) verified (>= 300 DPI).")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="Verify all extracted figures and PROVENANCE*.json registries.")
    args = ap.parse_args()
    if args.verify:
        verify_provenance_files()
    else:
        print("Use --verify to audit all assets/PROVENANCE*.json files, or import extract_specs from module-specific tools/extract_ref_*.py scripts.")


if __name__ == "__main__":
    main()
