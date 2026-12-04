# EL3015 Sistem Kendali (UTS)

Paket terstruktur untuk persiapan **Ujian Tengah Semester (UTS) EL3015 Sistem Kendali**, Sekolah Teknik Elektro dan Informatika (STEI) ITB, mencakup fondasi umpan balik dan pemodelan sistem fisik SISO, representasi *state-space*, aljabar diagram blok dan *Signal Flow Graph* (Rumus Mason), analisis respons waktu orde-1 dan orde-2, kriteria kestabilan Routh-Hurwitz, *steady-state error* dan sensitivitas, penalaan pengendali PID Ziegler-Nichols, serta sketsa dan analisis *Root Locus*. Seluruh **9 dokumen (108 halaman, 45.629 kata, 47 gambar vektor TikZ/CircuiTikZ, 13 figur sumber resmi 300 DPI, 18 grafik vektor PGFPlots)** disusun dalam LaTeX native mengikuti silabus resmi SIX 53272 EL3015, buku teks acuan Norman S. Nise (*Control Systems Engineering*, Ed. 7), slide kuliah resmi EL3015 ITB, serta arsip ujian UTS 2021--2026, Kuis 1 2026, PR1--PR4, dan Bundel Elektroteknik 2018.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`tectonic`, keluarga huruf `NewTX` dan `TeX Gyre`, `babel`, `microtype`, `tikz`, `circuitikz`, `pgfplots`, `tcolorbox`, `graphicx`), memadukan skema rangkaian RLC/Op-Amp aktif, diagram blok SISO, *Signal Flow Graph*, dan grafik `PGFPlots` eksak dengan **13 aset figur sumber resmi 300 DPI** bebas watermark (tercatat pada `latex-src/assets/PROVENANCE_uts_materi.json` dan `latex-src/assets/PROVENANCE_uts_exams.json`) di `latex-src/assets/figures/`.
- Bahasa Indonesia akademik baku (EYD V) sesuai diksi kuliah Teknik Elektro ITB (tanpa kalimat retoris penuntun, tanpa kata ganti percakapan, tanpa tanda seru naratif, tanpa diksi puris arkais, dan tanpa karakter *em-dash*).
- Verifikasi programatik penuh atas setiap perhitungan suku antara maupun hasil akhir serta ekspor koordinat eksak `PGFPlots` (respons *step* PID dan sketsa *Root Locus*) melalui dua skrip uji di `latex-src/tools/` (`verify_el3015_uts_materi.py` dan `verify_el3015_uts_exams.py`).
- **Bank Soal 01**, **Bank Soal 02**, dan **Simulasi UTS** dipisah ketat menjadi **Bagian I (Naskah Soal Bersih)** dan **Bagian II (Pembahasan Mandiri)**: setiap penyelesaian dibuka dengan kotak strategi penyelesaian (`\strategypath`), berdiri sendiri tanpa merujuk modul materi maupun soal lain, serta dilengkapi kotak audit (`Audit Solusi Arsip` dan `Audit Naskah Asli`) atas kekeliruan arsip lama (`EL3015_UTS_22_Solusi.pdf`, `EL3015_UTS_23_Solusi.pdf`, `PR4.pdf`), polaritas terminal Op-Amp UTS 2025 Soal 1, dan tanda penjumlah UTS 2026 Soal 2.
- ***Cheat Sheet* & Ringkasan Lengkap** (`5` halaman A4 dua kolom seimbang tanpa pemotongan materi): merangkum tabel Laplace dan PFE, pemodelan fisik (RLC, Op-Amp, translasi/rotasi, roda gigi, servomotor DC), *state-space* dan linearisasi Taylor, reduksi diagram blok dan Rumus Mason, respons orde-1/2 dan validitas pole dominan, Routh-Hurwitz (Kasus Khusus 1 & 2), *steady-state error* (*unity* & *non-unity feedback*, gangguan, sensitivitas), PID Ziegler-Nichols Metode 1 & 2, *checklist* 8 langkah *Root Locus*, serta **10 Jebakan Klasik UTS EL3015**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uts/`)

| Urutan | Cakupan Silabus UTS EL3015 | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| 1 | Konsep Umpan Balik (*Open-Loop* vs *Closed-Loop*), Linearisasi Deret Taylor, Pemodelan Jaringan RLC, Op-Amp Aktif, Mekanik Translasi/Rotasi, Roda Gigi, dan Servomotor DC | 14 hal · 5.609 kata · 9 vektor · 3 sumber · 2 plot | [Modul 01](01-materi-uts/Modul-01_Konsep-Umpan-Balik_dan_Pemodelan-Sistem-Fisik-SISO.pdf) |
| 2 | Representasi *State-Space* ($\mathbf{A},\mathbf{B},\mathbf{C},D$), Bentuk Kanonik *Phase-Variable*, Konversi $\mathbf{C}(s\mathbf{I}-\mathbf{A})^{-1}\mathbf{B}$, Aljabar Diagram Blok, *Signal Flow Graph*, dan Rumus Mason | 11 hal · 3.906 kata · 4 vektor · 2 sumber · 0 plot | [Modul 02](01-materi-uts/Modul-02_Representasi-State-Space_Diagram-Blok_dan-Aliran-Sinyal.pdf) |
| 3 | Analisis Respons Waktu Sistem Orde-1 ($\tau, T_r, T_s$) dan Orde-2 Standar ($\zeta, \omega_n, T_p, \%OS, T_s$), Geometri Bidang-$s$, Efek Pole/Zero Tambahan, serta Validitas Pole Dominan | 10 hal · 3.745 kata · 6 vektor · 2 sumber · 5 plot | [Modul 03](01-materi-uts/Modul-03_Analisis-Respons-Waktu-Orde-Satu-dan-Orde-Dua.pdf) |
| 4 | Kestabilan BIBO & Kriteria Routh-Hurwitz (Kasus Khusus 1 & 2), *Steady-State Error* ($K_p, K_v, K_a$), Tipe Sistem, Konversi *Non-Unity Feedback* ($G_e$), Penolakan Gangguan, dan Sensitivitas | 11 hal · 4.031 kata · 2 vektor · 2 sumber · 0 plot | [Modul 04](01-materi-uts/Modul-04_Kestabilan-Routh-Hurwitz_Error-Steady-State_dan-Sensitivitas.pdf) |
| 5 | Pengendali PID (P, I, D), Penalaan Ziegler-Nichols Metode 1 (Kurva Reaksi $S$) dan Metode 2 ($K_{\text{cr}}, P_{\text{cr}}$), serta Prosedur Lengkap 8 Langkah Sketsa & Analisis *Root Locus* | 9 hal · 3.610 kata · 5 vektor · 1 sumber · 5 plot | [Modul 05](01-materi-uts/Modul-05_Pengendali-PID-Ziegler-Nichols_dan_Sketsa-Root-Locus.pdf) |

### Tahap 2: Bank Soal Resmi & Pembahasan Mandiri (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian & Studi Kasus | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | Soal & Pembahasan Mandiri Resmi **UTS 2021** (*Belt Printer* SFG/Mason, Motor DC, $K_v$/Sensitivitas, Orde-2), **UTS 2022** (RLC Mason, Motor DC *Power Tools*, Umpan Balik Ganda, PID ZN-2), **UTS 2023** (Roda Gigi 3-Poros, *Non-Unity* SSE, PID ZN-2, *Root Locus* Lingkaran), dan 4 Pilihan Klasik **Bundel 2018** (beserta Audit Solusi Arsip 2022 & 2023) | 19 hal · 8.461 kata · 7 vektor · 1 sumber · 2 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_UTS-EL3015_2021-2023_dan_Bundel-2018.pdf) |
| **Bank Soal 02** | Soal & Pembahasan Mandiri Resmi **UTS 2025** (Op-Amp *Interface* + *Buffer* + *State-Space* Motor DC beserta Audit Polaritas Terminal, *Pitch* Pesawat F-4C Phantom PID ZN-2, *Root Locus* Tak Stabil), **UTS 2026** (Lengan Robot 1-DoF, PI Umpan Balik Positif, *Root Locus* Redaman Negatif), **Kuis 1 2026**, dan Pilihan **PR1--PR4** | 17 hal · 7.370 kata · 5 vektor · 2 sumber · 2 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_UTS-EL3015_2025-2026_dan_Kuis-PR.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UTS** | Kompendium Lengkap Tanpa Pemotongan: Tabel Laplace & PFE, Impedansi Fisik (RLC, Op-Amp, Mekanik, Roda Gigi, Motor DC), *State-Space*, Mason, Respons Orde-1/2, Routh-Hurwitz, *Steady-State Error* *Non-Unity*, PID Ziegler-Nichols, 8 Langkah *Root Locus*, 10 Jebakan Klasik, dan Strategi Waktu UTS | 5 hal · 3.697 kata · 4 vektor · 0 sumber · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UTS_EL3015.pdf) |
| **Simulasi Prediksi UTS 2026/2027** | 4 Soal Integratif Mode Ujian Tutup Buku 110 Menit (Op-Amp PI + Servomotor DC Beroda Gigi & *State-Space*, SFG Mason & *Non-Unity* SSE/Gangguan, PID ZN-2 & Respons Orde-2, serta *Root Locus* Pole Kompleks & Uji Validitas Pole Dominan) beserta Pembahasan Mandiri dan Rubrik 100 Poin | 12 hal · 5.200 kata · 5 vektor · 0 sumber · 2 plot | [Simulasi UTS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UTS_EL3015_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh kode sumber `.tex`, paket gaya bersama (`common/el3015-control.sty`, `common/el3015-diagrams.sty`, `common/el3015-summary.sty`), penguji gaya/EYD V/independensi/provenansi/log (`build_and_lint.py`), skrip ekstraksi figur 300 DPI (`tools/extract_ref_figures.py`, `tools/extract_ref_uts_materi.py`, `tools/extract_ref_uts_exams.py`), serta kedua skrip verifikasi matematis (`tools/verify_el3015_uts_materi.py` dan `tools/verify_el3015_uts_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memeriksa seluruh perhitungan dan membangun ulang ke-9 PDF secara ketat:

```bash
cd latex-src
python3 tools/verify_el3015_uts_materi.py
python3 tools/verify_el3015_uts_exams.py
python3 tools/extract_ref_figures.py --verify
python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Inventaris lengkap berkas sumber resmi UTS (Nise Ed. 7, slide kuliah `01a`--`02c`, arsip ujian UTS 2021--2026, solusi arsip 2022--2023, Kuis 1 2026, PR1--PR5, serta Bundel 2018) tercantum pada [`00-arsip-mentah/`](00-arsip-mentah/README.md).
