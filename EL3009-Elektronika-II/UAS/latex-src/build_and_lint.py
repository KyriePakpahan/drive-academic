#!/usr/bin/env python3
r"""
Strict LaTeX Build, EYD V / Anti-AI-Slop Linter, & Log Auditor for EL3009 UAS (Edisi v6).

Checks enforced before a target is marked PASS:
  1. Prose & Anti-Slop Linter: blocks AI/tutor phrases ("Zero-to-Hero", "Alur berpikir",
     "Mari kita", rhetorical "Mengapa? Karena", narrative em-dash '—', narrative '!',
     and non-standard KBBI forms).
  2. Clean pdflatex / latexmk compilation in isolated build directory (`build/`), copying
     verified PDF to its canonical destination in `01-materi-uas/`, `02-bank-soal-dan-pembahasan/`,
     or `03-latihan-dan-ringkasan/`.
  3. LaTeX log audit: 0 LaTeX Errors, 0 undefined references/citations (`??`),
     0 Overfull \hbox > 3.0pt, 0 empty pages, and exact 3-page lock on `cheat-sheet`.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
UAS_DIR = SRC_DIR.parent
BUILD_DIR = SRC_DIR / "build"

TARGETS = {
    "modul-00": ("modul-00.tex", UAS_DIR / "01-materi-uas/Modul-00_Prasyarat-Fondasi_Model-MOSFET-dan-Konverter-Daya.pdf"),
    "modul-01": ("modul-01.tex", UAS_DIR / "01-materi-uas/Modul-01_Topik-1_DC-DC-Converter_Buck-Boost-dan-Buck-Boost.pdf"),
    "modul-02": ("modul-02.tex", UAS_DIR / "01-materi-uas/Modul-02_Topik-2_Building-Block-IC_Current-Mirror-Steering-dan-Cascode.pdf"),
    "modul-03": ("modul-03.tex", UAS_DIR / "01-materi-uas/Modul-03_Topik-3_Differential-Amplifier_Beban-Resistor-dan-Aktif.pdf"),
    "modul-04": ("modul-04.tex", UAS_DIR / "01-materi-uas/Modul-04_Topik-4_Multistage-Amplifier_Interstage-Loading-dan-Kompensasi.pdf"),
    "modul-05": ("modul-05.tex", UAS_DIR / "01-materi-uas/Modul-05_Topik-5_Operational-Amplifier-CMOS_Two-Stage-dan-Folded-Cascode.pdf"),
    "bank-soal-01": ("bank-soal-01.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-01_UAS-EL3009_2024-dan-2025_Fokus-Kisi-Kisi.pdf"),
    "bank-soal-02": ("bank-soal-02.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-02_Arsip-Kisi-Kisi_UAS-2021_UTS-2022_dan_HME-Buck-Boost.pdf"),
    "bank-soal-03": ("bank-soal-03.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-03_Kurasi-PR-Pekan-9-15_dan_Kuis-4-EL3009.pdf"),
    "bank-soal-04": ("bank-soal-04.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-04_Bundel-Elektroteknik-2018_Fokus-5-Topik-UAS.pdf"),
    "cheat-sheet": ("cheat-sheet.tex", UAS_DIR / "03-latihan-dan-ringkasan/Cheat-Sheet_dan_Strategi-Ujian-2_EL3009.pdf"),
    "simulasi-uas": ("simulasi-uas.tex", UAS_DIR / "03-latihan-dan-ringkasan/Simulasi-Prediksi-Ujian-2_EL3009_2026-2027.pdf"),
}

FORBIDDEN_REGEX = [
    (r"Zero[- ]to[- ]Hero", "Jargon AI/tutor 'Zero-to-Hero' dilarang."),
    (r"Alur [Bb]erpikir", "Label tutor informal 'Alur berpikir' dilarang; gunakan paragraf buku teks mengalir."),
    (r"\bMari kita\b", "Gaya percakapan 'Mari kita' dilarang; gunakan kalimat akademik objektif."),
    (r"Mengapa\?\s*Karena", "Tanya-jawab retoris 'Mengapa? Karena...' dilarang."),
    (r"Gaya Penuntun|Gaya Bundel", "Label lama 'Gaya Penuntun / Gaya Bundel' dilarang."),
    (r"—", "Karakter em-dash (—) dilarang (R-02); gunakan koma, titik dua, tanda kurung, atau '--' rentang angka."),
    (r"\banalisa\b", "Bentuk tidak baku 'analisa'; gunakan 'analisis'."),
    (r"\bpraktek\b", "Bentuk tidak baku 'praktek'; gunakan 'praktik'."),
    (r"\bresiko\b", "Bentuk tidak baku 'resiko'; gunakan 'risiko'."),
    (r"\befektifitas\b", "Bentuk tidak baku 'efektifitas'; gunakan 'efektivitas'."),
    (r"\bmerubah\b", "Bentuk tidak baku 'merubah'; gunakan 'mengubah'."),
    (r"\bstandarisasi\b", "Bentuk tidak baku 'standarisasi'; gunakan 'standardisasi'."),
    (r"\bfrekwensi\b", "Bentuk tidak baku 'frekwensi'; gunakan 'frekuensi'."),
    (r"\bkwalitas\b", "Bentuk tidak baku 'kwalitas'; gunakan 'kualitas'."),
    (r"\bmetoda\b", "Bentuk tidak baku 'metoda'; gunakan 'metode'."),
    (r"\bsistim\b", "Bentuk tidak baku 'sistim'; gunakan 'sistem'."),
    (r"\bsekedar\b", "Bentuk tidak baku 'sekedar'; gunakan 'sekadar'."),
    (r"\bobyektif\b", "Bentuk tidak baku 'obyektif'; gunakan 'objektif'."),
    (r"\baktifitas\b", "Bentuk tidak baku 'aktifitas'; gunakan 'aktivitas'."),
    (r"\btehnik\b", "Bentuk tidak baku 'tehnik'; gunakan 'teknik'."),
    (r"\blinier\b", "Bentuk tidak baku 'linier'; gunakan 'linear'."),
    (r"\bdivais\b", "Diksi tidak umum 'divais'; gunakan 'transistor' atau 'komponen'."),
    (r"\bkutub\b", "Gunakan istilah teknis '*pole*'."),
    (r"\btegangan kepatuhan\b", "Terjemahan kaku 'tegangan kepatuhan'; gunakan 'tegangan minimum saturasi (*headroom*)'."),
]


def lint_tex_file(tex_path: Path) -> list[str]:
    issues = []
    lines = tex_path.read_text(encoding="utf-8").splitlines()
    for idx, raw in enumerate(lines, 1):
        # Strip LaTeX comments (unescaped %)
        line = re.sub(r"(?<!\\)%.*$", "", raw)
        if not line.strip():
            continue
        for pat, msg in FORBIDDEN_REGEX:
            if re.search(pat, line, flags=re.IGNORECASE):
                issues.append(f"{tex_path.name}:{idx}: {msg} -> {line.strip()[:100]}")
        # Check narrative exclamation mark outside LaTeX syntax (! in \!, float [!ht], tikz calc ($...!...$))
        cleaned = re.sub(r"\\!", "", line)
        cleaned = re.sub(r"\[![htbpH]+\]", "", cleaned)
        cleaned = re.sub(r"\$\([^)]*\)\$", "", cleaned)
        cleaned = re.sub(r"![0-9]+!", "", cleaned)  # xcolor mix e.g. SedraBlue!15!white
        cleaned = re.sub(r"[A-Za-z]+![0-9]+", "", cleaned)
        # Factorial inside math like n! or 2!
        cleaned = re.sub(r"[0-9a-zA-Z\)]!", "", cleaned)
        if "!" in cleaned:
            issues.append(f"{tex_path.name}:{idx}: Tanda seru naratif '!' dilarang di teks akademik -> {line.strip()[:100]}")
    return issues


def compile_and_audit(key: str, strict: bool = True) -> dict:
    tex_name, out_pdf = TARGETS[key]
    tex_path = SRC_DIR / tex_name
    if not tex_path.exists():
        raise FileNotFoundError(f"Missing LaTeX source: {tex_path}")

    lint_errors = lint_tex_file(tex_path)
    if lint_errors:
        raise ValueError(f"LINT FAILED ({len(lint_errors)} issues) in {tex_name}:\n  " + "\n  ".join(lint_errors[:25]))

    t_build = BUILD_DIR / key
    t_build.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    common_dir = str(SRC_DIR / "common")
    env["TEXINPUTS"] = f"{common_dir}:{str(SRC_DIR)}:{env.get('TEXINPUTS', '')}"

    cmd = [
        "latexmk",
        "-pdf",
        "-interaction=nonstopmode",
        "-halt-on-error",
        f"-output-directory={t_build}",
        str(tex_path),
    ]
    res = subprocess.run(cmd, cwd=str(SRC_DIR), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log_path = t_build / f"{tex_path.stem}.log"
    if res.returncode != 0:
        tail = ""
        if log_path.exists():
            log_lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
            err_lines = [l for l in log_lines if l.startswith("!") or "Error" in l or l.startswith("l.")]
            tail = "\n".join(err_lines[-30:] or log_lines[-40:])
        raise RuntimeError(f"LaTeX compilation failed for {tex_name}:\n{tail}\n{res.stdout[-800:]}")

    built_pdf = t_build / f"{tex_path.stem}.pdf"
    log_txt = log_path.read_text(encoding="utf-8", errors="replace")

    # Audit log for undefined refs & bad overfull hboxes
    undef_refs = re.findall(r"LaTeX Warning: Reference `[^']+' on page \d+ undefined", log_txt)
    overfulls = []
    for m in re.finditer(r"Overfull \\hbox \(([0-9.]+)pt too wide\) in paragraph at lines (\d+)--(\d+)", log_txt):
        pts = float(m.group(1))
        if pts > 3.0:
            overfulls.append(f"{pts:.1f}pt at lines {m.group(2)}--{m.group(3)}")

    if strict and undef_refs:
        raise ValueError(f"Undefined references in {tex_name}: {undef_refs}")
    if strict and overfulls:
        raise ValueError(f"Overfull \\hbox (> 3.0pt) in {tex_name}: {overfulls}")

    # Inspect PDF pages & word count via pdfinfo / pdftotext
    info_out = subprocess.check_output(["pdfinfo", str(built_pdf)], text=True)
    pages_m = re.search(r"^Pages:\s+(\d+)", info_out, flags=re.MULTILINE)
    pages = int(pages_m.group(1)) if pages_m else 0

    raw_text = subprocess.check_output(["pdftotext", str(built_pdf), "-"], text=True)
    page_texts = raw_text.split("\x0c")[:-1]
    empty_pages = [idx + 1 for idx, pt in enumerate(page_texts) if len(pt.strip()) < 25]
    if strict and empty_pages:
        raise ValueError(f"Blank/near-empty page(s) detected in {tex_name}: pages {empty_pages}")

    if key == "cheat-sheet" and strict and pages != 3:
        raise ValueError(f"Cheat Sheet MUST be exactly 3 pages (2+1), got {pages} pages")

    words = len(re.findall(r"\b\w+\b", raw_text))
    tex_src = tex_path.read_text(encoding="utf-8")
    cktz_count = len(re.findall(r"\\begin\{circuitikz\}", tex_src))
    plot_count = len(re.findall(r"\\begin\{axis\}", tex_src))
    eq_envs = len(re.findall(r"\\begin\{(equation|align|gather|multline)\*?\}", tex_src)) + len(re.findall(r"\\\[", tex_src))

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(built_pdf, out_pdf)

    stats = {
        "key": key,
        "tex": tex_name,
        "pdf": out_pdf.name,
        "pages": pages,
        "words": words,
        "circuits": cktz_count,
        "plots": plot_count,
        "display_eq_blocks": eq_envs,
        "overfull_gt_3pt": len(overfulls),
    }
    print(
        f"  PASS {key:14s} -> {out_pdf.name:62s} | {pages:2d} hal | {words:5d} kata | "
        f"{cktz_count:2d} ckt | {plot_count:2d} plot"
    )
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", action="append", help="Specific target key(s), e.g. modul-03. Omit to build all existing .tex targets.")
    ap.add_argument("--all", action="store_true", help="Require all 12 targets to exist and pass.")
    ap.add_argument("--strict", action="store_true", default=True)
    ap.add_argument("--no-strict", dest="strict", action="store_false")
    ap.add_argument("--meta-out", type=str, default="")
    args = ap.parse_args()

    if args.all:
        keys = list(TARGETS.keys())
    elif args.target:
        keys = args.target
    else:
        keys = [k for k, (t, _) in TARGETS.items() if (SRC_DIR / t).exists()]

    results = []
    for k in keys:
        if k not in TARGETS:
            sys.exit(f"Unknown target '{k}'. Valid: {list(TARGETS.keys())}")
        results.append(compile_and_audit(k, strict=args.strict))

    if args.meta_out:
        Path(args.meta_out).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    tot_p = sum(r["pages"] for r in results)
    tot_w = sum(r["words"] for r in results)
    tot_c = sum(r["circuits"] for r in results)
    tot_pl = sum(r["plots"] for r in results)
    print(f"\nSUMMARY ({len(results)} docs): {tot_p} pages | {tot_w} words | {tot_c} vector circuits | {tot_pl} vector plots")


if __name__ == "__main__":
    main()
