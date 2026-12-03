# EL3010 Pengolahan Sinyal Digital · Paket Persiapan UAS (ITB · Edisi v2 LaTeX Gaya Buku Proakis)

Paket terstruktur untuk persiapan **Ujian Akhir Semester (UAS) EL3010 Pengolahan Sinyal Digital (PSD)**, Teknik Elektro ITB. Seluruh **11 dokumen (113 halaman, 50.901 kata, 109 gambar vektor TikZ, 47 grafik vektor PGFPlots)** disusun dalam LaTeX native dengan gaya buku acuan **John G. Proakis & Dimitris G. Manolakis, *Digital Signal Processing: Principles, Algorithms, and Applications*, Ed. 4 (`[PrMa07]`)** dan **Diktat EL3010 ITB**.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`pdflatex`, `newtx` 10,5 pt, `babel-indonesian`, `microtype`, `tikz`, `pgfplots`, `tcolorbox`), menghasilkan 100% PDF vektor tanpa gambar raster (`\includegraphics`).
- Bahasa Indonesia akademik (EYD V) bergaya buku referensi yang distandardisasi sesuai diksi kuliah EL3010 ITB (tanpa padanan tidak lazim seperti *pentapisan*, *larik*, *kupu-kupu*, tanpa narasi pengisi, tanpa kalimat retoris penuntun, tanpa tanda seru naratif, dan tanpa *em-dash*).
- Penurunan matematis lengkap tanpa celah (*zero-gap derivations*) serta verifikasi simbolik dan numerik penuh (`latex-src/tools/verify_math_el3010.py`).
- **Bank Soal 01--03** dan **Simulasi UAS** dipisah menjadi **Bagian I (Naskah Soal Asli)** dan **Bagian II (Pembahasan Independen)**: setiap nomor diselesaikan tuntas secara mandiri tanpa merujuk modul materi, bab buku, maupun soal lain, dilengkapi kotak audit untuk kesalahan kunci/bundel arsip lama.
- ***Cheat Sheet*** terkunci tepat **3 halaman A4**: halaman 1--2 memetakan rumus resmi ujian (`[PrMa07]` Tabel 2--5 Transformasi-$z$/DTFT dan Tabel 1--2 DFT) beserta struktur dan desain filter; halaman 3 menyajikan *decision tree*, trik kalkulator saintifik, dan **10 Jebakan Klasik UAS EL3010**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uas/`)

| Urutan | Cakupan Silabus (`[PrMa07]`) | Hal. / Kata / Vektor | PDF |
|:---:|:---|:---:|:---:|
| 0 | Prasyarat Pra-UTS: Transformasi-$z$, ROC, PFE, ZIR/ZSR Satu Sisi, DTFT & Parseval (Bab 3--4) | 12 hal · 5.612 · 9 tikz · 3 plot | [Modul 00](01-materi-uas/Modul-00_Prasyarat-Pra-UTS_Transformasi-Z_dan_DTFT.pdf) |
| 1 | Mg 9--10 · Karakteristik Sistem LTI Domain Frekuensi & Filter Selektif (Bab 5: 5.1--5.4) | 15 hal · 6.776 · 13 tikz · 11 plot | [Modul 01](01-materi-uas/Modul-01_Mg09-10_Bab5_Respons-Frekuensi-LTI_dan_Filter-Selektif.pdf) |
| 2 | Mg 11 · DFT, Sifat DFT, *Filtering* Linear (*Overlap-Add/Save*), Analisis Frekuensi (Bab 7: 7.1--7.4) | 9 hal · 3.737 · 10 tikz · 7 plot | [Modul 02](01-materi-uas/Modul-02_Mg11_Bab7_DFT_Filtering-Linear_dan_Analisis-Frekuensi.pdf) |
| 3 | Mg 12 · *Fast Fourier Transform* (FFT *Radix-2* DIT/DIF, *Radix-4*, *Real-FFT*, Algoritma Goertzel) (Bab 8: 8.1--8.3) | 9 hal · 3.969 · 8 tikz · 1 plot | [Modul 03](01-materi-uas/Modul-03_Mg12_Bab8_Fast-Fourier-Transform-FFT.pdf) |
| 4 | Mg 13 · Struktur dan Implementasi Filter FIR & IIR (DF-I, DF-II, TDF-II, *Cascade*, Paralel, *Freq-Sampling*, *Lattice-Ladder*, FWL Q5) (Bab 9: 9.1--9.3) | 9 hal · 4.327 · 11 tikz · 0 plot | [Modul 04](01-materi-uas/Modul-04_Mg13_Bab9_Struktur-dan-Implementasi-Filter.pdf) |
| 5 | Mg 14--15 · Desain Filter Digital (FIR Tipe I--IV, *Windowing* + Kaiser, *Equiripple*, Diferensiator/Hilbert, IIR Butterworth/Chebyshev I, *Impulse Invariance*, *Bilinear*, Constantinides) (Bab 10: 10.1--10.4) | 10 hal · 4.693 · 13 tikz · 4 plot | [Modul 05](01-materi-uas/Modul-05_Mg14-15_Bab10_Desain-Filter-Digital_FIR_IIR_dan_Transformasi.pdf) |

### Tahap 2: Bank Soal Resmi & Pembahasan Independen (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian | Hal. / Kata / Vektor | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | UAS Resmi 2020/2021, 2021/2022, dan 2022/2023 (6 soal) + Kotak Audit Koreksi Solusi Arsip HME | 14 hal · 5.906 · 17 tikz · 9 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_UAS-EL3010_2020-2023.pdf) |
| **Bank Soal 02** | UAS Resmi Terbaru 2024/2025 & 2025/2026 (6 *problem* bahasa Inggris asli + pembahasan penuh terverifikasi) | 11 hal · 4.886 · 14 tikz · 5 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_UAS-EL3010_2024-2026.pdf) |
| **Bank Soal 03** | Ekstraksi 28 Halaman Bundel *Post Test* 2016--2018 (14 soal: PT3 2017, PT3 2018, PT4 2016, PT4 2017, PT5 2016) + Audit 13 Salah Cetak Bundel | 14 hal · 5.548 · 9 tikz · 6 plot | [Bank Soal 03](02-bank-soal-dan-pembahasan/Bank-Soal-03_Bundel-Post-Test-2016-2018.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. / Kata / Vektor | PDF |
|:---|:---|:---:|:---:|
| ***Cheat Sheet* & Strategi UAS** | Peta rumus resmi UAS (Tabel 2--5 Z/DTFT \& Tabel 1--2 DFT), struktur \& desain filter, *decision tree*, trik kalkulator, 10 jebakan klasik | 3 hal · 2.492 · 0 tikz · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Cheat-Sheet_dan_Strategi-UAS-Tutup-Buku_EL3010.pdf) |
| **Simulasi Prediksi UAS 2026/2027** | 3 soal sintesis mode ujian 120 menit (DF-II + ZIR/ZSR, *Radix-2* DIT FFT + *Overlap-Add*, FIR Hanning + IIR *Bilinear* & HPF) + kunci independen & rubrik 100 poin | 7 hal · 2.955 · 5 tikz · 1 plot | [Simulasi UAS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_EL3010_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh kode sumber `.tex`, paket gaya bersama (`common/el3010-proakis.sty`, `el3010-dsp.sty`, `el3010-cheat.sty`), penguji gaya/independensi/log (`build_and_lint.py`), serta skrip verifikasi matematis (`tools/verify_math_el3010.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memeriksa seluruh perhitungan dan membangun ulang ke-11 PDF:

```bash
cd latex-src
python3 tools/verify_math_el3010.py
make all   # atau: python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Seluruh berkas sumber asli (silabus, 7 PDF soal UAS resmi, 6 PDF solusi arsip HME, serta 28 foto berurutan hal.\ 170--197 beserta PDF gabungannya) tersimpan di [`00-arsip-mentah/`](00-arsip-mentah/README.md).
