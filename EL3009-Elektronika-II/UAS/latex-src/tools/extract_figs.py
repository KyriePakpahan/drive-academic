#!/usr/bin/env python3
r"""Ekstrak setiap lingkungan circuitikz dari berkas .tex menjadi PNG mandiri untuk audit.

Pemakaian: python3 tools/extract_figs.py modul-04 [bank-soal-03 ...] [--dpi 200]
Keluaran : build/figs/<dok>/<dok>_NN_L<baris>.png
"""
import argparse, re, subprocess, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
PRE = r"""\documentclass[border=8pt,10pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{newtxtext,newtxmath}
\usepackage{amsmath,mathtools}
\usepackage{xcolor}
\definecolor{SedraBlue}{HTML}{0072B2}\definecolor{SedraDarkBlue}{HTML}{004B76}
\definecolor{SedraTint}{HTML}{EEF7FC}\definecolor{SedraSubtle}{HTML}{F8FAFC}
\definecolor{SedraInk}{HTML}{111827}\definecolor{SedraSlate}{HTML}{475569}
\definecolor{SedraRule}{HTML}{CBD5E1}
\usepackage{common/el3009-circuits}
\begin{document}
"""
ENV = re.compile(r"\\begin\{circuitikz\}.*?\\end\{circuitikz\}", re.S)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    ap.add_argument("--dpi", type=int, default=200)
    a = ap.parse_args()
    for doc in a.docs:
        src = (ROOT / f"{doc}.tex").read_text(encoding="utf-8")
        out = ROOT / "build" / "figs" / doc
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        fails = []
        for i, m in enumerate(ENV.finditer(src), 1):
            line = src.count("\n", 0, m.start()) + 1
            name = f"{doc}_{i:02d}_L{line}"
            tex = out / f"{name}.tex"
            tex.write_text(PRE + m.group(0) + "\n\\end{document}\n", encoding="utf-8")
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                                f"-output-directory={out}", str(tex)], cwd=ROOT,
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode:
                fails.append(name)
                continue
            subprocess.run(["pdftoppm", "-r", str(a.dpi), "-png", "-singlefile",
                            str(out / f"{name}.pdf"), str(out / name)], check=True)
        for ext in ("aux", "log"):
            for f in out.glob(f"*.{ext}"):
                f.unlink()
        n = len(list(out.glob("*.png")))
        print(f"{doc}: {n} gambar, gagal: {fails}")


if __name__ == "__main__":
    main()
