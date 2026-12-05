# FI2281 Fisika Elektromagnetik (Materi UTS)

Paket terstruktur untuk persiapan **Ujian Tengah Semester (UTS) FI2281 Fisika Elektromagnetik**, FMIPA / STEI ITB, mengacu pada buku teks utama **David J. Griffiths (*Introduction to Electrodynamics*, Ed. 5, Bab 1--4)**, **Magdy F. Iskander (*Electromagnetic Fields and Waves*, Bab 1--4)**, serta arsip resmi UTS, Quiz 2, Pra-UTS, dan latihan kelas K01 tahun 2025--2026. Seluruh **9 dokumen (127 halaman, 62.171 kata, 61 figur sumber Griffiths/Iskander/UTS, 22 diagram vektor TikZ, 10 grafik vektor PGFPlots)** disusun dalam LaTeX native dengan palet akademis *Emerald--Amber* dan tipografi `NewTX`.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`tectonic`, keluarga huruf `NewTX` serif dan sans-serif, `babel` Indonesia, `microtype`, `tikz`, `pgfplots`, `tcolorbox`), menyisipkan langsung **61 figur referensi** (`\includegraphics` dari 37 berkas aset PNG 300 DPI terkurasi di `latex-src/figures/`) dari Griffiths, Iskander, dan naskah asli ujian beserta kredit sumber, dipadukan dengan diagram solusi TikZ dan grafik analisis PGFPlots.
- Bahasa Indonesia akademik (EYD V) dengan istilah teknis Fisika Elektromagnetik yang natural di lingkungan kuliah ITB (seperti *curl*, *dipole moment*, *bound charge*, *free charge*, *fringing field*, *separation of variables*, dan *method of images*, tanpa terjemahan kaku, tanpa kalimat retoris penuntun, tanpa tanda seru naratif, dan tanpa karakter *em-dash*).
- Penurunan kalkulus tiga lapis bebas lompatan (vektor separasi $\boldsymbol{\mathcal{R}}$, faktor skala Jacobian, integrasi Coulomb 1D/2D/3D langsung, syarat batas dielektrik, energi, serta gaya) yang diverifikasi secara simbolik dan numerik memakai `SymPy 1.14.0`, `NumPy`, dan `SciPy` melalui tiga skrip uji di `latex-src/tools/` (`verify_fi2281_uts_m13.py`, `verify_fi2281_uts_m45.py`, dan `verify_fi2281_uts_exams.py`).
- **Independensi Mutlak Bank Soal dan Simulasi:** `Bank Soal 01`, `Bank Soal 02`, dan `Simulasi UTS` dipisah ketat menjadi **Bagian I (Naskah Soal Bersih)** dan **Bagian II (Pembahasan Mandiri)** tanpa rujukan lintas modul maupun lintas soal, disertai 9 kotak `auditnote` untuk temuan naskah asli (konsistensi dimensi $P_0$ dan asumsi medan luar pada UTS 2025 Soal 1--2, redaksi sumbu-$x$ pada UTS 2026 Soal 1c serta aproksimasi silinder $L=2R$ dan $\varepsilon_r$ pada Soal 2, salah salin $\mathbf{E}$ pada Quiz 2 Soal 2, salah cetak batas `a<r<b` pada Soal 4(iii), salah ketik $V(z)$ pada Soal 5c dan 6c, serta koreksi batas $z=a/b$ dan $V_0(y)$ pada Pra-UTS Soal 3--6).
- ***Cheat Sheet* & Ringkasan UTS** (`5` halaman A4, tata letak dua kolom `multicols*{2}` seimbang di setiap halaman): merangkum 20 kartu referensi mulai dari identitas vektor, Jacobian dan operator kurvilinear, fungsi delta Dirac dan Teorema Helmholtz, segitiga elektrostatika, katalog solusi Coulomb/Gauss dan rumus 8-sudut balok 3D, metode bayangan, tabel solusi separasi variabel dan polinomial Legendre, ekspansi multipol, polarisasi dan pergeseran listrik $\mathbf{D}$, syarat batas lengkap, kapasitor/energi/gaya dielektrik, katalog integral, peta keputusan pemilihan metode, hingga **Top-12 Jebakan Klasik UTS FI2281**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uts/`)

| Urutan | Cakupan Silabus (Griffiths Bab 1--4 & Iskander) | Hal. / Kata / Figur | PDF |
|:---:|:---|:---:|:---:|
| 1 | Analisis Vektor & Kurvilinear: Aljabar Vektor, Vektor Separasi $\boldsymbol{\mathcal{R}}$, Kalkulus Diferensial, Metode Jacobian (Silinder & Bola), Teorema Divergensi/Stokes/Helmholtz, serta Fungsi Delta Dirac 1D & 3D | 15 hal · 6.894 · 4 gambar · 1 vektor · 0 plot | [Modul 01](01-materi-uts/Modul-01_Analisis-Vektor_Sistem-Koordinat-Kurvilinear_dan_Fungsi-Delta-Dirac.pdf) |
| 2 | Elektrostatika Ruang Hampa: Hukum Coulomb, Integrasi Eksak 1D/2D/3D, Fluks & Hukum Gauss, Sifat Konservatif ($\nabla\times\mathbf{E}=\mathbf{0}$), Potensial Listrik, Syarat Batas, Energi, & Kapasitansi Konduktor | 13 hal · 5.714 · 6 gambar · 3 vektor · 2 plot | [Modul 02](01-materi-uts/Modul-02_Elektrostatika-Ruang-Hampa_Hukum-Coulomb_Hukum-Gauss_dan_Potensial-Listrik.pdf) |
| 3 | Teknik Khusus Potensial: Persamaan Laplace & Teorema Ketunggalan, Metode Bayangan (Bidang, Bola, Sudut), Separasi Variabel (Kartesius, Silinder, Bola/Legendre), serta Ekspansi Multipol & Dipol | 14 hal · 6.394 · 8 gambar · 0 vektor · 0 plot | [Modul 03](01-materi-uts/Modul-03_Teknik-Khusus-Potensial_Metode-Bayangan_Separasi-Variabel_dan_Ekspansi-Multipol.pdf) |
| 4 | Medan Elektrostatik dalam Bahan: Dipol Terinduksi & Polarisasi $\mathbf{P}$, Muatan Terikat ($\sigma_b, \rho_b$) & Silinder Pendek $L\ll R$, Pergeseran Listrik $\mathbf{D}$ & Hukum Gauss, Syarat Batas & Pembiasan Medan, Dielektrik Linear, Energi, serta Gaya pada Dielektrik | 17 hal · 7.959 · 14 gambar · 0 vektor · 0 plot | [Modul 04](01-materi-uts/Modul-04_Medan-Elektrostatik-dalam-Bahan_Polarisasi_Pergeseran-Listrik-D_dan_Dielektrik-Linear.pdf) |
| 5 | Sintesis Lintas Bab UTS: Peta Keputusan Pemilihan 6 Metode Elektrostatika, Uji Konsistensi Solusi, serta 3 Studi Kasus Terpadu Ruang Hampa--Dielektrik (Balok 3D, Bola Hibrida Berlapis, & Bayangan--Multipol) | 11 hal · 5.100 · 6 gambar · 2 vektor · 1 plot | [Modul 05](01-materi-uts/Modul-05_Sintesis-Lintas-Bab-UTS_Strategi-Pemilihan-Metode_dan_Studi-Kasus-Komprehensif.pdf) |

### Tahap 2: Bank Soal Resmi & Latihan Terpilih (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian & Studi Kasus | Hal. / Kata / Figur | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | Arsip Resmi UTS FI2281 2025, UTS 2026, & Quiz 2 (17 Maret 2026): balok 3D isolator vs logam dengan $\mathbf{E}_0$, muatan terikat permukaan $\pm P_0$ & volume $\rho_b = P_0 z$, kuadrupol 4 muatan bidang $x\text{-}y$, silinder isolator $Q=10\;\mu\mathrm{C}$, silinder tipis $L\ll R$ berpolarisasi $P_0\hat{\mathbf{z}}$, serta 8 soal Quiz 2 (dua muatan, cakram, bola pejal, kulit $\rho=k/r^2$, kawat $2L$, dan Laplace bola/silinder konsentrik) beserta `auditnote` naskah | 24 hal · 12.722 · 8 gambar · 7 vektor · 4 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_UTS-FI2281_2025-2026_dan_Kuis-Resmi.pdf) |
| **Bank Soal 02** | Arsip Pra-UTS (Tugas Mandiri Minggu 07 Soal 1--6), Latihan Resmi K01 Sebelum UTS (`K01-1` s.d. `K01-4`: Jacobian, bola pejal/kulit, Teorema Divergensi & Stokes medan *Skyrmion*, serta pelat bujur sangkar $L\times L$), ditambah 6 Soal Terpilih Pola Ujian ITB dari Griffiths Bab 1--4 (delta Dirac/Yukawa, kulit bola tebal, Legendre, multipol, bola dielektrik dalam $\mathbf{E}_0$, serta kapasitor dielektrik ganda & gaya) | 18 hal · 8.675 · 5 gambar · 4 vektor · 1 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_Pra-UTS_dan_Latihan-Terpilih-K01-Griffiths-Bab-1-4.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. / Kata / Figur | PDF |
|:---|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UTS** | 20 kartu ringkas dalam 2 kolom seimbang penuh: vektor & separasi $\boldsymbol{\mathcal{R}}$, Jacobian & operator kurvilinear, delta Dirac/Helmholtz, katalog solusi Coulomb/Gauss & 8-sudut balok 3D, bayangan, tabel solusi Laplace & Legendre, multipol, $\mathbf{P}/\mathbf{D}$/dielektrik linear, syarat batas lengkap, energi/gaya, tabel integral, pohon keputusan, & Top-12 Jebakan Klasik | 5 hal · 3.715 · 10 gambar · 1 vektor · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UTS_FI2281.pdf) |
| **Simulasi Prediksi UTS 2026/2027** | 5 soal integratif mode tutup buku 120 menit total 100 poin (kurvilinear & delta Dirac, pelat persegi panjang Coulomb langsung, bayangan bola terisolasi & Legendre, silinder tipis berpolarisasi tak seragam, serta koaksial dielektrik berlapis ganda) lengkap dengan lembar referensi matematika, rubrik penilaian, dan pembahasan mandiri terverifikasi | 10 hal · 4.998 · 0 gambar · 4 vektor · 2 plot | [Simulasi UTS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UTS_FI2281_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh berkas sumber `.tex`, paket gaya bersama (`common/fi2281-griffiths.sty`, `common/fi2281-summary.sty`), penguji gaya/EYD V/anti-calque/independensi (`build_and_lint.py`), 37 aset gambar terkurasi (`figures/`), serta ketiga skrip verifikasi simbolik dan numerik (`tools/verify_fi2281_uts_m13.py`, `tools/verify_fi2281_uts_m45.py`, dan `tools/verify_fi2281_uts_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memeriksa seluruh perhitungan dan membangun ulang kesembilan PDF secara ketat:

```bash
cd latex-src
python3 tools/verify_fi2281_uts_m13.py
python3 tools/verify_fi2281_uts_m45.py
python3 tools/verify_fi2281_uts_exams.py
make all   # atau: python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Berkas resmi naskah evaluasi UTS 2025, UTS 2026, Quiz 2 2026, dan Pra-UTS, paket latihan kelas K01 sebelum UTS, serta catatan batas repositori tercantum pada [`00-arsip-mentah/`](00-arsip-mentah/README.md).
