#!/usr/bin/env python3
"""Susun PNG halaman menjadi lembar kontak grid 2x2 berlabel untuk audit visual."""
import argparse
import pathlib
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("dir", help="Direktori PNG, misalnya build/pages/modul-01")
ap.add_argument("--per", type=int, default=4, help="Jumlah halaman per lembar kontak (disarankan 4 = grid 2x2)")
ap.add_argument("--only", nargs="*", default=None)
a = ap.parse_args()

d = pathlib.Path(a.dir)
files = sorted(d.glob("page-*.png"))
if not files:
    files = sorted(f for f in d.glob("*.png") if not f.name.startswith("sheet_"))
if a.only:
    files = [f for f in files if any(k in f.name for k in a.only)]

for old in d.glob("sheet_*.png"):
    old.unlink()

cols = 2 if a.per >= 2 else 1
for k in range(0, len(files), a.per):
    grp = files[k:k + a.per]
    ims = [Image.open(f).convert("RGB") for f in grp]
    cell_w = max(i.width for i in ims)
    cell_h = max(i.height for i in ims)
    rows = (len(ims) + cols - 1) // cols
    pad = 16
    hdr = 28
    W = cols * (cell_w + pad) + pad
    H = rows * (cell_h + hdr + pad) + pad
    c = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(c)
    for idx, (f, im) in enumerate(zip(grp, ims)):
        r_i, c_i = divmod(idx, cols)
        x0 = pad + c_i * (cell_w + pad)
        y0 = pad + r_i * (cell_h + hdr + pad)
        dr.rectangle([x0, y0, x0 + cell_w - 1, y0 + 22], fill=(238, 246, 248))
        dr.text((x0 + 6, y0 + 5), f.stem, fill=(9, 59, 71))
        c.paste(im, (x0, y0 + hdr))
    out = d / f"sheet_{k // a.per + 1:02d}.png"
    c.save(out)
    print(out)
