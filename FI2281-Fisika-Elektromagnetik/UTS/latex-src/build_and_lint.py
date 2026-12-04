#!/usr/bin/env python3
r"""
Strict LaTeX Build, EYD V / Anti-AI-Slop / Calque / Independence Linter, & Log Auditor for FI2281 UTS.

Checks enforced before any target is marked PASS:
  1. Prose & Anti-Slop Linter: blocks AI/tutor framing ("Mari kita", "Alur berpikir",
     "Pada modul ini", "Bukan sekadar", conversational pronouns kita/kamu/Anda,
     em-dashes '—' or '---', narrative '!', non-standard KBBI forms, rigid calque/purist
     terms such as ikal/bendera/peubah/mangkus/sangkil/bati/piranti/tapis/tembolok/selaan,
     mid-sentence ', namun' or ', sehingga', and leftover Markdown *...* or **...**).
  2. Figure Asset Gate: permits \includegraphics from figures/ and verifies every
     referenced image file exists and is non-empty on disk.
  3. Independence Gate (for bank-soal-01, bank-soal-02, simulasi-uts): verifies strict
     Bagian I / Bagian II separation (no solutions/answers inside Bagian I) and blocks
     cross-references to Modul 01--05, Bab X, or other exam problems.
  4. Clean compilation in isolated build directory (`build/`) using Tectonic (with
     -Z search-path={figures_dir}) or latexmk/pdflatex, copying verified PDFs to
     canonical output folders.
  5. LaTeX log & PDF audit: 0 errors, 0 undefined references/citations, 0 package
     warnings, 0 Overfull \hbox/\vbox > 3.0pt, and 0 blank/near-empty pages.
     Cheat-sheet / summary documents intentionally have NO page-count limit.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
UTS_DIR = SRC_DIR.parent
FIGURES_DIR = SRC_DIR / "figures"
BUILD_DIR = SRC_DIR / "build"

TARGETS = {
    "modul-01": ("modul-01.tex", UTS_DIR / "01-materi-uts/Modul-01_Analisis-Vektor_Sistem-Koordinat-Kurvilinear_dan_Fungsi-Delta-Dirac.pdf"),
    "modul-02": ("modul-02.tex", UTS_DIR / "01-materi-uts/Modul-02_Elektrostatika-Ruang-Hampa_Hukum-Coulomb_Hukum-Gauss_dan_Potensial-Listrik.pdf"),
    "modul-03": ("modul-03.tex", UTS_DIR / "01-materi-uts/Modul-03_Teknik-Khusus-Potensial_Metode-Bayangan_Separasi-Variabel_dan_Ekspansi-Multipol.pdf"),
    "modul-04": ("modul-04.tex", UTS_DIR / "01-materi-uts/Modul-04_Medan-Elektrostatik-dalam-Bahan_Polarisasi_Pergeseran-Listrik-D_dan_Dielektrik-Linear.pdf"),
    "modul-05": ("modul-05.tex", UTS_DIR / "01-materi-uts/Modul-05_Sintesis-Lintas-Bab-UTS_Strategi-Pemilihan-Metode_dan_Studi-Kasus-Komprehensif.pdf"),
    "bank-soal-01": ("bank-soal-01.tex", UTS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-01_UTS-FI2281_2025-2026_dan_Kuis-Resmi.pdf"),
    "bank-soal-02": ("bank-soal-02.tex", UTS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-02_Pra-UTS_dan_Latihan-Terpilih-K01-Griffiths-Bab-1-4.pdf"),
    "cheat-sheet": ("cheat-sheet.tex", UTS_DIR / "03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UTS_FI2281.pdf"),
    "simulasi-uts": ("simulasi-uts.tex", UTS_DIR / "03-latihan-dan-ringkasan/Simulasi-Prediksi-UTS_FI2281_2026-2027.pdf"),
}

INDEPENDENT_TARGETS = {"bank-soal-01", "bank-soal-02", "simulasi-uts"}

# Patterns checked in ALL lines (including code blocks)
UNIVERSAL_FORBIDDEN_REGEX = [
    (r"—|---", "Karakter em-dash ('—' atau '---') dilarang; gunakan koma, titik dua, tanda kurung, atau '--' rentang angka."),
]

# Patterns checked in prose and code comments
FORBIDDEN_PROSE_REGEX = [
    (r"Zero[- ]to[- ]Hero", "Jargon AI/tutor 'Zero-to-Hero' dilarang."),
    (r"Alur [Bb]erpikir", "Label tutor informal 'Alur berpikir' dilarang."),
    (r"\bMari kita\b", "Gaya percakapan 'Mari kita' dilarang."),
    (r"\bkita\b", "Kata ganti percakapan 'kita' dilarang di buku teks akademik."),
    (r"\bkamu\b", "Kata ganti percakapan 'kamu' dilarang di buku teks akademik."),
    (r"\b[Aa]nda\b", "Kata ganti sapaan 'Anda/anda' dilarang di buku teks akademik."),
    (r"Mengapa\?\s*Karena", "Tanya-jawab retoris 'Mengapa? Karena...' dilarang."),
    (r"Gaya Penuntun|Gaya Bundel", "Label lama 'Gaya Penuntun / Gaya Bundel' dilarang."),
    (r"Pada modul ini", "Meta-narasi 'Pada modul ini...' dilarang."),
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
    (r"secara holistik|menyelami lebih dalam|benang merah|tonggak penting|lanskap digital|terobosan revolusioner", "Kosakata AI kosong dilarang."),
    (r"\bmengambil pengukuran\b|\bmengalamatkan masalah\b|\bmenangkap data\b|\bmemukul puncak\b", "Kolokasi terjemahan harfiah dilarang."),
    # Non-standard KBBI forms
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
    (r"\bekivalen\b", "Bentuk tidak baku 'ekivalen'; gunakan 'ekuivalen'."),
    (r"\bkonduktifitas\b", "Bentuk tidak baku 'konduktifitas'; gunakan 'konduktivitas'."),
    (r"\bpermitifitas\b", "Bentuk tidak baku 'permitifitas'; gunakan 'permitivitas'."),
    (r"\bpermeabelitas\b", "Bentuk tidak baku 'permeabelitas'; gunakan 'permeabilitas'."),
    (r"\bkuadratis\b", "Bentuk baku KBBI adalah 'kuadratik' (bukan 'kuadratis')."),
    (r"\baritmetik\b", "Bentuk baku KBBI adalah 'aritmetika' (bukan 'aritmetik')."),
    (r"\bmengali\b", "Bentuk tidak baku 'mengali'; gunakan 'mengalikan'."),
    (r"\bmensubstitusi(?:kan)?\b", "Peluluhan KBBI: gunakan 'menyubstitusi(kan)'."),
    (r"\bmengkonvolusi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengonvolusi(kan)'."),
    (r"\bmengkonversi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengonversi(kan)'."),
    (r"\bmengkompilasi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengompilasi(kan)'."),
    (r"\bmengkonfigurasi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengonfigurasi(kan)'."),
    (r"\bmengkomunikasi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengomunikasikan'."),
    (r"\bmengkoordinasi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengoordinasi(kan)'."),
    (r"\bmencek\b", "Bentuk tidak baku 'mencek'; gunakan 'memeriksa' atau 'menguji'."),
    (r"\bmenyederhana\b", "Bentuk tidak baku 'menyederhana'; gunakan 'disederhanakan menjadi'."),
    (r"\bantar\s+muka\b", "Penulisan baku KBBI EYD V adalah 'antarmuka' (serangkai)."),
    # Rigid calque / purist terminology banned (FI2281 & ITB Engineering standard)
    (r"\bikal\b", "Diksi calque kaku 'ikal' dilarang; gunakan '\\textit{curl}'."),
    (r"\bbendera\b", "Diksi calque kaku 'bendera' dilarang; gunakan '\\textit{flag}'."),
    (r"\bpeubah\b", "Diksi puris 'peubah' dilarang; gunakan 'variabel'."),
    (r"\bmangkus\b|\bsangkil\b", "Diksi puris arkais 'mangkus/sangkil' dilarang; gunakan 'efektif/efisien'."),
    (r"\bbati\b", "Diksi puris arkais 'bati' dilarang; gunakan 'penguatan'."),
    (r"\bpiranti\b", "Diksi arkais 'piranti' dilarang; gunakan 'perangkat' atau 'alat'."),
    (r"\b(?:pen)?tapis(?:an)?\b|\bpenapis(?:an)?\b|\b(?:di|me)tapis\b", "Diksi puris 'tapis/pentapisan' dilarang; gunakan 'filter' atau 'penyaring'."),
    (r"\btembolok\b", "Diksi puris 'tembolok' dilarang; gunakan 'cache' atau 'buffer'."),
    (r"\bselaan\b", "Diksi puris 'selaan' dilarang; gunakan 'interupsi' atau 'interrupt'."),
    (r"\bderau\b", "Gunakan istilah standar ITB 'noise' (bukan 'derau')."),
    (r"\bgalat\b", "Gunakan istilah standar 'error' atau 'kesalahan' (bukan 'galat')."),
    (r"\blarik\b", "Diksi tidak lazim 'larik' dilarang; gunakan 'array'."),
    (r"\btunak\b", "Diksi puris 'tunak' dilarang; gunakan '\\textit{steady-state}' atau 'stasioner'."),
    (r"\bluapan\b", "Diksi tidak lazim 'luapan' dilarang; gunakan 'overflow'."),
    (r"\bcacak\b", "Diksi puris 'cacak' dilarang; gunakan 'tegak lurus' atau 'normal'."),
    (r"\bmengejawantahkan\b|\bkeniscayaan\b|\btataran\b", "Diksi puris/klise dilarang."),
    # Conjunctions, EYD V commas & leftover Markdown
    (r",\s+namun\b", "Konjungsi antarkalimat 'namun' jangan ditaruh setelah koma di tengah kalimat; gunakan ', tetapi'."),
    (r",\s+sehingga\b", "Menurut kaidah EYD V, jangan taruh koma sebelum anak kalimat 'sehingga' setelah induk kalimat."),
    (r"`[^`\n]{1,80}`", "Sintaks backtick Markdown (`kode`) tertinggal di LaTeX; gunakan \\code{...} atau \\texttt{...}."),
    (r"(?:^|[\s(])\*(?![\s\*\{])[A-Za-z0-9][^*$\n]{1,40}\*(?=[\s.,;:)])", "Sintaks miring Markdown (*kata*) tertinggal di LaTeX; gunakan \\textit{...}."),
    (r"\*\*[^*\n]{1,120}\*\*", "Sintaks tebal Markdown (**kata**) tertinggal di LaTeX; gunakan \\textbf{...}."),
]

INDEPENDENCE_REGEX = [
    (r"\bModul\s*0?[0-6]\b", "Rujukan ke Modul 00--06 dilarang pada pembahasan soal independen."),
    (r"\bpada modul\b|\blihat modul\b|\bdi dalam modul\b|\bmodul materi\b", "Rujukan ke modul materi dilarang."),
    (r"\bBab\s*[1-9](?:\.\d+)?\b", "Rujukan ke nomor Bab buku materi dilarang pada bank soal/simulasi."),
    (r"\bSubbab\s*[1-9]\.\d+\b", "Rujukan ke nomor Subbab dilarang pada bank soal/simulasi."),
    (r"\bseperti pada (Soal|Problem|Nomor)\b", "Rujukan lintas soal dilarang."),
    (r"\blihat (Soal|Problem|Nomor|pembahasan sebelumnya)\b", "Rujukan lintas soal dilarang."),
    (r"\bgunakan hasil (dari )?(Soal|Problem|Nomor)\b", "Rujukan lintas soal dilarang."),
    (r"\bidentik dengan (Soal|Problem|Nomor)\b", "Rujukan lintas soal dilarang; tulis pembahasan penuh secara mandiri."),
]

MATH_ENV_NAMES = (
    "equation", "equation*", "align", "align*", "gather", "gather*",
    "multline", "multline*", "eqnarray", "eqnarray*", "flalign", "flalign*"
)
MATH_BEGIN_RE = re.compile(r"\\begin\{(" + "|".join(re.escape(e) for e in MATH_ENV_NAMES) + r")\}")
MATH_END_RE = re.compile(r"\\end\{(" + "|".join(re.escape(e) for e in MATH_ENV_NAMES) + r")\}")
INCLUDEGRAPHICS_RE = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")


def resolve_image_path(ref: str) -> Path | None:
    """Resolve an \\includegraphics path against SRC_DIR and FIGURES_DIR."""
    ref_clean = ref.strip()
    exts = ["", ".png", ".jpg", ".jpeg", ".pdf"]
    for base in (FIGURES_DIR, SRC_DIR):
        for ext in exts:
            cand = base / f"{ref_clean}{ext}"
            if cand.is_file():
                return cand
    return None


def check_narrative_exclamation(line_text: str, in_display_math: bool) -> bool:
    """Return True if a narrative '!' exists outside LaTeX math/syntax."""
    if in_display_math:
        return False
    cleaned = re.sub(r"\\!", "", line_text)
    cleaned = re.sub(r"\{!\}", "", cleaned)
    cleaned = re.sub(r"\[![htbpH]+\]", "", cleaned)
    cleaned = re.sub(r"\$\([^)]*\)\$", "", cleaned)
    cleaned = re.sub(r"![0-9]+!", "", cleaned)
    cleaned = re.sub(r"[A-Za-z]+![0-9]+", "", cleaned)
    cleaned = re.sub(r"\\\[.*?\\\]", "", cleaned)
    cleaned = re.sub(r"\$[^$]*\$", "", cleaned)
    cleaned = re.sub(r"\\(?:code|texttt)\{[^}]*!=[^}]*\}", "", cleaned)
    cleaned = re.sub(r"(?<![A-Za-z])[0-9nsmkN]!(?=[\s\\,\.\*\)\}]|$)", "", cleaned)
    return "!" in cleaned


def lint_tex_file(key: str, tex_path: Path) -> list[str]:
    issues = []
    lines = tex_path.read_text(encoding="utf-8").splitlines()
    in_listing = False
    display_math_depth = 0

    has_part1 = False
    has_part2 = False
    in_part1 = False

    for idx, raw in enumerate(lines, 1):
        if re.search(r"\\begin\{lstlisting\}", raw):
            in_listing = True
        line_no_comment = re.sub(r"(?<!\\)%.*$", "", raw) if not in_listing else raw

        if not line_no_comment.strip():
            if re.search(r"\\end\{lstlisting\}", raw):
                in_listing = False
            continue

        # Track Bagian I / Bagian II state for independent targets
        if key in INDEPENDENT_TARGETS:
            if re.search(r"\\fiselpartbanner\{[^}]*BAGIAN\s+I\b(?![I])", line_no_comment, flags=re.IGNORECASE):
                has_part1 = True
                in_part1 = True
            elif re.search(r"\\fiselpartbanner\{[^}]*BAGIAN\s+II\b", line_no_comment, flags=re.IGNORECASE):
                has_part2 = True
                in_part1 = False

            if in_part1:
                if re.search(r"\\fiselsolution\b|\\fiselanswer\b|\\begin\{fiselexample\}", line_no_comment):
                    issues.append(f"{tex_path.name}:{idx}: [INDEPENDENSI] Bagian I tidak boleh memuat solusi/jawaban -> {line_no_comment.strip()[:110]}")

        # Verify every \includegraphics target exists and is non-empty
        for m_img in INCLUDEGRAPHICS_RE.finditer(line_no_comment):
            img_ref = m_img.group(1)
            resolved = resolve_image_path(img_ref)
            if resolved is None:
                issues.append(f"{tex_path.name}:{idx}: File gambar \\includegraphics{{{img_ref}}} tidak ditemukan di figures/ atau latex-src/.")
            elif resolved.stat().st_size == 0:
                issues.append(f"{tex_path.name}:{idx}: File gambar \\includegraphics{{{img_ref}}} berukuran 0 byte.")

        # Universal checks apply to every line
        for pat, msg in UNIVERSAL_FORBIDDEN_REGEX:
            if re.search(pat, line_no_comment, flags=re.IGNORECASE):
                issues.append(f"{tex_path.name}:{idx}: {msg} -> {line_no_comment.strip()[:110]}")

        if in_listing:
            comment_parts = []
            m_line = re.search(r"//(.*)$", raw)
            if m_line:
                comment_parts.append(m_line.group(1))
            m_hash = re.search(r"#(?!(?:include|define|if|ifdef|ifndef|elif|else|endif|pragma)\b)(.*)$", raw)
            if m_hash:
                comment_parts.append(m_hash.group(1))
            for m_blk in re.finditer(r"/\*(.*?)\*/", raw):
                comment_parts.append(m_blk.group(1))
            for cpart in comment_parts:
                for pat, msg in FORBIDDEN_PROSE_REGEX:
                    if re.search(pat, cpart, flags=re.IGNORECASE):
                        issues.append(f"{tex_path.name}:{idx} [komentar kode]: {msg} -> {raw.strip()[:110]}")
                if "!" in cpart:
                    issues.append(f"{tex_path.name}:{idx} [komentar kode]: Tanda seru naratif '!' dilarang -> {raw.strip()[:110]}")
            if re.search(r"\\end\{lstlisting\}", raw):
                in_listing = False
            continue

        # Update display math tracking for multiline equations
        starts_math = len(MATH_BEGIN_RE.findall(line_no_comment)) + len(re.findall(r"(?<!\\)\\\[", line_no_comment))
        ends_math = len(MATH_END_RE.findall(line_no_comment)) + len(re.findall(r"(?<!\\)\\\]", line_no_comment))
        was_in_math = display_math_depth > 0
        display_math_depth = max(0, display_math_depth + starts_math - ends_math)
        in_display_math_line = was_in_math or (display_math_depth > 0) or (starts_math > 0 and ends_math > 0)

        # Allow exact verbatim exam spelling inside \verbatimexam{...}
        line_for_prose = re.sub(r"\\verbatimexam\{[^}]*\}", "", line_no_comment)
        for pat, msg in FORBIDDEN_PROSE_REGEX:
            if re.search(pat, line_for_prose, flags=re.IGNORECASE):
                issues.append(f"{tex_path.name}:{idx}: {msg} -> {line_no_comment.strip()[:110]}")

        # Case-sensitive check for mid-sentence 'namun'
        if re.search(r"[a-z0-9\)\}\$]\s+namun\b", line_for_prose):
            issues.append(f"{tex_path.name}:{idx}: Hindari 'namun' di tengah kalimat; gunakan 'tetapi' -> {line_no_comment.strip()[:110]}")

        if key in INDEPENDENT_TARGETS:
            line_for_indep = re.sub(r"\\(?:usepackage|documentclass)(?:\[[^\]]*\])?\{[^}]*\}", "", line_for_prose)
            for pat, msg in INDEPENDENCE_REGEX:
                if re.search(pat, line_for_indep, flags=re.IGNORECASE):
                    issues.append(f"{tex_path.name}:{idx}: [INDEPENDENSI] {msg} -> {line_no_comment.strip()[:110]}")

        if check_narrative_exclamation(line_for_prose, in_display_math_line):
            issues.append(f"{tex_path.name}:{idx}: Tanda seru naratif '!' dilarang -> {line_no_comment.strip()[:110]}")

    if key in INDEPENDENT_TARGETS and (not has_part1 or not has_part2):
        issues.append(f"{tex_path.name}:1: [INDEPENDENSI] Wajib memiliki banner Bagian I dan Bagian II via \\fiselpartbanner.")

    return issues


def find_latex_compiler() -> tuple[str, str]:
    """Return (engine_kind, executable_path): preferring tectonic when available or latexmk."""
    extra_dirs = (
        glob.glob(os.path.expanduser("~/.TinyTeX/bin/*"))
        + glob.glob(os.path.expanduser("~/.cache/codex-runtimes/codex-texlive/*/bin/*"))
    )
    search_path = os.pathsep.join([*extra_dirs, os.environ.get("PATH", "")])

    tectonic_candidates = [
        shutil.which("tectonic", path=search_path),
        os.path.expanduser("~/.codex/.tmp/bundled-marketplaces/openai-bundled/plugins/latex/bin/tectonic"),
    ]
    for cand in tectonic_candidates:
        if cand and Path(cand).is_file():
            return ("tectonic", str(Path(cand)))

    latexmk = shutil.which("latexmk", path=search_path)
    pdflatex = shutil.which("pdflatex", path=search_path)
    if latexmk and pdflatex:
        return ("latexmk", latexmk)

    raise RuntimeError("No LaTeX compiler found (neither tectonic nor latexmk+pdflatex).")


def compile_and_audit(key: str, strict: bool = True) -> dict:
    tex_name, out_pdf = TARGETS[key]
    tex_path = SRC_DIR / tex_name
    if not tex_path.exists():
        raise FileNotFoundError(f"Missing LaTeX source: {tex_path}")

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    lint_errors = lint_tex_file(key, tex_path)
    if lint_errors:
        raise ValueError(f"LINT FAILED ({len(lint_errors)} issues) in {tex_name}:\n  " + "\n  ".join(lint_errors[:30]))

    t_build = BUILD_DIR / key
    t_build.mkdir(parents=True, exist_ok=True)

    engine_kind, engine_bin = find_latex_compiler()
    env = os.environ.copy()
    common_dir = str(SRC_DIR / "common")
    figures_dir = str(FIGURES_DIR)

    if engine_kind == "tectonic":
        cmd = [
            engine_bin,
            "--keep-logs",
            "-Z", f"search-path={common_dir}",
            "-Z", f"search-path={figures_dir}",
            "-Z", f"search-path={SRC_DIR}",
            "-o", str(t_build),
            str(tex_path),
        ]
    else:
        bin_dir = str(Path(engine_bin).parent)
        env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
        env["TEXINPUTS"] = f"{common_dir}:{figures_dir}:{str(SRC_DIR)}:{env.get('TEXINPUTS', '')}"
        cmd = [
            engine_bin,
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
        raise RuntimeError(f"LaTeX compilation failed ({engine_kind}) for {tex_name}:\n{tail}\n{res.stderr[-800:]}\n{res.stdout[-800:]}")

    built_pdf = t_build / f"{tex_path.stem}.pdf"
    log_txt = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else (res.stdout + "\n" + res.stderr)

    undef_refs = re.findall(r"LaTeX Warning: (?:Reference|Citation) `[^']+' on page \d+ undefined", log_txt)
    undef_summary = re.findall(r"LaTeX Warning: There were undefined (?:references|citations)\.", log_txt)
    mult_labels = re.findall(r"LaTeX Warning: Label `[^']+' multiply defined\.", log_txt)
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
        if re.match(r"^\s*Package\s+\S+\s+Warning:", l)
    ]

    if strict and (undef_refs or undef_summary):
        raise ValueError(f"Undefined references/citations in {tex_name}: {undef_refs or undef_summary}")
    if strict and mult_labels:
        raise ValueError(f"Multiply defined labels in {tex_name}: {mult_labels}")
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

    # Note: cheat-sheet / summary targets intentionally have NO page-count limit.

    words = len(re.findall(r"\b\w+\b", raw_text))
    tex_src = tex_path.read_text(encoding="utf-8")
    tex_src_nocomment = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in tex_src.splitlines())
    source_fig_count = len(INCLUDEGRAPHICS_RE.findall(tex_src_nocomment))
    tikz_count = len(re.findall(r"\\begin\{tikzpicture\}", tex_src_nocomment))
    plot_count = len(re.findall(r"\\begin\{axis\}", tex_src_nocomment))
    eq_envs = len(re.findall(r"\\begin\{(equation|align|gather|multline)\*?\}", tex_src_nocomment)) + len(re.findall(r"\\\[", tex_src_nocomment))

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(built_pdf, out_pdf)

    stats = {
        "key": key,
        "engine": engine_kind,
        "tex": tex_name,
        "pdf": out_pdf.name,
        "pages": pages,
        "words": words,
        "source_figs": source_fig_count,
        "tikz_figs": tikz_count,
        "plots": plot_count,
        "total_figs": source_fig_count + tikz_count,
        "display_eq_blocks": eq_envs,
        "overfull_gt_3pt": len(overfulls) + len(overfull_vboxes),
    }
    print(
        f"  PASS {key:14s} ({engine_kind}) -> {out_pdf.name:62s} | {pages:2d} hal | {words:5d} kata | "
        f"{source_fig_count:2d} img + {tikz_count:2d} tikz | {plot_count:2d} plot"
    )
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", nargs="+", action="append", help="Specific target key(s), e.g. --target modul-01 modul-02.")
    ap.add_argument("--all", action="store_true", help="Require all defined targets to exist and pass.")
    ap.add_argument("--strict", action="store_true", default=True)
    ap.add_argument("--no-strict", dest="strict", action="store_false")
    ap.add_argument("--meta-out", type=str, default="")
    args = ap.parse_args()

    if args.all:
        keys = list(TARGETS.keys())
    elif args.target:
        keys = [item for sub in args.target for item in sub]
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
    tot_img = sum(r["source_figs"] for r in results)
    tot_t = sum(r["tikz_figs"] for r in results)
    tot_pl = sum(r["plots"] for r in results)
    print(f"\nSUMMARY ({len(results)} docs): {tot_p} pages | {tot_w} words | {tot_img} source figs | {tot_t} tikz figs | {tot_pl} vector plots")


if __name__ == "__main__":
    main()
