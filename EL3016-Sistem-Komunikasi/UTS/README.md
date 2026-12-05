# EL3016 Sistem Komunikasi (UTS)

Paket terstruktur untuk persiapan **Ujian Tengah Semester (UTS) EL3016 Sistem Komunikasi**, Sekolah Teknik Elektro dan Informatika (STEI) ITB, mencakup modulasi dan demodulasi amplitudo (DSB-SC, Full AM, SSB, VSB, FDM, dan penerima Superheterodyne), modulasi sudut (FM, PM, NBFM, WBFM, Aturan Carson, Fungsi Bessel $J_n(\beta)$, Kurva Universal, serta pemancar Armstrong), proses acak stasioner *Wide-Sense Stationary* (WSS), autokorelasi, Teorema Wiener-Khinchin, filtrasi LTI, serta analisis *bandpass noise*, $\text{SNR}_C$, $\text{SNR}_O$, *Figure of Merit* (FOM), dan *pre-emphasis/de-emphasis* pada sistem AM dan FM. Seluruh **8 dokumen (99 halaman, 44.103 kata, 48 gambar vektor TikZ/CircuiTikZ, 10 figur sumber resmi 300 DPI, 17 grafik vektor PGFPlots)** disusun dalam LaTeX native mengikuti silabus resmi SIX 53273 EL3016, buku teks acuan Simon Haykin (*Communication Systems*, Ed. 4) dan Schaum's Outline, slide kuliah resmi `Kuliah 1`--`Kuliah 3c` ITB, serta arsip resmi UTS 2016--2025, Latihan UTS, Kuis 1 (2025--2026), dan Bundel Elektroteknik 2018.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`tectonic`, keluarga huruf `NewTX` dan `TeX Gyre`, `babel`, `microtype`, `tikz`, `circuitikz`, `pgfplots`, `tcolorbox`, `graphicx`), memadukan skema modulator/demodulator, penerima Superheterodyne, pemancar Armstrong, dan grafik spektrum/Kurva Universal/PSD `PGFPlots` eksak dengan **10 aset figur sumber resmi 300 DPI** bebas watermark (tercatat pada `latex-src/assets/PROVENANCE_uts_materi.json` dan `latex-src/assets/PROVENANCE_uts_exams.json`) di `latex-src/assets/figures/`.
- Bahasa Indonesia akademik baku (EYD V) sesuai diksi kuliah Teknik Elektro ITB (tanpa kalimat retoris penuntun, tanpa kata ganti percakapan, tanpa tanda seru naratif, tanpa diksi puris arkais, dan tanpa karakter *em-dash*).
- Verifikasi programatik penuh atas setiap perhitungan suku antara maupun hasil akhir, tabel Fungsi Bessel $J_n(\beta)$, integrasi simbolik PSD/autokorelasi, dan ekspor kurva eksak melalui dua skrip uji di `latex-src/tools/` (`verify_el3016_uts_materi.py` dan `verify_el3016_uts_exams.py`).
- **Bank Soal 01**, **Bank Soal 02**, dan **Simulasi UTS** dipisah ketat menjadi **Bagian I (Naskah Soal Bersih)** dan **Bagian II (Pembahasan Mandiri)**: setiap penyelesaian dibuka dengan kotak strategi penyelesaian (`\strategypath`), berdiri sendiri tanpa merujuk modul materi maupun soal lain, serta dilengkapi kotak audit (`Audit Solusi Arsip` dan `Audit Naskah Asli`) atas kekeliruan solusi mahasiswa pada `Bundel_Sem6_2018.pdf` hlm. 58--60, typo batas pita UTS 2021 Nomor 2, konvensi $k_a$ & pindaian Kurva Universal UTS 2025 Nomor 2, dan typo redaksi Latihan UTS Nomor 1(e).
- ***Cheat Sheet* & Ringkasan Lengkap** (`6` halaman A4 dua kolom tanpa pemotongan materi): merangkum identitas trigonometri, pasangan dan sifat Transformasi Fourier, matriks perbandingan lengkap DSB-SC/Full AM/SSB/VSB/PM/NBFM/WBFM, penerima Superheterodyne dan FDM, tabel nilai Fungsi Bessel $J_n(\beta)$ ($\beta = 0{,}2\text{--}10{,}0$) beserta Kurva Universal 1%/2% vs Carson, resep proses acak WSS dan Wiener-Khinchin, *bandpass noise* $n_I/n_Q$, $\text{SNR}_C$/$\text{SNR}_O$/FOM, *pre-emphasis/de-emphasis*, skema pemancar Armstrong, serta **10 Jebakan Klasik UTS EL3016**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uts/`)

| Urutan | Cakupan Silabus UTS EL3016 | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| 1 | Modulasi & Demodulasi Amplitudo (DSB-SC, Deteksi Koheren, Costas Loop, Full AM, Indeks Modulasi, Detektor Selubung $RC$, SSB Transformasi Hilbert, VSB, FDM) serta Penerima Superheterodyne ($f_{\text{LO}}, f_{\text{im}}$) | 17 hal · 6.621 kata · 6 vektor · 3 sumber · 1 plot | [Modul 01](01-materi-uts/Modul-01_Modulasi-dan-Demodulasi-Amplitudo_serta-Penerima-Superheterodyne.pdf) |
| 2 | Modulasi Sudut FM & PM ($\theta_i(t), f_i(t)$), NBFM vs WBFM, Ekspansi Deret Bessel $J_n(\beta)$, Aturan Carson vs Kriteria 1% & Kurva Universal, Pemancar Armstrong, serta Diskriminator Frekuensi & PLL | 12 hal · 4.713 kata · 7 vektor · 2 sumber · 2 plot | [Modul 02](01-materi-uts/Modul-02_Modulasi-Sudut-FM-dan-PM_Aturan-Carson_serta-Kurva-Bessel.pdf) |
| 3 | Proses Acak Stasioner *Wide-Sense Stationary* (WSS), Fungsi Autokorelasi $R_X(\tau)$, Modulasi Fasa Acak Seragam, Teorema Wiener-Khinchin $S_X(f)$, Filtrasi LTI, AWGN, dan Dekomposisi *Bandpass Noise* ($n_I, n_Q$) | 10 hal · 4.511 kata · 4 vektor · 2 sumber · 2 plot | [Modul 03](01-materi-uts/Modul-03_Proses-Acak-Stasioner-WSS_Autokorelasi_dan-Power-Spectral-Density.pdf) |
| 4 | Analisis *Noise* dan *Figure of Merit* (FOM) Sistem DSB-SC, SSB, Full AM (Detektor Selubung & Efek Ambang), dan FM (PSD Parabolik $f^2$, $\text{FOM}_{\text{FM}} = \frac{3}{2}\beta^2$, Efek Ambang, serta *Pre-Emphasis/De-Emphasis*) | 10 hal · 4.297 kata · 4 vektor · 2 sumber · 2 plot | [Modul 04](01-materi-uts/Modul-04_Analisis-Noise-dan-Figure-of-Merit-Sistem-AM-dan-FM.pdf) |

### Tahap 2: Bank Soal Resmi & Pembahasan Mandiri (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian & Studi Kasus | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | Soal & Pembahasan Mandiri Resmi **UTS 2016**, **UTS 2017**, **UTS 2018**, **UTS 2020**, dan **UTS 2021** beserta pemetaan deduplikasi **Bundel 2018** (hlm. 55--63) dan kotak Audit Solusi Arsip atas kekeliruan solusi Bundel 2018 hlm. 58--60 serta typo UTS 2021 Nomor 2 | 17 hal · 7.546 kata · 9 vektor · 0 sumber · 2 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_UTS-EL3016_2016-2021_dan_Bundel-2018.pdf) |
| **Bank Soal 02** | Soal & Pembahasan Mandiri Resmi **UTS 2022**, **UTS 2025** (DSB-AM Koheren, AM/PM/FM Dua Nada + Kurva Universal 300 DPI, WSS AM Fasa Acak, Wiener-Khinchin), **Latihan UTS** (Bundel hlm. 64--66), **Kuis 1 2025**, dan **Kuis 1 2026** | 16 hal · 6.895 kata · 10 vektor · 1 sumber · 4 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_UTS-EL3016_2022-2025_Latihan-UTS_dan_Kuis-1.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UTS** | Kompendium Lengkap Tanpa Pemotongan: Identitas Trigonometri, Pasangan Fourier, Matriks AM/DSB-SC/SSB/VSB/PM/FM, Superheterodyne, Tabel Bessel $J_n(\beta)$ & Kurva Universal, WSS/Wiener-Khinchin, *Bandpass Noise* & FOM, Pemancar Armstrong, 10 Jebakan Klasik, dan Strategi Waktu | 6 hal · 4.537 kata · 3 vektor · 0 sumber · 1 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UTS_EL3016.pdf) |
| **Simulasi Prediksi UTS 2026/2027** | 4 Soal Integratif Mode Ujian Tutup Buku 110 Menit (DSB-SC Multinada & Superheterodyne, FM/PM Bessel 1% vs Carson & Armstrong, Proses Acak WSS/Wiener-Khinchin/LTI, serta Perbandingan FOM AM vs FM & *De-Emphasis*) beserta Pembahasan Mandiri dan Rubrik 100 Poin | 11 hal · 4.983 kata · 5 vektor · 0 sumber · 3 plot | [Simulasi UTS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UTS_EL3016_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh kode sumber `.tex`, paket gaya bersama (`common/el3016-comm.sty`, `common/el3016-blocks.sty`, `common/el3016-summary.sty`), penguji gaya/EYD V/independensi/provenansi/log (`build_and_lint.py`), skrip ekstraksi figur 300 DPI (`tools/extract_ref_figures.py`, `tools/extract_ref_uts_materi.py`, `tools/extract_ref_uts_exams.py`), serta kedua skrip verifikasi matematis (`tools/verify_el3016_uts_materi.py` dan `tools/verify_el3016_uts_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memeriksa seluruh perhitungan dan membangun ulang ke-8 PDF secara ketat:

```bash
cd latex-src
python3 tools/verify_el3016_uts_materi.py
python3 tools/verify_el3016_uts_exams.py
python3 tools/extract_ref_figures.py --verify
python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Inventaris lengkap berkas sumber resmi UTS (Haykin Ed. 4, Schaum's Outline, slide kuliah `Kuliah 1`--`Kuliah 3c`, `Trig_Cheat_Sheet_Reduced.pdf`, arsip ujian UTS 2016--2025, Latihan UTS, Kuis 1 2025--2026, serta Bundel 2018 hlm. 55--66) tercantum pada [`00-arsip-mentah/`](00-arsip-mentah/README.md).
