#!/usr/bin/env python3
r"""
Strict LaTeX Build, EYD V / Anti-AI-Slop Linter, Provenance Auditor, & Log Auditor
for EL3016 Sistem Komunikasi (UAS).

Checks enforced before any target is marked PASS:
  1. Prose & Anti-Slop Linter: blocks AI/tutor framing ("Mari kita", "Alur berpikir",
     "Pada modul ini", "Bukan sekadar", conversational pronouns kita/kamu/Anda,
     em-dashes '—' or '---', narrative '!', non-standard KBBI forms including 'riil',
     'ekivalen', 'di mana', and hyphenated bound morphemes multi-/antar-/sub-/pasca-/non-
     before lowercase roots outside \textit{...}/\verbatimexam{...}, archaic purist terms
     (bati/mangkus/sangkil/piranti/tapis/peubah/tembolok/selaan/cuplik/derau/
     galat/larik/tunak/luapan), awkward calques, mid-sentence ', namun', ', sehingga',
     and leftover Markdown *...* or **...**).
  2. Figure Provenance Audit (audit_figure_provenance): verifies every \includegraphics
     asset exists on disk, has >= 300 DPI provenance metadata across assets/PROVENANCE*.json
     (source_pdf, page, dpi, bbox, citation), and carries 'Sumber:' inside the \caption{...}
     of its enclosing commfig block.
  3. Bagian II independence gate for bank-soal-01, bank-soal-02, and simulasi-uas.
  4. Clean compilation in isolated build directory (`build/`), copying verified PDFs
     to canonical output folders (uses latexmk/pdflatex when installed, or Tectonic).
  5. LaTeX log & PDF audit: 0 errors, 0 undefined references/citations, 0 package
     warnings, 0 Overfull \hbox/\vbox > 3.0pt, and 0 blank/near-empty pages.
     Cheat-sheet / summary documents have NO page-count limit.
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
ASSETS_DIR = SRC_DIR / "assets"
ASSETS_FIGURES_DIR = ASSETS_DIR / "figures"
FIGURES_DIR = SRC_DIR / "figures"

TARGETS = {
    "modul-01": ("modul-01.tex", UAS_DIR / "01-materi-uas/Modul-01_Variabel-Acak-Gaussian_Fungsi-Q_dan-Deteksi-Ambang-AWGN.pdf"),
    "modul-02": ("modul-02.tex", UAS_DIR / "01-materi-uas/Modul-02_Ortogonalisasi-Gram-Schmidt_dan_Representasi-Signal-Space.pdf"),
    "modul-03": ("modul-03.tex", UAS_DIR / "01-materi-uas/Modul-03_Penerima-Optimum_Correlator_Matched-Filter_dan-Probabilitas-Error.pdf"),
    "modul-04": ("modul-04.tex", UAS_DIR / "01-materi-uas/Modul-04_Formatting_Line-Coding_dan_Transmisi-Baseband-Biner.pdf"),
    "modul-05": ("modul-05.tex", UAS_DIR / "01-materi-uas/Modul-05_Modulasi-Bandpass-Biner_BASK_BPSK_BFSK_dan-Pengantar-M-ary.pdf"),
    "bank-soal-01": ("bank-soal-01.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-01_UAS-EL3016_2021-2024_dan_Kuis-2.pdf"),
    "bank-soal-02": ("bank-soal-02.tex", UAS_DIR / "02-bank-soal-dan-pembahasan/Bank-Soal-02_UAS-EL3016_2025-2026_dan_Studi-Kasus-Nguyen.pdf"),
    "cheat-sheet": ("cheat-sheet.tex", UAS_DIR / "03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UAS_EL3016.pdf"),
    "simulasi-uas": ("simulasi-uas.tex", UAS_DIR / "03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_EL3016_2026-2027.pdf"),
}

INDEPENDENT_TARGETS = {"bank-soal-01", "bank-soal-02", "simulasi-uas"}

# Patterns checked in ALL lines (including code blocks)
UNIVERSAL_FORBIDDEN_REGEX = [
    (r"—|---", "Karakter em-dash ('—' atau '---') dilarang; gunakan koma, titik dua, tanda kurung, atau '--' rentang angka."),
]

# Patterns checked in prose (outside \verbatimexam{...})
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
    (r"\b\w*linier\w*\b", "Bentuk tidak baku 'linier' (termasuk turunannya); gunakan 'linear'/'melinearisasi' (kecuali di dalam \\verbatimexam{...})."),
    (r"\bekivalen\w*\b", "Gunakan bentuk baku KBBI 'ekuivalen' (bukan 'ekivalen')."),
    (r"\bdi\s+mana\b", "Hindari konjungsi 'di mana' di kalimat deklaratif; gunakan 'dengan', 'ketika', 'tempat', atau pecah kalimat."),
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
    # Archaic / purist terminology banned
    (r"\bbati\b", "Diksi puris arkais 'bati' dilarang; gunakan 'penguatan'."),
    (r"\bmangkus\b|\bsangkil\b", "Diksi puris arkais 'mangkus/sangkil' dilarang; gunakan 'efektif/efisien'."),
    (r"\bpiranti\b", "Diksi arkais 'piranti' dilarang; gunakan 'perangkat' atau 'alat'."),
    (r"\b(?:pen)?tapis(?:an)?\b|\bpenapis(?:an)?\b|\b(?:di|me)tapis\b", "Diksi puris 'tapis/pentapisan' dilarang; gunakan 'filter' atau 'penyaring'."),
    (r"\bpeubah\b", "Diksi puris 'peubah' dilarang; gunakan 'variabel'."),
    (r"\btembolok\b", "Diksi puris 'tembolok' dilarang; gunakan 'cache' atau 'buffer'."),
    (r"\bselaan\b", "Diksi puris 'selaan' dilarang; gunakan 'interupsi' atau 'interrupt'."),
    (r"\b(?:pen|di|ter|men)?cuplik(?:an)?\b", "Gunakan istilah standar ITB 'sampling/sampel' (bukan 'cuplik/pencuplikan')."),
    (r"\bderau\b", "Gunakan istilah standar ITB 'noise' (bukan 'derau')."),
    (r"\bgalat\b", "Gunakan istilah standar 'error' atau 'kesalahan' (bukan 'galat')."),
    (r"\blarik\b", "Diksi tidak lazim 'larik' dilarang; gunakan 'array'."),
    (r"\btunak\b", "Diksi puris 'tunak' dilarang; gunakan 'steady-state' atau 'keadaan mantap'."),
    (r"\bluapan\b", "Diksi tidak lazim 'luapan' dilarang; gunakan 'overflow'."),
    (r"\bmengejawantahkan\b|\bkeniscayaan\b|\btataran\b", "Diksi puris/klise dilarang."),
    # Conjunctions & leftover Markdown
    (r",\s+namun\b", "Konjungsi antarkalimat 'namun' jangan ditaruh setelah koma di tengah kalimat; gunakan ', tetapi'."),
    (r",\s+sehingga\b", "EYD V: hindari tanda koma sebelum anak kalimat 'sehingga' di belakang induk kalimat."),
    (r"`[^`\n]{1,80}`", "Sintaks backtick Markdown (`kode`) tertinggal di LaTeX; gunakan \\code{...} atau \\texttt{...}."),
    (r"(?:^|[\s(])\*(?![\s\*\{])[A-Za-z0-9][^*$\n]{1,40}\*(?=[\s.,;:)])", "Sintaks miring Markdown (*kata*) tertinggal di LaTeX; gunakan \\textit{...}."),
    (r"\*\*[^*\n]{1,120}\*\*", "Sintaks tebal Markdown (**kata**) tertinggal di LaTeX; gunakan \\textbf{...}."),
]

# Patterns checked after stripping BOTH \verbatimexam{...} and \textit{...}
FORBIDDEN_NON_ITALIC_PROSE_REGEX = [
    (r"\briil\b", "Bentuk tidak baku 'riil'; gunakan 'real'.", re.IGNORECASE),
    (
        r"\b(?:[Mm]ulti|[Aa]ntar|[Ss]ub|[Pp]asca|[Nn]on)-[a-z]",
        "EYD V: bentuk terikat (multi/antar/sub/pasca/non) ditulis serangkai dengan kata dasar huruf kecil (kecuali istilah asing miring \\textit{...}).",
        0,
    ),
]

INDEPENDENCE_REGEX = [
    (r"\bModul\s*0?[0-6]\b", "Rujukan ke Modul 00--06 dilarang pada pembahasan soal independen."),
    (r"\bpada modul\b|\blihat modul\b|\bdi dalam modul\b|\bmodul materi\b", "Rujukan ke modul materi dilarang."),
    (r"\bseperti pada (Soal|Problem|Nomor)\b", "Rujukan lintas soal dilarang."),
    (r"\blihat (Soal|Problem|Nomor|pembahasan sebelumnya)\b", "Rujukan lintas soal dilarang."),
]


def resolve_figure_asset(ref: str) -> Path | None:
    """Return resolved Path if an \\includegraphics reference exists on disk."""
    clean = ref.strip()
    if not clean:
        return None
    p_rel = Path(clean)
    exts = [""] if p_rel.suffix else [".png", ".jpg", ".jpeg", ".pdf"]
    for base in (SRC_DIR, ASSETS_FIGURES_DIR, FIGURES_DIR):
        for ext in exts:
            cand = base / f"{clean}{ext}"
            if cand.is_file():
                return cand
    return None


def load_all_provenance() -> dict[str, dict]:
    """Load and merge all assets/PROVENANCE*.json registries keyed by filename and relpath."""
    merged: dict[str, dict] = {}
    if not ASSETS_DIR.exists():
        return merged
    for prov_file in sorted(ASSETS_DIR.glob("PROVENANCE*.json")):
        data = json.loads(prov_file.read_text(encoding="utf-8"))
        entries = data.get("figures", data) if isinstance(data, dict) else {}
        if isinstance(entries, dict):
            for k, v in entries.items():
                if not isinstance(v, dict):
                    continue
                merged[k] = v
                merged[Path(k).name] = v
                if "file" in v:
                    merged[str(v["file"])] = v
                    merged[Path(str(v["file"])).name] = v
        elif isinstance(entries, list):
            for v in entries:
                if isinstance(v, dict) and "file" in v:
                    merged[str(v["file"])] = v
                    merged[Path(str(v["file"])).name] = v
    return merged


def audit_figure_provenance(tex_path: Path) -> list[str]:
    """Verify every \\includegraphics file exists, has >=300 DPI provenance, and has Sumber: in commfig caption."""
    issues: list[str] = []
    raw_src = tex_path.read_text(encoding="utf-8")
    active_lines = [re.sub(r"(?<!\\)%.*$", "", ln) for ln in raw_src.splitlines()]
    active_src = "\n".join(active_lines)
    provenance = load_all_provenance()

    for idx, line in enumerate(active_lines, 1):
        for m_img in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", line):
            fig_ref = m_img.group(1).strip()
            resolved = resolve_figure_asset(fig_ref)
            if resolved is None:
                issues.append(
                    f"{tex_path.name}:{idx}: [PROVENANCE] File gambar '{fig_ref}' tidak ditemukan di {ASSETS_FIGURES_DIR} atau {SRC_DIR}."
                )
                continue

            entry = provenance.get(fig_ref) or provenance.get(resolved.name)
            if entry is None:
                issues.append(
                    f"{tex_path.name}:{idx}: [PROVENANCE] Gambar '{fig_ref}' tidak terdaftar di assets/PROVENANCE*.json."
                )
                continue

            dpi = entry.get("dpi", 0)
            if not isinstance(dpi, (int, float)) or dpi < 300:
                issues.append(
                    f"{tex_path.name}:{idx}: [PROVENANCE] Gambar '{fig_ref}' memiliki DPI={dpi} (< 300 DPI)."
                )
            for req_key in ("source_pdf", "page", "bbox", "citation"):
                if not entry.get(req_key):
                    issues.append(
                        f"{tex_path.name}:{idx}: [PROVENANCE] Metadata '{req_key}' hilang untuk '{fig_ref}'."
                    )
            cit = str(entry.get("citation", ""))
            if "Sumber:" not in cit:
                issues.append(
                    f"{tex_path.name}:{idx}: [PROVENANCE] Field citation untuk '{fig_ref}' harus memuat 'Sumber:'."
                )

    block_pat = re.compile(r"\\begin\{commfig\}(.*?)\\end\{commfig\}", flags=re.DOTALL)
    covered_imgs = 0
    for m_blk in block_pat.finditer(active_src):
        blk = m_blk.group(1)
        imgs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", blk)
        if not imgs:
            continue
        covered_imgs += len(imgs)
        cap_m = re.search(r"\\caption(?:\[[^\]]*\])?\{(.*)\}", blk, flags=re.DOTALL)
        if not cap_m or "Sumber:" not in cap_m.group(1):
            issues.append(
                f"{tex_path.name}: [PROVENANCE] Blok commfig untuk {imgs} wajib menyertakan 'Sumber:' di dalam \\caption{{...}}."
            )

    total_imgs = len(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", active_src))
    if covered_imgs < total_imgs:
        issues.append(
            f"{tex_path.name}: [PROVENANCE] Terdapat {total_imgs - covered_imgs} \\includegraphics di luar lingkungan commfig."
        )

    return issues


def check_narrative_exclamation(line_text: str) -> bool:
    """Return True if a narrative '!' exists outside LaTeX math/syntax."""
    cleaned = re.sub(r"\\!", "", line_text)
    cleaned = re.sub(r"\[![htbpH]+\]", "", cleaned)
    cleaned = re.sub(r"\$\([^)]*\)\$", "", cleaned)
    cleaned = re.sub(r"[A-Za-z]+(?:![0-9]+(?:![A-Za-z]+)?)+", "", cleaned)
    cleaned = re.sub(r"![0-9]+!", "", cleaned)
    cleaned = re.sub(r"\$[^$]*\$", "", cleaned)
    cleaned = re.sub(r"(?<![A-Za-z])[0-9nsmkN\)\}]!(?=[\s\\,\.\*\)\}\^_]|$)", "", cleaned)
    return "!" in cleaned


def lint_tex_file(key: str, tex_path: Path) -> list[str]:
    issues = []
    lines = tex_path.read_text(encoding="utf-8").splitlines()
    in_listing = False

    for idx, raw in enumerate(lines, 1):
        if re.search(r"\\begin\{lstlisting\}", raw):
            in_listing = True
        line_no_comment = re.sub(r"(?<!\\)%.*$", "", raw) if not in_listing else raw

        if not line_no_comment.strip():
            if re.search(r"\\end\{lstlisting\}", raw):
                in_listing = False
            continue

        for pat, msg in UNIVERSAL_FORBIDDEN_REGEX:
            if re.search(pat, line_no_comment, flags=re.IGNORECASE):
                issues.append(f"{tex_path.name}:{idx}: {msg} -> {line_no_comment.strip()[:110]}")

        if in_listing:
            if re.search(r"\\end\{lstlisting\}", raw):
                in_listing = False
            continue

        # Allow exact verbatim exam spelling inside \verbatimexam{...}
        line_for_prose = re.sub(r"\\verbatimexam\{[^}]*\}", "", line_no_comment)
        for pat, msg in FORBIDDEN_PROSE_REGEX:
            flags = 0 if pat == r"\bAnda\b" else re.IGNORECASE
            if re.search(pat, line_for_prose, flags=flags):
                issues.append(f"{tex_path.name}:{idx}: {msg} -> {line_no_comment.strip()[:110]}")

        # Strip \textit{...} and LaTeX labels/refs/includegraphics before checking EYD V bound morphemes & 'riil'
        line_no_italic = re.sub(r"\\textit\{[^}]*\}", "", line_for_prose)
        line_no_italic = re.sub(r"\\(?:label|ref|eqref|pageref|includegraphics|code|texttt)(?:\[[^\]]*\])?\{[^}]*\}", "", line_no_italic)
        for pat, msg, flags in FORBIDDEN_NON_ITALIC_PROSE_REGEX:
            if re.search(pat, line_no_italic, flags=flags):
                issues.append(f"{tex_path.name}:{idx}: {msg} -> {line_no_comment.strip()[:110]}")

        if re.search(r"[a-z0-9\)\}\$]\s+namun\b", line_for_prose):
            issues.append(f"{tex_path.name}:{idx}: Hindari 'namun' di tengah kalimat; gunakan 'tetapi' -> {line_no_comment.strip()[:110]}")

        if key in INDEPENDENT_TARGETS:
            line_for_indep = re.sub(r"\\(?:usepackage|documentclass)(?:\[[^\]]*\])?\{[^}]*\}", "", line_for_prose)
            for pat, msg in INDEPENDENCE_REGEX:
                if re.search(pat, line_for_indep, flags=re.IGNORECASE):
                    issues.append(f"{tex_path.name}:{idx}: [INDEPENDENSI] {msg} -> {line_no_comment.strip()[:110]}")

        if check_narrative_exclamation(line_for_prose):
            issues.append(f"{tex_path.name}:{idx}: Tanda seru naratif '!' dilarang -> {line_no_comment.strip()[:110]}")

    issues.extend(audit_figure_provenance(tex_path))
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
    ASSETS_FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    engine_kind, engine_bin = find_latex_compiler()
    env = os.environ.copy()
    common_dir = str(SRC_DIR / "common")
    assets_fig_dir = str(ASSETS_FIGURES_DIR)
    figures_dir = str(FIGURES_DIR)

    if engine_kind == "latexmk":
        bin_dir = str(Path(engine_bin).parent)
        env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
        env["TEXINPUTS"] = f"{common_dir}:{assets_fig_dir}:{figures_dir}:{str(SRC_DIR)}:{env.get('TEXINPUTS', '')}"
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
            "-Z", f"search-path={assets_fig_dir}",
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
    tex_active = "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in tex_src.splitlines())
    tikz_count = len(re.findall(r"\\begin\{tikzpicture\}", tex_active))
    plot_count = len(re.findall(r"\\begin\{(?:axis|semilogxaxis|semilogyaxis|loglogaxis)\}", tex_active))
    circuit_count = len(re.findall(r"\\begin\{circuitikz\}", tex_active))
    src_figs = len(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{[^}]+\}", tex_active))
    eq_envs = len(re.findall(r"\\begin\{(equation|align|gather|multline)\*?\}", tex_active)) + len(re.findall(r"\\\[", tex_active))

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
        "source_figs": src_figs,
        "plots": plot_count,
        "display_eq_blocks": eq_envs,
        "overfull_gt_3pt": len(overfulls) + len(overfull_vboxes),
    }
    print(
        f"  PASS {key:14s} ({engine_kind}) -> {out_pdf.name:62s} | {pages:2d} hal | {words:5d} kata | "
        f"{tikz_count + circuit_count:2d} vektor | {src_figs:2d} figur | {plot_count:2d} plot"
    )
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", action="append", help="Specific target key(s), e.g. modul-01.")
    ap.add_argument("--all", action="store_true", help="Require all defined targets to exist and pass.")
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
    tot_t = sum(r["tikz_figs"] + r["circuit_figs"] for r in results)
    tot_src = sum(r["source_figs"] for r in results)
    tot_pl = sum(r["plots"] for r in results)
    print(f"\nSUMMARY ({len(results)} docs): {tot_p} pages | {tot_w} words | {tot_t} vector figs | {tot_src} source figs | {tot_pl} vector plots")


if __name__ == "__main__":
    main()
