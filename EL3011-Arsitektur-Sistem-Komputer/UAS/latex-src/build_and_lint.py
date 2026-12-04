#!/usr/bin/env python3
r"""
Strict LaTeX Build, EYD V / Anti-AI-Slop / Independence Linter, & Log Auditor for EL3011 UAS.

Checks enforced before any target is marked PASS:
  1. Prose & Anti-Slop Linter: blocks AI/tutor framing ("Mari kita", "Alur berpikir",
     "Pada modul ini", "Bukan sekadar", conversational pronouns kita/kamu/Anda,
     em-dashes '—' or '---', narrative '!', non-standard KBBI forms, archaic purist
     terms such as tembolok/lini-pipa/peubah/larik/bati/mangkus/sangkil/piranti/tapis,
     mid-sentence ', namun' or ', sehingga', and leftover Markdown *...* or **...**).
  2. Source-Figure Gate: allows \includegraphics{...} and verifies that every referenced
     figure asset exists inside `figures/` (or `latex-src/`), while passing
     `-Z search-path=figures` to Tectonic.
  3. Natural ITB Engineering Diction: forbids literal calques (`irisan ALU`, `bendera`,
     `beban bertanda`, `cabang diambil`, `prediksi cabang`, `target cabang`,
     `register penahan/pipa`, `bingkai/penunjuk tumpukan`).
  4. Independence Gate (for bank-soal-01, bank-soal-02, simulasi-uas): blocks any
     cross-reference to Modul 00--05, textbook chapter numbers, or other exam problems.
  4. Clean compilation in isolated build directory (`build/`), copying verified PDFs
     to canonical output folders (uses latexmk/pdflatex when installed, or Tectonic).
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
UAS_DIR = SRC_DIR.parent
BUILD_DIR = SRC_DIR / "build"

TARGETS = {
    "modul-00": ("modul-00.tex", UAS_DIR / "01-materi-uas/Modul-00_ISA-RISC-V_Format-Instruksi_Data-Transfer_Prosedur-Stack-dan-Struktur-Data.pdf"),
    "modul-01": ("modul-01.tex", UAS_DIR / "01-materi-uas/Modul-01_Desain-Prosesor-RISC-V_ALU_Datapath-Single-Cycle-dan-Multicycle.pdf"),
    "modul-02": ("modul-02.tex", UAS_DIR / "01-materi-uas/Modul-02_Pipelining-Prosesor-RISC-V_Tahapan-Lima-Tingkat-dan-Analisis-Kinerja.pdf"),
    "modul-03": ("modul-03.tex", UAS_DIR / "01-materi-uas/Modul-03_Pipeline-Hazards_Forwarding-Stalling-dan-Branch-Prediction.pdf"),
    "modul-04": ("modul-04.tex", UAS_DIR / "01-materi-uas/Modul-04_Hirarki-Memori-dan-Cache_Direct-Mapped_Set-Associative-dan-AMAT.pdf"),
    "modul-05": ("modul-05.tex", UAS_DIR / "01-materi-uas/Modul-05_Virtual-Memory_Tabel-Halaman_TLB-dan-Integrasi-Cache.pdf"),
    "modul-06": ("modul-06.tex", UAS_DIR / "01-materi-uas/Modul-06_Suplemen-Kisi-Kisi-UAS_Teori-Dasar-Komputer_Kinerja-CPU_Integer_dan_IEEE-754.pdf"),
    "bank-soal-01": ("bank-soal-01.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-01_Latihan-Resmi-K03_dan_Tugas-RISC-V-2026.pdf"),
    "bank-soal-02": ("bank-soal-02.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-02_Kurasi-Arsip-UAS-Prosesor-Pipelining-Cache-dan-Virtual-Memory_RV32I.pdf"),
    "cheat-sheet": ("cheat-sheet.tex", UAS_DIR / "03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UAS_EL3011.pdf"),
    "simulasi-uas": ("simulasi-uas.tex", UAS_DIR / "03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_EL3011_2026-2027.pdf"),
}

INDEPENDENT_TARGETS = {"bank-soal-01", "bank-soal-02", "simulasi-uas"}

# Patterns checked in ALL lines (including code blocks)
UNIVERSAL_FORBIDDEN_REGEX = [
    (r"—|---", "Karakter em-dash ('—' atau '---') dilarang; gunakan koma, titik dua, tanda kurung, atau '--' rentang angka."),
]

# Patterns checked in prose and code comments (skipped inside raw code lines of lstlisting)
FORBIDDEN_PROSE_REGEX = [
    (r"Zero[- ]to[- ]Hero", "Jargon AI/tutor 'Zero-to-Hero' dilarang."),
    (r"Alur [Bb]erpikir", "Label tutor informal 'Alur berpikir' dilarang."),
    (r"\bMari kita\b", "Gaya percakapan 'Mari kita' dilarang."),
    (r"\bkita\b", "Kata ganti percakapan 'kita' dilarang di buku teks akademik."),
    (r"\bkamu\b", "Kata ganti percakapan 'kamu' dilarang di buku teks akademik."),
    (r"\bAnda\b", "Kata ganti sapaan 'Anda' dilarang di buku teks akademik."),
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
    (r"\bkuadratis\b", "Bentuk baku KBBI adalah 'kuadratik' (bukan 'kuadratis')."),
    (r"\baritmetik\b", "Bentuk baku KBBI adalah 'aritmetika' (bukan 'aritmetik')."),
    (r"\bmengali\b", "Bentuk tidak baku 'mengali'; gunakan 'mengalikan'."),
    (r"\bmensubstitusi(?:kan)?\b", "Peluluhan KBBI: gunakan 'menyubstitusi(kan)'."),
    (r"\bmengkonvolusi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengonvolusi(kan)'."),
    (r"\bmengkonversi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengonversi(kan)'."),
    (r"\bmengkompilasi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengompilasi(kan)'."),
    (r"\bmengkonfigurasi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengonfigurasi(kan)'."),
    (r"\bmengkomunikasi(?:kan)?\b", "Peluluhan KBBI: gunakan 'mengomunikasikan'."),
    (r"\bmencek\b", "Bentuk tidak baku 'mencek'; gunakan 'memeriksa' atau 'menguji'."),
    (r"\bmenyederhana\b", "Bentuk tidak baku 'menyederhana'; gunakan 'disederhanakan menjadi'."),
    (r"\bantar\s+muka\b", "Penulisan baku KBBI EYD V adalah 'antarmuka' (serangkai)."),
    # Archaic / purist terminology banned (including Computer Architecture purist jargon)
    (r"\btembolok\b", "Diksi puris 'tembolok' dilarang; gunakan 'cache'."),
    (r"\blini[-\s]?pipa\b|\blinipipa\b", "Diksi puris 'lini-pipa' dilarang; gunakan 'pipeline'."),
    (r"\bpeubah\b", "Diksi puris 'peubah' dilarang; gunakan 'variabel'."),
    (r"\blarik\b", "Diksi tidak lazim 'larik' dilarang; gunakan 'array'."),
    (r"\bbati\b", "Diksi puris arkais 'bati' dilarang; gunakan 'penguatan'."),
    (r"\bmangkus\b|\bsangkil\b", "Diksi puris arkais 'mangkus/sangkil' dilarang; gunakan 'efektif/efisien'."),
    (r"\bpiranti\b", "Diksi arkais 'piranti' dilarang; gunakan 'perangkat' atau 'alat'."),
    (r"\b(?:pen)?tapis(?:an)?\b|\bpenapis(?:an)?\b|\b(?:di|me)tapis\b", "Diksi puris 'tapis/pentapisan' dilarang; gunakan 'filter' atau 'penyaring'."),
    (r"\bselaan\b", "Diksi puris 'selaan' dilarang; gunakan 'interupsi' atau 'interrupt'."),
    (r"\b(?:pen|di|ter|men)?cuplik(?:an)?\b", "Gunakan istilah standar ITB 'sampling/di-sampling/dibaca/sampel' (bukan 'cuplik/pencuplikan')."),
    (r"\bderau\b", "Gunakan istilah standar ITB 'noise' (bukan 'derau')."),
    (r"\bgalat\b", "Gunakan istilah standar 'error' atau 'kesalahan' (bukan 'galat')."),
    (r"\btunak\b", "Diksi puris 'tunak' dilarang; gunakan 'steady-state'."),
    (r"\bluapan\b", "Diksi tidak lazim 'luapan' dilarang; gunakan 'overflow'."),
    (r"\bmengejawantahkan\b|\bkeniscayaan\b|\btataran\b", "Diksi puris/klise dilarang."),
    # Rigid literal translations of standard ITB EE/Computer Architecture terms
    (r"\birisan\s+(?:ALU|1-?bit)\b", "Terjemahan kaku 'irisan ALU/1-bit' dilarang; gunakan 'ALU 1-bit' atau '\\textit{ALU slice}'."),
    (r"\bbendera\b", "Terjemahan kaku 'bendera' dilarang; gunakan '\\textit{flag}' (mis. '\\textit{flag Zero}')."),
    (r"\bbeban\s+(?:tak\s+)?bertanda\b", "Terjemahan kaku 'beban bertanda/tak bertanda' dilarang; gunakan '\\textit{signed load}' / '\\textit{unsigned load}'."),
    (r"\bcabang\s+(?:tidak\s+)?diambil\b", "Terjemahan kaku 'cabang diambil/tidak diambil' dilarang; gunakan '\\textit{branch taken}' / '\\textit{branch not taken}'."),
    (r"\bprediksi\s+cabang\b", "Terjemahan kaku 'prediksi cabang' dilarang; gunakan '\\textit{branch prediction}'."),
    (r"\btarget\s+cabang\b", "Terjemahan kaku 'target cabang' dilarang; gunakan '\\textit{branch target}'."),
    (r"\bregister\s+(?:penahan|pipa)\b", "Terjemahan kaku 'register penahan/pipa' dilarang; gunakan '\\textit{pipeline register}'."),
    (r"\b(?:bingkai|penunjuk)\s+tumpukan\b", "Terjemahan kaku 'bingkai/penunjuk tumpukan' dilarang; gunakan '\\textit{stack frame}' / '\\textit{stack pointer}'."),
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
    (r"\bBab\s*[1-9]\b", "Rujukan ke nomor Bab buku materi dilarang pada bank soal/simulasi."),
    (r"\b(Patterson|Hennessy|COD)\b", "Rujukan ke buku ajar dilarang pada pembahasan soal independen."),
    (r"\bseperti pada (Soal|Problem|Nomor)\b", "Rujukan lintas soal dilarang."),
    (r"\blihat (Soal|Problem|Nomor|pembahasan sebelumnya)\b", "Rujukan lintas soal dilarang."),
    (r"\bgunakan hasil (dari )?(Soal|Problem|Nomor)\b", "Rujukan lintas soal dilarang."),
    (r"\bidentik dengan (Soal|Problem|Nomor)\b", "Rujukan lintas soal dilarang; tulis pembahasan penuh secara mandiri."),
]


def check_narrative_exclamation(line_text: str) -> bool:
    """Return True if a narrative '!' exists outside LaTeX math/syntax."""
    cleaned = re.sub(r"\\!", "", line_text)
    cleaned = re.sub(r"\{!\}", "", cleaned)
    cleaned = re.sub(r"\[![htbpH]+\]", "", cleaned)
    cleaned = re.sub(r"\$\([^)]*\)\$", "", cleaned)
    cleaned = re.sub(r"![0-9]+!", "", cleaned)
    cleaned = re.sub(r"[A-Za-z]+![0-9]+", "", cleaned)
    cleaned = re.sub(r"\$[^$]*\$", "", cleaned)
    cleaned = re.sub(r"\\(?:code|texttt)\{[^}]*!=[^}]*\}", "", cleaned)
    cleaned = re.sub(r"(?<![A-Za-z])[0-9nsmkN]!(?=[\s\\,\.\*\)\}]|$)", "", cleaned)
    return "!" in cleaned


def resolve_image_path(img_ref: str) -> Path | None:
    """Resolve an \\includegraphics argument inside figures/ or SRC_DIR."""
    ref = img_ref.strip()
    if not ref:
        return None
    candidates = [SRC_DIR / "figures" / ref, SRC_DIR / ref]
    if Path(ref).suffix == "":
        for ext in (".png", ".pdf", ".jpg", ".jpeg"):
            candidates.extend([SRC_DIR / "figures" / f"{ref}{ext}", SRC_DIR / f"{ref}{ext}"])
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def lint_tex_file(key: str, tex_path: Path) -> list[str]:
    issues = []
    lines = tex_path.read_text(encoding="utf-8").splitlines()
    in_listing = False

    for idx, raw in enumerate(lines, 1):
        # Detect lstlisting boundaries
        if re.search(r"\\begin\{lstlisting\}", raw):
            in_listing = True
        line_no_comment = re.sub(r"(?<!\\)%.*$", "", raw) if not in_listing else raw

        if not line_no_comment.strip():
            if re.search(r"\\end\{lstlisting\}", raw):
                in_listing = False
            continue

        # Universal checks apply to every line
        for pat, msg in UNIVERSAL_FORBIDDEN_REGEX:
            if re.search(pat, line_no_comment, flags=re.IGNORECASE):
                issues.append(f"{tex_path.name}:{idx}: {msg} -> {line_no_comment.strip()[:110]}")

        if in_listing:
            # Inside code blocks, check only comments (// ..., /* ... */, or # ... assembly comments)
            comment_parts = []
            m_line = re.search(r"//(.*)$", raw)
            if m_line:
                comment_parts.append(m_line.group(1))
            m_asm = re.search(r"#(?!(?:include|define|if|ifdef|ifndef|elif|else|endif|pragma)\b)(.*)$", raw)
            if m_asm:
                comment_parts.append(m_asm.group(1))
            for m_blk in re.finditer(r"/\*(.*?)\*/", raw):
                comment_parts.append(m_blk.group(1))
            for cpart in comment_parts:
                for pat, msg in FORBIDDEN_PROSE_REGEX:
                    flags = 0 if pat == r"\bAnda\b" else re.IGNORECASE
                    if re.search(pat, cpart, flags=flags):
                        issues.append(f"{tex_path.name}:{idx} [komentar kode]: {msg} -> {raw.strip()[:110]}")
                if "!" in cpart:
                    issues.append(f"{tex_path.name}:{idx} [komentar kode]: Tanda seru naratif '!' dilarang -> {raw.strip()[:110]}")
            if re.search(r"\\end\{lstlisting\}", raw):
                in_listing = False
            continue

        # Allow exact verbatim exam spelling inside \verbatimexam{...}
        line_for_prose = re.sub(r"\\verbatimexam\{[^}]*\}", "", line_no_comment)
        for pat, msg in FORBIDDEN_PROSE_REGEX:
            flags = 0 if pat == r"\bAnda\b" else re.IGNORECASE
            if re.search(pat, line_for_prose, flags=flags):
                issues.append(f"{tex_path.name}:{idx}: {msg} -> {line_no_comment.strip()[:110]}")

        # Case-sensitive check for mid-sentence 'namun'
        if re.search(r"[a-z0-9\)\}\$]\s+namun\b", line_for_prose):
            issues.append(f"{tex_path.name}:{idx}: Hindari 'namun' di tengah kalimat; gunakan 'tetapi' -> {line_no_comment.strip()[:110]}")

        if key in INDEPENDENT_TARGETS:
            line_for_indep = re.sub(r"\\(?:usepackage|documentclass)(?:\[[^\]]*\])?\{[^}]*\}", "", line_for_prose)
            for pat, msg in INDEPENDENCE_REGEX:
                if re.search(pat, line_for_indep, flags=re.IGNORECASE):
                    issues.append(f"{tex_path.name}:{idx}: [INDEPENDENSI] {msg} -> {line_no_comment.strip()[:110]}")

        if check_narrative_exclamation(line_for_prose):
            issues.append(f"{tex_path.name}:{idx}: Tanda seru naratif '!' dilarang -> {line_no_comment.strip()[:110]}")

        for img_m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", line_no_comment):
            img_ref = img_m.group(1).strip()
            if resolve_image_path(img_ref) is None:
                issues.append(
                    f"{tex_path.name}:{idx}: Berkas gambar '\\includegraphics{{{img_ref}}}' tidak ditemukan di figures/ atau {SRC_DIR.name}/."
                )

    return issues


def find_latex_compiler() -> tuple[str, str]:
    """Return (engine_kind, executable_path): ('latexmk', ...) or ('tectonic', ...)."""
    extra_dirs = (
        glob.glob(os.path.expanduser("~/.TinyTeX/bin/*"))
        + glob.glob(os.path.expanduser("~/.cache/codex-runtimes/codex-texlive/*/bin/*"))
    )
    search_path = os.pathsep.join([*extra_dirs, os.environ.get("PATH", "")])
    latexmk = shutil.which("latexmk", path=search_path)
    pdflatex = shutil.which("pdflatex", path=search_path)
    if latexmk and pdflatex:
        return ("latexmk", latexmk)

    tectonic_candidates = [
        shutil.which("tectonic", path=search_path),
        os.path.expanduser("~/.codex/.tmp/bundled-marketplaces/openai-bundled/plugins/latex/bin/tectonic"),
    ]
    for cand in tectonic_candidates:
        if cand and Path(cand).is_file():
            return ("tectonic", str(Path(cand)))

    raise RuntimeError("No LaTeX compiler found (neither latexmk+pdflatex nor tectonic).")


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

    engine_kind, engine_bin = find_latex_compiler()
    env = os.environ.copy()
    common_dir = str(SRC_DIR / "common")
    figures_dir = str(SRC_DIR / "figures")

    if engine_kind == "latexmk":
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
    else:
        cmd = [
            engine_bin,
            "--keep-logs",
            "-Z", f"search-path={common_dir}",
            "-Z", f"search-path={figures_dir}",
            "-Z", f"search-path={SRC_DIR}",
            "-o", str(t_build),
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
    tex_clean = "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in tex_src.splitlines())
    tikz_count = len(re.findall(r"\\begin\{tikzpicture\}", tex_clean))
    plot_count = len(re.findall(r"\\begin\{axis\}", tex_clean))
    circuit_count = len(re.findall(r"\\begin\{circuitikz\}", tex_clean))
    source_figs = len(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{[^}]+\}", tex_clean))
    eq_envs = len(re.findall(r"\\begin\{(equation|align|gather|multline)\*?\}", tex_clean)) + len(re.findall(r"\\\[", tex_clean))

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(built_pdf, out_pdf)

    stats = {
        "key": key,
        "engine": engine_kind,
        "tex": tex_name,
        "pdf": out_pdf.name,
        "pages": pages,
        "words": words,
        "tikz_figs": tikz_count,
        "circuit_figs": circuit_count,
        "source_figs": source_figs,
        "plots": plot_count,
        "display_eq_blocks": eq_envs,
        "overfull_gt_3pt": len(overfulls) + len(overfull_vboxes),
    }
    print(
        f"  PASS {key:14s} ({engine_kind}) -> {out_pdf.name:62s} | {pages:2d} hal | {words:5d} kata | "
        f"{tikz_count + circuit_count:2d} vektor | {source_figs:2d} sumber | {plot_count:2d} plot"
    )
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", action="append", nargs="+", help="Specific target key(s), e.g. --target modul-00 modul-01.")
    ap.add_argument("--all", action="store_true", help="Require all defined targets to exist and pass.")
    ap.add_argument("--strict", action="store_true", default=True)
    ap.add_argument("--no-strict", dest="strict", action="store_false")
    ap.add_argument("--meta-out", type=str, default="")
    args = ap.parse_args()

    if args.all:
        keys = list(TARGETS.keys())
    elif args.target:
        keys = [item for group in args.target for item in group]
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
    tot_t = sum(r["tikz_figs"] + r["circuit_figs"] for r in results)
    tot_s = sum(r["source_figs"] for r in results)
    tot_pl = sum(r["plots"] for r in results)
    print(f"\nSUMMARY ({len(results)} docs): {tot_p} pages | {tot_w} words | {tot_t} vector figs | {tot_s} source figs | {tot_pl} vector plots")


if __name__ == "__main__":
    main()
