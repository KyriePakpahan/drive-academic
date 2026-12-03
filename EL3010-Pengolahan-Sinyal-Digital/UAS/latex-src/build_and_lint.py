#!/usr/bin/env python3
r"""
Strict LaTeX Build, EYD V / Anti-AI-Slop / Independence Linter, & Log Auditor for EL3010 UAS.

Checks enforced before any target is marked PASS:
  1. Prose & Anti-Slop Linter: blocks AI/tutor framing ("Mari kita", "Alur berpikir",
     "Pada modul ini kita", "Bukan sekadar", narrative em-dash '—', narrative '!',
     non-standard KBBI forms, and archaic purist jargon).
  2. Zero-Raster Gate: blocks \includegraphics across all 11 documents.
  3. Independence Gate (for bank-soal-01..03 and simulasi-uas): blocks any cross-reference
     to Modul 00--05, textbook chapter numbers, or other exam/post-test problems.
  4. Clean pdflatex/latexmk compilation in isolated build directory (`build/`), copying
     verified PDFs to canonical folders.
  5. LaTeX log & PDF audit: 0 errors, 0 undefined references (`??`), 0 Overfull \hbox > 3.0pt,
     0 empty pages, and exact 3-page lock on `cheat-sheet`.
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
    "modul-00": ("modul-00.tex", UAS_DIR / "01-materi-uas/Modul-00_Prasyarat-Pra-UTS_Transformasi-Z_dan_DTFT.pdf"),
    "modul-01": ("modul-01.tex", UAS_DIR / "01-materi-uas/Modul-01_Mg09-10_Bab5_Respons-Frekuensi-LTI_dan_Filter-Selektif.pdf"),
    "modul-02": ("modul-02.tex", UAS_DIR / "01-materi-uas/Modul-02_Mg11_Bab7_DFT_Filtering-Linear_dan_Analisis-Frekuensi.pdf"),
    "modul-03": ("modul-03.tex", UAS_DIR / "01-materi-uas/Modul-03_Mg12_Bab8_Fast-Fourier-Transform-FFT.pdf"),
    "modul-04": ("modul-04.tex", UAS_DIR / "01-materi-uas/Modul-04_Mg13_Bab9_Struktur-dan-Implementasi-Filter.pdf"),
    "modul-05": ("modul-05.tex", UAS_DIR / "01-materi-uas/Modul-05_Mg14-15_Bab10_Desain-Filter-Digital_FIR_IIR_dan_Transformasi.pdf"),
    "bank-soal-01": ("bank-soal-01.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-01_UAS-EL3010_2020-2023.pdf"),
    "bank-soal-02": ("bank-soal-02.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-02_UAS-EL3010_2024-2026.pdf"),
    "bank-soal-03": ("bank-soal-03.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-03_Bundel-Post-Test-2016-2018.pdf"),
    "cheat-sheet": ("cheat-sheet.tex", UAS_DIR / "03-latihan-dan-ringkasan/Cheat-Sheet_dan_Strategi-UAS-Tutup-Buku_EL3010.pdf"),
    "simulasi-uas": ("simulasi-uas.tex", UAS_DIR / "03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_EL3010_2026-2027.pdf"),
}

INDEPENDENT_TARGETS = {"bank-soal-01", "bank-soal-02", "bank-soal-03", "simulasi-uas"}

FORBIDDEN_PROSE_REGEX = [
    (r"Zero[- ]to[- ]Hero", "Jargon AI/tutor 'Zero-to-Hero' dilarang."),
    (r"Alur [Bb]erpikir", "Label tutor informal 'Alur berpikir' dilarang."),
    (r"\bMari kita\b", "Gaya percakapan 'Mari kita' dilarang."),
    (r"Mengapa\?\s*Karena", "Tanya-jawab retoris 'Mengapa? Karena...' dilarang."),
    (r"Gaya Penuntun|Gaya Bundel", "Label lama 'Gaya Penuntun / Gaya Bundel' dilarang."),
    (r"Pada modul ini kita", "Meta-narasi 'Pada modul ini kita...' dilarang."),
    (r"Bagian ini (disusun untuk|membahas|menjelaskan)", "Meta-komentar tentang dokumen dilarang."),
    (r"Dokumen ini bertujuan", "Meta-komentar tentang dokumen dilarang."),
    (r"Berikut hal-hal yang perlu", "Signposting AI dilarang."),
    (r"Tanpa berlama-lama", "Pembuka chatbot dilarang."),
    (r"Perlu dicatat bahwa", "Frasa pengisi AI 'Perlu dicatat bahwa' dilarang."),
    (r"Penting untuk dipahami bahwa", "Frasa pengisi AI 'Penting untuk dipahami bahwa' dilarang."),
    (r"Bukan sekadar\b|bukan hanya tentang", "Paralelisme negatif AI dilarang."),
    (r"\b(Secara keseluruhan|Pada akhirnya|Singkatnya),", "Penutup klise AI dilarang."),
    (r"Jujur saja", "Pembuka fake-candid dilarang."),
    (r"memainkan peran (penting|vital)", "Inflasi signifikansi AI dilarang."),
    (r"menandai era baru", "Inflasi signifikansi AI dilarang."),
    (r"secara holistik|menyelami lebih dalam|benang merah|tonggak penting", "Kosakata AI kosong dilarang."),
    (r"—|---", "Karakter em-dash ('—' atau '---') dilarang; gunakan koma, titik dua, atau tanda kurung."),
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
    (r"\blinier\b", "Bentuk tidak baku 'linier'; gunakan 'linear' (kecuali di dalam \\verbatimexam{...})."),
    (r"\bphasa\b", "Bentuk tidak baku 'phasa'; gunakan 'fasa' (kecuali di dalam \\verbatimexam{...})."),
    (r"\bfase\b", "Gunakan istilah konsisten 'fasa' (bukan 'fase')."),
    (r"\bmagnitudo\b", "Gunakan istilah konsisten 'magnituda'."),
    (r"\bbati\b", "Diksi puris arkais 'bati' dilarang; gunakan 'penguatan'."),
    (r"\bmangkus\b|\bsangkil\b", "Diksi puris arkais 'mangkus/sangkil' dilarang; gunakan 'efektif/efisien'."),
    (r"\bpiranti\b", "Diksi arkais 'piranti' dilarang; gunakan 'perangkat' atau 'alat'."),
    (r"\bmengejawantahkan\b|\bkeniscayaan\b|\btataran\b", "Diksi puris/klise dilarang."),
    # Category 1: Purist/unnatural EE-DSP terms banned everywhere in prose
    (r"\b(?:pen)?tapis(?:an)?\b|\bpenapis(?:an)?\b|\b(?:di|me)tapis\b|\bpenyaringan\b", "Diksi tidak lazim 'tapis/pentapisan/penyaringan'; gunakan 'filter/filtering'."),
    (r"\bkupu-kupu\b", "Diksi tidak lazim 'kupu-kupu'; gunakan 'butterfly'."),
    (r"\bfilter\s+sisir\b|\bsisir\b", "Diksi tidak lazim 'sisir'; gunakan 'comb filter'."),
    (r"\bsadapan\b", "Diksi tidak lazim 'sadapan'; gunakan 'tap'."),
    (r"\bpeubah\b", "Diksi puris 'peubah'; gunakan 'variabel'."),
    (r"\blarik\b", "Diksi tidak lazim 'larik'; gunakan 'array' atau 'matriks'."),
    (r"\btunak\b", "Diksi puris 'tunak'; gunakan 'steady-state'."),
    (r"\bluapan\b", "Diksi tidak lazim 'luapan'; gunakan 'overflow'."),
    (r"\bpenalaan\b", "Diksi tidak lazim 'penalaan'; gunakan 'parameter transformasi' atau 'penyesuaian'."),
    (r"\bkisi\b", "Diksi tidak lazim 'kisi'; gunakan 'grid frekuensi'."),
    (r"\bmenihilkan\b", "Diksi kaku 'menihilkan'; gunakan 'menolkan' atau 'memblokir penuh'."),
    (r"\bterbalik\s+bit\b", "Diksi kaku 'terbalik bit'; gunakan 'bit-reversal'."),
    (r"\bpembungkus\s+sirkular\b", "Diksi kaku 'pembungkus sirkular'; gunakan 'pergeseran sirkular modulo-N'."),
    (r"\bterjumlahkan\b", "Diksi kaku 'terjumlahkan'; gunakan 'absolutely summable'."),
    (r"\bketerlewatan\b", "Bentuk tidak baku 'keterlewatan'; jelaskan secara langsung."),
    (r"\bkeadaan\s+relaks\b", "Diksi terjemahan kaku 'keadaan relaks'; gunakan 'kondisi awal nol'."),
    (r"\btitik-tetap\b", "Diksi terjemahan kaku 'titik-tetap'; gunakan 'fixed-point'."),
    (r"\bpanjang\s+kata\b", "Diksi terjemahan kaku 'panjang kata'; gunakan 'finite-word-length (FWL)'."),
    (r"\bstruktur\s+terlipat\b", "Diksi kaku 'struktur terlipat'; gunakan 'struktur folded'."),
    (r"\bmeruncing\b", "Diksi tidak lazim 'meruncing'; gunakan 'tapered' atau 'berujung landai'."),
    # Category 2: Standardized ITB DSP terminology
    (r"\b(?:pen|di|ter|men)?cuplik(?:an)?\b", "Gunakan istilah standar ITB 'sampling/di-sampling/sampel' (bukan 'cuplik/pencuplikan')."),
    (r"\bjendela\b", "Gunakan istilah standar ITB 'window' (bukan 'jendela')."),
    (r"\blobus\b", "Gunakan istilah standar ITB 'mainlobe/sidelobe' (bukan 'lobus')."),
    (r"\bpita\s+(?:lolos|henti|toleransi)\b", "Gunakan istilah standar ITB 'passband/stopband/pita transisi' (bukan 'pita lolos/henti/toleransi')."),
    (r"\btunda\s+(?:kelompok|fasa)\b|\bregister\s+tunda\b|\belemen\s+tunda\b|\bpenunda\b", "Gunakan 'group delay/phase delay/elemen delay z^-1'."),
    (r"\bselubung\b", "Gunakan 'envelope' (bukan 'selubung')."),
    (r"\btangga\s+satuan\b", "Gunakan 'unit step' (bukan 'tangga satuan')."),
    (r"\barus\s+searah\b", "Gunakan 'DC' (bukan 'arus searah')."),
    (r"\b(?:pe|me|ter)lipat(?:an)?\b", "Gunakan 'aliasing' atau 'wrap-around' (bukan 'pelipatan/terlipat')."),
    (r"\bkaskade\b", "Gunakan istilah konsisten ITB 'cascade' (bukan 'kaskade')."),
    (r"\bderau\b", "Gunakan istilah standar ITB 'noise' (bukan 'derau')."),
    (r"\bgalat\b", "Gunakan 'error' atau 'kesalahan' (bukan 'galat')."),
    (r"\briak\b", "Gunakan 'ripple' (bukan 'riak')."),
    (r"\bseksi(?:-seksi|nya)?\b", "Gunakan 'blok' atau 'section' (bukan 'seksi')."),
    # Category 3 & 4: Consistency & KBBI morphology
    (r"\bkawasan\b", "Gunakan istilah konsisten 'domain' (bukan 'kawasan')."),
    (r"\bkuadratis\b", "Bentuk baku KBBI adalah 'kuadratik' (bukan 'kuadratis')."),
    (r"\baritmetik\b", "Bentuk baku KBBI adalah 'aritmetika' (bukan 'aritmetik')."),
    (r"\bbarisan\b", "Gunakan istilah konsisten 'deret'."),
    (r"\bmengali\b", "Bentuk tidak baku 'mengali'; gunakan 'mengalikan'."),
    (r"\bmensubstitusi(?:kan)?\b", "Peluluhan KBBI: gunakan 'menyubstitusi(kan)'."),
    (r"\bmengkonvolusi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengonvolusi(kan)'."),
    (r"\bpengkuantisasian\b", "Gunakan 'kuantisasi' (bukan 'pengkuantisasian')."),
    (r"\bmencek\b", "Bentuk tidak baku 'mencek'; gunakan 'memeriksa' atau 'menguji'."),
    (r"\bmenyederhana\b", "Bentuk tidak baku 'menyederhana'; gunakan 'disederhanakan menjadi'."),
    (r",\s+namun\b", "Konjungsi antarkalimat 'namun' jangan ditaruh setelah koma di tengah kalimat; gunakan ', tetapi'."),
    (r"\\includegraphics\b", "Gambar raster (\\includegraphics) dilarang; seluruh figur wajib vektor TikZ/PGFPlots."),
    (r"(?:^|[\s(])\*(?![\s\*\{])[A-Za-z][^*$\n]{1,35}\*(?=[\s.,;:)])", "Sintaks miring Markdown (*kata*) tertinggal di LaTeX; gunakan \\textit{...}."),
    (r"\*\*[^*\n]{1,120}\*\*", "Sintaks tebal Markdown (**kata**) tertinggal di LaTeX; gunakan \\textbf{...}."),
]

INDEPENDENCE_REGEX = [
    (r"\bModul\s*0?[0-5]\b", "Rujukan ke Modul 00--05 dilarang pada pembahasan soal independen."),
    (r"\bpada modul\b|\blihat modul\b|\bdi dalam modul\b|\bmodul materi\b", "Rujukan ke modul materi dilarang."),
    (r"\bBab\s*(3|4|5|7|8|9|10)\b", "Rujukan ke nomor Bab buku materi dilarang pada bank soal/simulasi."),
    (r"\bPrMa07\b|\bProakis\b", "Rujukan ke buku materi dilarang pada pembahasan soal independen."),
    (r"\bidentik dengan (Post Test|Soal|Problem|Nomor)\b", "Rujukan lintas soal dilarang; tulis pembahasan penuh secara mandiri."),
    (r"\bseperti pada (Soal|Problem|Nomor|Post Test)\b", "Rujukan lintas soal dilarang."),
    (r"\blihat (Soal|Problem|Nomor|pembahasan sebelumnya)\b", "Rujukan lintas soal dilarang."),
    (r"\bgunakan hasil (dari )?(Soal|Problem|Nomor)\b", "Rujukan lintas soal dilarang."),
]


def lint_tex_file(key: str, tex_path: Path) -> list[str]:
    issues = []
    lines = tex_path.read_text(encoding="utf-8").splitlines()
    for idx, raw in enumerate(lines, 1):
        line = re.sub(r"(?<!\\)%.*$", "", raw)
        if not line.strip():
            continue
        # Allow exact verbatim exam spelling inside \verbatimexam{...}
        line_for_prose = re.sub(r"\\verbatimexam\{[^}]*\}", "", line)
        for pat, msg in FORBIDDEN_PROSE_REGEX:
            if re.search(pat, line_for_prose, flags=re.IGNORECASE):
                issues.append(f"{tex_path.name}:{idx}: {msg} -> {line.strip()[:110]}")
        # Case-sensitive check for mid-sentence 'namun' (not preceded by sentence end)
        if re.search(r"[a-z0-9\)\}\$]\s+namun\b", line_for_prose):
            issues.append(f"{tex_path.name}:{idx}: Hindari 'namun' di tengah kalimat; gunakan 'tetapi' -> {line.strip()[:110]}")
        if key in INDEPENDENT_TARGETS:
            line_for_indep = re.sub(r"\\(?:usepackage|documentclass)(?:\[[^\]]*\])?\{[^}]*\}", "", line_for_prose)
            for pat, msg in INDEPENDENCE_REGEX:
                if re.search(pat, line_for_indep, flags=re.IGNORECASE):
                    issues.append(f"{tex_path.name}:{idx}: [INDEPENDENSI] {msg} -> {line.strip()[:110]}")
        # Narrative exclamation check outside LaTeX syntax & math-mode factorials
        cleaned = re.sub(r"\\!", "", line_for_prose)
        cleaned = re.sub(r"\[![htbpH]+\]", "", cleaned)
        cleaned = re.sub(r"\$\([^)]*\)\$", "", cleaned)
        cleaned = re.sub(r"![0-9]+!", "", cleaned)
        cleaned = re.sub(r"[A-Za-z]+![0-9]+", "", cleaned)
        cleaned = re.sub(r"\$[^$]*\$", "", cleaned)
        cleaned = re.sub(r"(?<![A-Za-z])[0-9nsmkN]!(?=[\s\\,\.\*\)\}]|$)", "", cleaned)
        if "!" in cleaned:
            issues.append(f"{tex_path.name}:{idx}: Tanda seru naratif '!' dilarang -> {line.strip()[:110]}")
    return issues


def compile_and_audit(key: str, strict: bool = True) -> dict:
    tex_name, out_pdf = TARGETS[key]
    tex_path = SRC_DIR / tex_name
    if not tex_path.exists():
        raise FileNotFoundError(f"Missing LaTeX source: {tex_path}")

    lint_errors = lint_tex_file(key, tex_path)
    if lint_errors:
        raise ValueError(f"LINT FAILED ({len(lint_errors)} issues) in {tex_name}:\n  " + "\n  ".join(lint_errors[:30]))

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

    undef_refs = re.findall(r"LaTeX Warning: (?:Reference|Citation) `[^']+' on page \d+ undefined", log_txt)
    overfulls = []
    for m in re.finditer(r"Overfull \\hbox \(([0-9.]+)pt too wide\)(.*)", log_txt):
        pts = float(m.group(1))
        if pts > 3.0:
            overfulls.append(f"{pts:.2f}pt {m.group(2).strip()}")
    overfull_vboxes = [
        f"{float(m.group(1)):.2f}pt {m.group(2).strip()}"
        for m in re.finditer(r"Overfull \\vbox \(([0-9.]+)pt too high\)(.*)", log_txt)
        if float(m.group(1)) > 3.0
    ]
    pkg_warns = [
        l.strip()
        for l in log_txt.splitlines()
        if any(w in l for w in ["Package pgf Warning:", "Package fancyhdr Warning:", "Package caption Warning:", "Package hyperref Warning:"])
    ]

    if strict and undef_refs:
        raise ValueError(f"Undefined references in {tex_name}: {undef_refs}")
    if strict and overfulls:
        raise ValueError(f"Overfull \\hbox (> 3.0pt) in {tex_name}: {overfulls}")
    if strict and overfull_vboxes:
        raise ValueError(f"Overfull \\vbox (> 3.0pt) in {tex_name}: {overfull_vboxes}")
    if strict and pkg_warns:
        raise ValueError(f"Package warning(s) in {tex_name}:\n  " + "\n  ".join(pkg_warns[:20]))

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
    tikz_count = len(re.findall(r"\\begin\{tikzpicture\}", tex_src))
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
        "tikz_figs": tikz_count,
        "plots": plot_count,
        "display_eq_blocks": eq_envs,
        "overfull_gt_3pt": len(overfulls),
    }
    print(
        f"  PASS {key:14s} -> {out_pdf.name:68s} | {pages:2d} hal | {words:5d} kata | "
        f"{tikz_count:2d} tikz | {plot_count:2d} plot"
    )
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", action="append", help="Specific target key(s), e.g. modul-01.")
    ap.add_argument("--all", action="store_true", help="Require all 11 targets to exist and pass.")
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
        Path(args.meta_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.meta_out).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    tot_p = sum(r["pages"] for r in results)
    tot_w = sum(r["words"] for r in results)
    tot_t = sum(r["tikz_figs"] for r in results)
    tot_pl = sum(r["plots"] for r in results)
    print(f"\nSUMMARY ({len(results)} docs): {tot_p} pages | {tot_w} words | {tot_t} vector tikz | {tot_pl} vector plots")


if __name__ == "__main__":
    main()
