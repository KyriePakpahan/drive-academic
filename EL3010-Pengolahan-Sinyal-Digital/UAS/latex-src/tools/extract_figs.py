#!/usr/bin/env python3
"""Render PDF halaman ke PNG untuk audit visual langsung via pdftoppm."""
import argparse
import subprocess
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent
BUILD_DIR = SRC_DIR / "build"
PAGES_DIR = BUILD_DIR / "pages"

TARGETS = [
    "modul-00", "modul-01", "modul-02", "modul-03", "modul-04", "modul-05",
    "bank-soal-01", "bank-soal-02", "bank-soal-03", "cheat-sheet", "simulasi-uas",
]


def render_target(key: str, dpi: int = 150) -> None:
    pdf_path = BUILD_DIR / key / f"{key}.pdf"
    if not pdf_path.exists():
        raise FileNotFoundError(f"Compiled PDF not found: {pdf_path}")
    out_dir = PAGES_DIR / key
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.png"):
        old.unlink()
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), str(pdf_path), str(out_dir / "page")],
        check=True,
    )
    cnt = len(list(out_dir.glob("page-*.png")))
    print(f"  Rendered {key}: {cnt} pages -> {out_dir}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", action="append", help="Specific target(s) to render.")
    ap.add_argument("--all", action="store_true", help="Render all existing built targets.")
    ap.add_argument("--dpi", type=int, default=150)
    args = ap.parse_args()

    keys = args.target if args.target else [k for k in TARGETS if (BUILD_DIR / k / f"{k}.pdf").exists()]
    for k in keys:
        render_target(k, dpi=args.dpi)


if __name__ == "__main__":
    main()
