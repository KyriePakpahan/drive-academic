# EL3016 Sistem Komunikasi (UAS)

Paket terstruktur untuk persiapan **Ujian Akhir Semester (UAS) EL3016 Sistem Komunikasi**, Sekolah Teknik Elektro dan Informatika (STEI) ITB, mencakup silabus paruh kedua (Pekan 9--15, slide `Kuliah 3d`--`6f`, H. H. Nguyen & E. Shwedyk Bab 3--8, B. Sklar Ed. 2 Bab 2--4, dan S. Haykin Ed. 4 Bab 4--6: variabel acak Gaussian, fungsi $Q(z)$ dan deteksi ambang AWGN, ortogonalisasi Gram-Schmidt dan representasi *signal space*, penerima optimum *correlator*, *matched filter*, dan probabilitas *error*, *formatting*, *line coding* baseband dan kriteria Nyquist ISI, serta modulasi *bandpass* biner BASK/BPSK/DPSK/BFSK dan pengantar $M$-ary QPSK/$M$-PSK/$M$-QAM/$M$-FSK). Seluruh **9 dokumen (97 halaman, 39.387 kata, 64 gambar vektor TikZ, 16 figur sumber resmi 300 DPI, 17 grafik vektor PGFPlots)** disusun dalam LaTeX native mengikuti slide kuliah resmi EL3016 ITB, buku acuan utama, serta arsip resmi UAS 2021, UAS 2024/2025, UAS 2026, dan Kuis 2 2026.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`tectonic`, keluarga huruf `NewTX` serif & `TeX Gyre Heros` sans, palet *Royal Plum-Violet & Amber Carrier*, `babel` Indonesia, `microtype`, `tikz`, `circuitikz`, `pgfplots`, `tcolorbox`, `graphicx`), memadukan diagram ruang sinyal, blok korelator/*matched filter* dengan sakelar *sampler* bersih, konstelasi 2D Gray-coded, serta kurva eksak `PGFPlots` (PDF Gaussian, PSD, dan kurva BER semilog) dengan **16 aset figur sumber resmi 300 DPI bebas watermark** (`latex-src/assets/figures/`, teregistrasi pada `PROVENANCE_uas_materi.json` dan `PROVENANCE_uas_exams.json`).
- Bahasa Indonesia akademik (EYD V) sesuai diksi kuliah Teknik Elektro ITB (istilah baku *linear*, *real*, *ekuivalen*, *analisis*, *filter*, *sampel*, *noise*, *error*, *sampling*, penulisan unsur terikat serangkai, tanpa tanda seru naratif dan tanpa karakter *em-dash*, dengan kutipan harfiah naskah ujian dibungkus `\verbatimexam{...}`).
- Verifikasi programatik penuh atas seluruh perhitungan suku antara, fungsi basis Gram-Schmidt, ambang MAP/ML, nilai $Q(z)/Q^{-1}(P_e)$, dan koordinat kurva `PGFPlots` melalui dua skrip uji di `latex-src/tools/` (`verify_el3016_uas_materi.py` dan `verify_el3016_uas_exams.py`) serta verifikasi provenansi figur 300 DPI (`extract_ref_uas_materi.py --verify` dan `extract_ref_uas_exams.py --verify`).
- **Bank Soal 01**, **Bank Soal 02**, dan **Simulasi UAS** dipisah ketat menjadi **Bagian I (Naskah Soal Bersih)** dan **Bagian II (Pembahasan Mandiri)**: setiap penyelesaian diawali kotak *Strategi Penyelesaian* dan berdiri sendiri tanpa merujuk dokumen materi maupun soal lain, dilengkapi kotak *Audit Deduplikasi & Ketikan Ulang* (SHA256 `EL3016_UAS_24.pdf` vs `[Soal]2025_UAS_EL3016.pdf`, glif `y` hilang pada PDF ketikan ulang BestieSadiku, koreksi label `d_{21}` pada UAS 2026 Nomor 1, serta salah ketik eksponen `r_b = 10^{-10}` pada UAS 2026 Nomor 2e).
- ***Cheat Sheet* & Ringkasan Lengkap** (`2` halaman A4 dua kolom tanpa pemangkasan penjelasan): memuat sifat Gaussian & tabel numerik $Q(z)$ / $Q^{-1}(10^{-1}\text{ s.d. }10^{-8})$, diagram alir Gram-Schmidt, templat penerima korelator vs bank-*matched filter* vs 1-*matched filter*, matriks *line coding* baseband & kriteria Nyquist ISI, tabel lengkap modulasi *bandpass* biner & $M$-ary, batas kapasitas Shannon, strategi 120 menit, dan **10 Jebakan Klasik UAS EL3016**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uas/`)

| Urutan | Cakupan Silabus UAS (Pekan 9--15) | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| 1 | Variabel Acak Gaussian, Fungsi $Q(z)$, & Deteksi Ambang AWGN: sifat PDF Gaussian, relasi $Q/\operatorname{erfc}$, kurva referensi resmi ITB, variansi proyeksi AWGN $\sigma^2 = N_0/2$, uji rasio *likelihood* (LRT), dan deteksi optimum MAP vs ML | 12 hal · 4.901 kata · 3 vektor · 2 sumber · 2 plot | [Modul 01](01-materi-uas/Modul-01_Variabel-Acak-Gaussian_Fungsi-Q_dan-Deteksi-Ambang-AWGN.pdf) |
| 2 | Ortogonalisasi Gram-Schmidt & Representasi *Signal Space*: ruang vektor energi sinyal, prosedur Gram-Schmidt sistematis, isometri Parseval, energi, korelasi silang, jarak Euclidean, serta rotasi dan translasi konstelasi | 10 hal · 3.966 kata · 6 vektor · 2 sumber · 2 plot | [Modul 02](01-materi-uas/Modul-02_Ortogonalisasi-Gram-Schmidt_dan_Representasi-Signal-Space.pdf) |
| 3 | Penerima Optimum: *Correlator*, *Matched Filter*, & Probabilitas *Error*: aturan keputusan ML/MAP $M$-ary, ekuivalensi korelator dan *matched filter* ($h(t)=\phi(T_b-t)$), reduksi biner menjadi 1 *matched filter*, serta batas serikat (*union bound*) | 11 hal · 4.403 kata · 6 vektor · 3 sumber · 3 plot | [Modul 03](01-materi-uas/Modul-03_Penerima-Optimum_Correlator_Matched-Filter_dan-Probabilitas-Error.pdf) |
| 4 | *Formatting*, *Line Coding*, & Transmisi *Baseband* Biner: *sampling* Nyquist, kuantisasi PCM & SQNR, *companding* $\mu$-law/A-law, perbandingan *line coding* (NRZ, RZ, AMI, Manchester) beserta PSD, kriteria Nyquist ISI, *raised-cosine*, dan *eye diagram* | 9 hal · 3.382 kata · 5 vektor · 2 sumber · 3 plot | [Modul 04](01-materi-uas/Modul-04_Formatting_Line-Coding_dan_Transmisi-Baseband-Biner.pdf) |
| 5 | Modulasi *Bandpass* Biner (BASK, BPSK, BFSK) & Pengantar $M$-ary: analisis konstelasi koheren dan nonkoheren (termasuk DPSK), syarat $\Delta f_{\min}$, pengantar QPSK, $M$-PSK, $M$-QAM, $M$-FSK, pemetaan Gray, dan tukar-tambah daya vs lebar pita | 10 hal · 3.965 kata · 9 vektor · 3 sumber · 1 plot | [Modul 05](01-materi-uas/Modul-05_Modulasi-Bandpass-Biner_BASK_BPSK_BFSK_dan-Pengantar-M-ary.pdf) |

### Tahap 2: Bank Soal Resmi & Studi Kasus Nguyen--Shwedyk (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian & Studi Kasus | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | Arsip penuh UAS EL3016 Tahun 2021 (6 soal lengkap: Gram-Schmidt 4 pulsa, rotasi sumbu 1 *matched filter*, BPSK $6{,}8\text{ dB}$, autokorelasi/PSD sinusoidal, sinyal tak-ortogonal $\frac{3}{4}T_b$, $R_{b,\max}$, dan optimisasi antipodal), UAS 2024 (`EL3016_UAS_24.pdf`, penurunan $P_e(E_b/N_0)$ & audit deduplikasi SHA256), serta Kuis 2 2026 (`19 Mei 2026`) | 19 hal · 6.918 kata · 18 vektor · 1 sumber · 2 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_UAS-EL3016_2021-2024_dan_Kuis-2.pdf) |
| **Bank Soal 02** | Arsip penuh UAS EL3016 Tahun 2025/2026 (Nomor 1--3 lengkap dengan audit glif `y`, koreksi label $d_{21}$, dan audit eksponen `r_b = 10^{-10}`), ditambah 3 studi kasus integratif Nguyen--Shwedyk & `Kuliah 6` (BASK/BPSK/DPSK/BFSK koheren vs nonkoheren, QPSK/8-PSK/16-QAM Gray & bidang efisiensi lebar pita, serta MAP non-equiprobable + PSD *line coding* Sklar) | 15 hal · 6.022 kata · 9 vektor · 3 sumber · 2 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_UAS-EL3016_2025-2026_dan_Studi-Kasus-Nguyen.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UAS** | Panduan komprehensif dua kolom tanpa pemangkasan: Gaussian & tabel numerik $Q(z)$ / $Q^{-1}(10^{-1}\text{ s.d. }10^{-8})$, diagram alir Gram-Schmidt, korelator vs bank-*matched filter* vs 1-*matched filter*, matriks *line coding* & Nyquist ISI, tabel lengkap *bandpass* biner & $M$-ary, batas Shannon, strategi 120 menit, dan 10 Jebakan Klasik UAS EL3016 | 2 hal · 2.418 kata · 3 vektor · 0 sumber · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UAS_EL3016.pdf) |
| **Simulasi Prediksi UAS 2026/2027** | 4 soal esai integratif mode tutup buku 120 menit berkaliber UAS ITB 2025/2026 (Gram-Schmidt berenergi tak-sama & ambang tak-nol, sinyal *passband* 2 subselang & $R_{b,\max}$, deteksi MAP $P_0=0{,}2/P_1=0{,}8$ & efisiensi antipodal vs ortogonal, serta perancangan tautan $M$-QAM dan batas Shannon) lengkap dengan pembahasan mandiri dan rubrik 100 poin | 9 hal · 3.412 kata · 5 vektor · 0 sumber · 2 plot | [Simulasi UAS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_EL3016_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh kode sumber `.tex`, paket gaya bersama (`common/el3016-comm.sty`, `common/el3016-blocks.sty`, `common/el3016-summary.sty`), penguji EYD V/independensi/provenansi/log (`build_and_lint.py`), pengekstrak figur referensi 300 DPI (`tools/extract_ref_uas_materi.py`, `tools/extract_ref_uas_exams.py`), serta kedua skrip verifikasi matematis (`tools/verify_el3016_uas_materi.py`, `tools/verify_el3016_uas_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memverifikasi seluruh perhitungan, provenansi gambar 300 DPI, dan membangun ulang kesembilan PDF secara ketat:

```bash
cd latex-src
python3 tools/extract_ref_uas_materi.py --verify
python3 tools/extract_ref_uas_exams.py --verify
python3 tools/verify_el3016_uas_materi.py
python3 tools/verify_el3016_uas_exams.py
python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Inventaris lengkap seluruh buku acuan (Nguyen & Shwedyk 2009, Sklar Ed. 2, Haykin Ed. 4, Schaum's), slide kuliah resmi (`Kuliah 3d`--`6f`, `Qz Table.pdf`), serta arsip naskah ujian UAS 2021, UAS 2024/2025, UAS 2026, dan Kuis 2 2026 tercantum pada [`00-arsip-mentah/`](00-arsip-mentah/README.md).
