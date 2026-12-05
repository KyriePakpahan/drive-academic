# FI2281 Fisika Elektromagnetik (Materi UAS)

Paket terstruktur untuk persiapan **Ujian Akhir Semester (UAS) FI2281 Fisika Elektromagnetik**, FMIPA / STEI ITB, mengacu pada buku teks utama **David J. Griffiths (*Introduction to Electrodynamics*, Ed. 5, Bab 5--9.4)**, **Magdy F. Iskander (*Electromagnetic Fields and Waves*, Bab 3--6)**, serta arsip resmi UAS dan latihan kelas K01 tahun 2025--2026. Seluruh **9 dokumen (122 halaman, 55.945 kata, 46 figur sumber Griffiths/Iskander/UAS, 11 diagram vektor TikZ, 2 grafik vektor PGFPlots)** disusun dalam LaTeX native dengan palet akademis *Emerald--Amber* dan tipografi `NewTX`.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`tectonic`, keluarga huruf `NewTX` serif dan sans-serif, `babel` Indonesia, `microtype`, `tikz`, `pgfplots`, `tcolorbox`), menyisipkan langsung **46 figur referensi** (`\includegraphics`) dari Griffiths, Iskander, dan naskah asli UAS beserta kredit sumber, dipadukan dengan diagram solusi TikZ dan grafik analisis PGFPlots.
- Bahasa Indonesia akademik (EYD V) dengan istilah teknis Fisika Elektromagnetik yang natural di lingkungan kuliah ITB (seperti *curl*, *skin depth*, *bound current*, *Maxwell stress tensor*, *plane wave*, dan *Brewster angle*, tanpa terjemahan kaku, tanpa kalimat retoris penuntun, tanpa tanda seru naratif, dan tanpa karakter *em-dash*).
- Penurunan kalkulus tiga lapis bebas lompatan yang diverifikasi secara simbolik dan numerik memakai `SymPy 1.14.0` dan `NumPy` melalui tiga skrip uji di `latex-src/tools/` (`verify_fi2281_uas_m13.py`, `verify_fi2281_uas_m45.py`, dan `verify_fi2281_uas_exams.py`).
- **Pembahasan Khusus Potensial Skalar Magnetik ($\Phi_M$):** metode "model muatan magnetik" ($\rho_m = -\nabla\cdot\mathbf{M}$, $\sigma_m = \mathbf{M}\cdot\hat{\mathbf{n}}$) untuk domain bebas arus bebas dibahas tuntas sebagai satu seksi khusus pada Modul 02 serta diimplementasikan pada soal silinder bermagnetisasi UAS 2025 dan UAS 2026.
- **Independensi Mutlak Bank Soal dan Simulasi:** `Bank Soal 01`, `Bank Soal 02`, dan `Simulasi UAS` dipisah ketat menjadi **Bagian I (Naskah Soal Bersih)** dan **Bagian II (Pembahasan Mandiri)** tanpa rujukan lintas modul maupun lintas soal, disertai kotak `auditnote` untuk temuan naskah asli (ketebalan selubung luar $R_2 = 2\;\mathrm{mm}$ pada diagram koaksial UAS 2026 Soal 2, analisis residu Helmholtz gelombang bola $\cos\theta/r$ pada UAS 2025 Soal 3, kawat berdiameter $R$ pada Latihan 1 Soal 3, serta pergeseran penomoran Griffiths Ed. 4 vs Ed. 5).
- ***Cheat Sheet* & Ringkasan Lengkap** (`5` halaman A4, tata letak dua kolom `multicols*{2}` seimbang di setiap halaman): merangkum 23 kartu referensi mulai dari Biot-Savart, Hukum Ampere, potensial $\mathbf{A}$, medan $\mathbf{H}$ dan resep $\Phi_M$, induktansi dan penentuan polaritas Faraday, sistem lengkap Persamaan Maxwell, teorema Poynting dan tensor tegangan $\overleftrightarrow{T}$, bilangan gelombang kompleks konduktor serta *skin depth*, koefisien Fresnel normal dan oblik (*Brewster angle*), hingga **10 Jebakan Klasik UAS FI2281**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uas/`)

| Urutan | Cakupan Silabus (Griffiths Bab 5--9.4 & Iskander) | Hal. / Kata / Figur | PDF |
|:---:|:---|:---:|:---:|
| 1 | Magnetostatika Ruang Hampa: Gaya Lorentz, Hukum Biot-Savart, Divergensi & *Curl* $\mathbf{B}$, Hukum Ampere, Potensial Vektor $\mathbf{A}$, Syarat Batas, & Multipol Magnetik | 15 hal · 6.248 · 10 gambar · 0 vektor · 0 plot | [Modul 01](01-materi-uas/Modul-01_Magnetostatika-Ruang-Hampa_Gaya-Lorentz_Biot-Savart_Hukum-Ampere_dan_Potensial-Vektor-A.pdf) |
| 2 | Medan Magnetik dalam Bahan: Magnetisasi $\mathbf{M}$, Arus Terikat $\mathbf{J}_b/\mathbf{K}_b$, Medan Bantu $\mathbf{H}$, Bahan Linear & Histeresis, serta Potensial Skalar Magnetik $\Phi_M$ & Metode Bayangan | 12 hal · 5.221 · 7 gambar · 2 vektor · 0 plot | [Modul 02](01-materi-uas/Modul-02_Medan-Magnetik-dalam-Bahan_Magnetisasi_Arus-Terikat_Medan-H_dan_Potensial-Skalar-Magnetik.pdf) |
| 3 | Elektrodinamika & Induksi: Hukum Ohm, GGL Gerak, Hukum Faraday, Induktansi Diri ($L$) & Timbal-Balik ($M$), Energi Magnetik, Arus Pergeseran, & Persamaan Maxwell | 10 hal · 4.266 · 3 gambar · 1 vektor · 0 plot | [Modul 03](01-materi-uas/Modul-03_Elektrodinamika-dan-Induksi_GGL-Gerak_Hukum-Faraday_Induktansi_dan_Persamaan-Maxwell.pdf) |
| 4 | Kekekalan Energi & Momentum: Kontinuitas Muatan, Teorema Poynting ($\mathbf{S}, u$), Paradoks Hukum III Newton, *Maxwell Stress Tensor* ($\overleftrightarrow{T}$), & Strategi Memilih Permukaan Integrasi Gaya | 13 hal · 5.908 · 2 gambar · 1 vektor · 0 plot | [Modul 04](01-materi-uas/Modul-04_Kekekalan-Energi-Elektromagnetik_Teorema-Poynting_dan_Tensor-Tegangan-Maxwell.pdf) |
| 5 | Gelombang Elektromagnetik: Persamaan Gelombang Vakum & Dielektrik, *Plane Wave*, Polarisasi Oblik, Energi & Tekanan Radiasi, Konduktor ($\tilde{k} = \kappa + i\alpha$, *skin depth* $\delta$), serta Refleksi-Transmisi Normal & Oblik (Fresnel & *Brewster angle*) | 19 hal · 8.020 · 7 gambar · 1 vektor · 1 plot | [Modul 05](01-materi-uas/Modul-05_Gelombang-Elektromagnetik_Persamaan-Gelombang_Gelombang-Bidang-Datar_dan_Refleksi-Transmisi-Batas-Medium.pdf) |

### Tahap 2: Bank Soal Resmi & Studi Kasus (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian & Studi Kasus | Hal. / Kata / Figur | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | Arsip Resmi UAS FI2281 2025 & 2026: silinder bermagnetisasi aksial/radial/tangensial ($\Phi_M$) + limit $R\gg L, R\ll L$, vektor Poynting kabel tembaga, gelombang bola TE, kawat komposit lurus-busur, konduktor koaksial (audit $R_1 + R_2 = 4\;\mathrm{mm}$), silinder tipis $L \ll R$ ($\Phi_M$), dua solenoida koaksial berlawanan arah lilitan, & gelombang datar arah $(1,3,1)$ | 18 hal · 8.643 · 5 gambar · 3 vektor · 1 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_UAS-FI2281_2025-2026.pdf) |
| **Bank Soal 02** | Latihan Resmi K01 Setelah UTS (`20 Mei 2026`, *Latihan 1 & 2*, *Problem 5.9/5.16*) dan 5 Studi Kasus Terpilih Griffiths Bab 5--9.3 & Iskander: potensial $\mathbf{A}$ kawat & busur, kabel diameter $R$, rongga bahan magnetik (Prob. 6.13), bola bermagnetisasi (Prob. 6.15/6.18), fluks & GGL simpul (Prob. 7.8), toroida (Prob. 7.20/7.27), *Maxwell stress tensor* dua muatan (Prob. 8.6), gelombang $(1,1,1)$ (Prob. 9.9), tekanan radiasi (Prob. 9.10), udara--intan (Prob. 9.18), serta gelombang oblik & *skin depth* logam (Iskander Prob. 6.17) | 20 hal · 9.155 · 6 gambar · 2 vektor · 0 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_Latihan-Terpilih-K01-Setelah-UTS_dan_Studi-Kasus-Griffiths-Bab-5-9.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. / Kata / Figur | PDF |
|:---|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UAS** | 23 kartu ringkas dalam 2 kolom seimbang: Biot-Savart, Ampere, $\mathbf{A}$ & multipol, $\mathbf{M}/\mathbf{H}/\Phi_M$, peta keputusan metode magnetostatik, Faraday & polaritas induksi, operator kurvilinear silinder/bola, $L/M$, Maxwell lengkap & syarat batas, Poynting & $\overleftrightarrow{T}$, $\tilde{k}$/*skin depth*, Fresnel/*Brewster angle*, serta 10 Jebakan Klasik UAS FI2281 | 5 hal · 3.361 · 6 gambar · 0 vektor · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UAS_FI2281.pdf) |
| **Simulasi Prediksi UAS 2026/2027** | 5 soal integratif mode tutup buku 120 menit (magnetostatika komposit, $\Phi_M$ & bahan magnetik linear, induksi solenoida koaksial & arus pergeseran, Poynting & gaya via $\overleftrightarrow{T}$, serta gelombang oblik, *Brewster angle*, Fresnel, & konduktor) beserta rubrik 100 poin dan pembahasan terverifikasi SymPy | 10 hal · 5.123 · 0 gambar · 1 vektor · 0 plot | [Simulasi UAS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_FI2281_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh berkas sumber `.tex`, paket gaya bersama (`common/fi2281-griffiths.sty`, `common/fi2281-summary.sty`), penguji gaya/EYD V/anti-calque/independensi (`build_and_lint.py`), aset gambar terkurasi (`figures/`), serta ketiga skrip verifikasi simbolik dan numerik (`tools/verify_fi2281_uas_m13.py`, `tools/verify_fi2281_uas_m45.py`, dan `tools/verify_fi2281_uas_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memeriksa seluruh penurunan dan membangun ulang kesembilan PDF secara ketat:

```bash
cd latex-src
python3 tools/verify_fi2281_uas_m13.py
python3 tools/verify_fi2281_uas_m45.py
python3 tools/verify_fi2281_uas_exams.py
make all   # atau: python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Berkas resmi naskah UAS FI2281 tahun `2025` dan `2026`, paket latihan persiapan ujian kelas K01 setelah UTS, serta catatan batas repositori tercantum pada [`00-arsip-mentah/`](00-arsip-mentah/README.md).
