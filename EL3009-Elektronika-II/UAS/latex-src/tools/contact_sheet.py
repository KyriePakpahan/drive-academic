#!/usr/bin/env python3
"""Susun PNG skematik menjadi lembar kontak berlabel untuk audit visual.

Pemakaian: python3 tools/contact_sheet.py build/figs/modul-04 --per 3
"""
import sys, pathlib, argparse
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("dir")
ap.add_argument("--per", type=int, default=3)
ap.add_argument("--only", nargs="*", default=None)
a = ap.parse_args()
d = pathlib.Path(a.dir)
files = sorted(d.glob("*.png"))
files = [f for f in files if not f.name.startswith("sheet_")]
if a.only:
    files = [f for f in files if any(k in f.name for k in a.only)]
for k in range(0, len(files), a.per):
    grp = files[k:k + a.per]
    ims = [Image.open(f).convert("RGB") for f in grp]
    W = max(i.width for i in ims) + 20
    H = sum(i.height + 40 for i in ims)
    c = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(c)
    y = 0
    for f, im in zip(grp, ims):
        dr.rectangle([0, y, W - 1, y + 24], fill=(230, 240, 250))
        dr.text((6, y + 6), f.stem, fill=(0, 0, 0))
        c.paste(im, (10, y + 30))
        y += im.height + 40
    out = d / f"sheet_{k // a.per + 1:02d}.png"
    c.save(out)
    print(out)
