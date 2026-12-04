# EL3017 Sistem Tenaga Elektrik (UTS)

Paket terstruktur untuk persiapan **Ujian Tengah Semester (UTS) EL3017 Sistem Tenaga Elektrik**, Teknik Elektro ITB, mencakup fondasi sistem tiga fasa dan per-unit, transformator satu fasa dan tiga fasa, parameter dan model saluran transmisi, mesin arus searah (DC), serta mesin induksi dan mesin sinkron AC. Seluruh **9 dokumen (105 halaman, 39.690 kata, 47 gambar vektor TikZ/CircuiTikZ, 17 figur sumber resmi 300 DPI, 8 grafik vektor PGFPlots)** disusun dalam LaTeX native mengikuti silabus resmi SIX 53274 EL3017, slide kuliah Dr. Fathin Saifur Rahman, S.T., M.T., buku teks acuan (Chapman, Wildi, Saadat, Glover), serta arsip ujian UTS 2021/2022 dan CBT UTS 2025.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`tectonic`, keluarga huruf `NewTX` dan `TeX Gyre`, `babel`, `microtype`, `tikz`, `circuitikz`, `pgfplots`, `tcolorbox`, `graphicx`), memadukan skema diagram segaris (SLD), rangkaian ekivalen, diagram fasor, dan grafik `PGFPlots` dengan **14 aset figur sumber resmi 300 DPI** bebas watermark (tercatat pada `latex-src/assets/PROVENANCE_uts_materi.json` dan `latex-src/assets/PROVENANCE_uts_exams.json`) di `latex-src/assets/figures/`.
- Bahasa Indonesia akademik (EYD V) sesuai diksi kuliah Teknik Elektro ITB (tanpa kalimat retoris penuntun, tanpa kata ganti percakapan, tanpa tanda seru naratif, tanpa diksi puris arkais, dan tanpa karakter *em-dash*).
- Verifikasi programatik penuh atas setiap perhitungan suku antara maupun hasil akhir (daya kompleks 3-fasa, propagasi basis per-unit multizona, uji OC/SC transformator, parameter GMD/GMR dan matriks $ABCD$ saluran transmisi, motor DC dan starter bertingkat, rangkaian ekivalen Thevenin motor induksi, serta fasor, kurva kapabilitas, dan *governor droop* generator sinkron) melalui dua skrip uji di `latex-src/tools/` (`verify_el3017_uts_materi.py` dan `verify_el3017_uts_exams.py`).
- **Bank Soal 01**, **Bank Soal 02**, dan **Simulasi UTS** dipisah ketat menjadi **Bagian I (Naskah Soal Bersih)** dan **Bagian II (Pembahasan Mandiri)**: setiap penyelesaian dibuka dengan kotak strategi penyelesaian (`\strategypath`), berdiri sendiri tanpa merujuk modul materi maupun soal lain, serta dilengkapi kotak audit naskah asli (`Audit Naskah Asli`) atas cacat ekspor CBT 2025 (*mojibake* simbol, kunci angka No. 13 dan No. 24) dan diskrepansi basis tegangan $30\text{ kV}$ vs $33\text{ kV}$ pada arsip K02 UTS 2021/2022.
- ***Cheat Sheet* & Ringkasan Lengkap** (`3` halaman A4 padat dua kolom seimbang tanpa pemotongan materi): merangkum relasi 3-fasa dan koreksi faktor daya, algoritma per-unit 5 langkah, ekstraksi OC/SC dan matriks koneksi transformator 3-fasa, rumus GMD/GMR berkas dan matriks $ABCD$, pohon aliran daya mesin DC dan motor induksi, ekivalen Thevenin IEEE, kurva kapabilitas dan paralel *governor droop* mesin sinkron, serta **10 Jebakan Klasik UTS EL3017**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uts/`)

| Urutan | Cakupan Silabus UTS EL3017 | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| 1 | Sistem Tiga Fasa Seimbang, Daya Kompleks, Koreksi Faktor Daya, Diagram Segaris (SLD), dan Sistem Per-Unit Multizona | 12 hal · 4.732 kata · 5 vektor · 1 sumber · 0 plot | [Modul 01](01-materi-uts/Modul-01_Sistem-Tiga-Fasa_Daya-Kompleks_dan-Sistem-Per-Unit.pdf) |
| 2 | Transformator Satu Fasa dan Tiga Fasa: Rangkaian Ekivalen, Uji OC/SC, Koneksi $\text{Y}/\Delta$, Regulasi Tegangan, Efisiensi, dan Operasi Paralel | 9 hal · 3.770 kata · 6 vektor · 0 sumber · 1 plot | [Modul 02](01-materi-uts/Modul-02_Transformator-Satu-Fasa-dan-Tiga-Fasa.pdf) |
| 3 | Parameter dan Model Saluran Transmisi: Resistansi AC, Induktansi dan Kapasitansi GMD/GMR Berkas, Model Pendek/Menengah Nominal-$\pi$/Panjang $ABCD$, dan Efek Ferranti | 9 hal · 3.593 kata · 5 vektor · 0 sumber · 1 plot | [Modul 03](01-materi-uts/Modul-03_Parameter-dan-Model-Saluran-Transmisi.pdf) |
| 4 | Dasar Konversi Energi Elektromekanik dan Mesin Arus Searah (DC): Komutasi, Penguatan Terpisah/*Shunt*/Seri/Kompon, Aliran Daya, Karakteristik Torka--Kecepatan, dan Starter Bertingkat | 11 hal · 4.006 kata · 6 vektor · 8 sumber · 1 plot | [Modul 04](01-materi-uts/Modul-04_Mesin-Arus-Searah-DC.pdf) |
| 5 | Mesin Induksi Tiga Fasa (Ekivalen IEEE Thevenin, Aliran Daya, Torka Maksimum, *Starting*) dan Mesin Sinkron AC (Diagram Fasor, Eksitasi, Kurva Kapabilitas, AVR/Governor, Operasi Paralel) | 12 hal · 4.449 kata · 6 vektor · 1 sumber · 2 plot | [Modul 05](01-materi-uts/Modul-05_Mesin-Induksi-dan-Mesin-Sinkron.pdf) |

### Tahap 2: Bank Soal Resmi & Soal Analitis Esai (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian & Studi Kasus | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | Rekonstruksi Terkurasi 24 Soal CBT UTS EL3017 2025 (Fondasi Tenaga, 3-Fasa, Daya Kompleks, Elektromagnetisme, Trafo, Mesin DC, Mesin Induksi/Sinkron) ditambah 3 Soal Analitis Lengkap UTS 2021/2022 & Tutorial K02 (termasuk Audit Basis $30\text{ kV}$ vs $33\text{ kV}$) | 22 hal · 7.400 kata · 2 vektor · 1 sumber · 0 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_Rekonstruksi-UTS-EL3017-2025_dan_Latihan-K02.pdf) |
| **Bank Soal 02** | 6 Soal Analitis Esai Multibagian Standar Ujian ITB (Chapman, Wildi, Saadat): Per-Unit 3-Zona & Gangguan Subtransien, Uji OC/SC & Bank Trafo $\text{Y-}\Delta$, Saluran 2-Berkas GMD/GMR & Nominal-$\pi$, Motor DC Shunt/Kompon & Starter 3-Tahap, Motor Induksi Thevenin IEEE, serta Generator Sinkron Fasor, Kurva Kapabilitas, & *Governor Droop* | 18 hal · 6.346 kata · 10 vektor · 3 sumber · 3 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_Soal-Analitis-Esai-UTS_Per-Unit_Trafo_Transmisi_dan_Mesin.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UTS** | Kompendium Lengkap 3-Fasa, Algoritma Per-Unit 5 Langkah, Ekstraksi OC/SC & Koneksi Trafo 3-Fasa, GMD/GMR Berkas & Matriks $ABCD$, Pohon Aliran Daya Mesin DC & Induksi, Thevenin IEEE, Kurva Kapabilitas & Paralel *Droop* Mesin Sinkron, dan 10 Jebakan Klasik UTS EL3017 | 3 hal · 2.089 kata · 4 vektor · 3 sumber · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UTS_EL3017.pdf) |
| **Simulasi Prediksi UTS 2026/2027** | 5 Soal Integratif Mode Ujian Tutup Buku 110 Menit (Koreksi PF $\Delta$ & Per-Unit 2-Zona, Bank Trafo $\Delta\text{-Y}$, Saluran Nominal-$\pi$ & Efek Ferranti, Motor DC & Motor Induksi Thevenin, serta Generator Sinkron Stabilitas Statis & Eksitasi $+15\%$) beserta Kunci Terverifikasi dan Rubrik 100 Poin | 9 hal · 3.305 kata · 3 vektor · 0 sumber · 0 plot | [Simulasi UTS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UTS_EL3017_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh kode sumber `.tex`, paket gaya bersama (`common/el3017-power.sty`, `common/el3017-circuits.sty`, `common/el3017-summary.sty`), penguji gaya/EYD V/independensi/provenansi/log (`build_and_lint.py`), skrip ekstraksi figur 300 DPI (`tools/extract_ref_figures.py`, `tools/extract_ref_uts_materi.py`, `tools/extract_ref_uts_exams.py`), serta kedua skrip verifikasi matematis (`tools/verify_el3017_uts_materi.py` dan `tools/verify_el3017_uts_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memeriksa seluruh perhitungan dan membangun ulang ke-9 PDF secara ketat:

```bash
cd latex-src
python3 tools/verify_el3017_uts_materi.py
python3 tools/verify_el3017_uts_exams.py
python3 tools/extract_ref_figures.py --verify
python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Inventaris berkas sumber resmi UTS (`4a_Mesin_DC.pdf`, `EL3017_UTS_25.pdf`, `Persiapan_UTS_K02_2026.pdf`, `Rangkuman_Mesin_Sinkron.pdf`, `Tutorial_Mesin_DC.pdf`) serta catatan batas repositori tercantum pada [`00-arsip-mentah/`](00-arsip-mentah/README.md).
