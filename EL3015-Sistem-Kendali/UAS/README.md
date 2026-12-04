# EL3015 Sistem Kendali (UAS)

Paket terstruktur untuk persiapan **Ujian Akhir Semester (UAS) EL3015 Sistem Kendali**, Sekolah Teknik Elektro dan Informatika (STEI) ITB, mencakup silabus paruh kedua (Pekan 9--15, Nise Bab 9--13: desain kompensator melalui *Root Locus*, analisis domain frekuensi diagram Bode dan kriteria kestabilan Nyquist, margin kestabilan serta desain kompensator domain frekuensi *lead/lag/lag-lead*, sistem kendali digital ZOH dan Transformasi-$z$, kestabilan diskrit Jury & Bilinear bidang-$w$, error *steady-state* diskrit, dan implementasi PID digital). Seluruh **9 dokumen (104 halaman, 46.395 kata, 31 gambar vektor TikZ/CircuiTikZ, 16 figur sumber resmi 300 DPI, 24 grafik vektor PGFPlots)** disusun dalam LaTeX native mengikuti slide kuliah resmi EL3015 ITB, buku acuan utama Norman S. Nise (*Control Systems Engineering*, 7th Ed.), serta arsip resmi UAS 2023--2025, Kuis 2 2025, Kuis 3 2026, dan PR6--PR11/TP2.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`tectonic`, keluarga huruf `NewTX` serif & `TeX Gyre Heros` sans, palet *Forest Pine & Terracotta Signal*, `babel` Indonesia, `microtype`, `tikz`, `circuitikz`, `pgfplots`, `tcolorbox`, `graphicx`), memadukan diagram blok SISO, rangkaian *sampler*/ZOH, dan kurva eksak `PGFPlots` (*Root Locus*, Bode, Nyquist, respons transien) dengan **16 aset figur sumber resmi 300 DPI bebas watermark** (`latex-src/assets/figures/`, teregistrasi pada `PROVENANCE_uas_materi.json` dan `PROVENANCE_uas_exams.json`).
- Bahasa Indonesia akademik (EYD V) sesuai diksi kuliah Teknik Elektro ITB (istilah baku *linear*, *real*, *ekuivalen*, *analisis*, *filter*, *sampel*, *noise*, *variabel*, *error steady-state*, periode *sampling*, penulisan unsur terikat serangkai, tanpa tanda seru naratif dan tanpa karakter *em-dash*, dengan kutipan harfiah naskah ujian dibungkus `\verbatimexam{...}`).
- Verifikasi programatik penuh atas seluruh perhitungan suku antara, batas kestabilan, dan koordinat kurva `PGFPlots` melalui dua skrip uji di `latex-src/tools/` (`verify_el3015_uas_materi.py` dan `verify_el3015_uas_exams.py`) serta verifikasi provenansi figur 300 DPI (`extract_ref_uas_materi.py --verify` dan `extract_ref_uas_exams.py --verify`).
- **Bank Soal 01**, **Bank Soal 02**, dan **Simulasi UAS** dipisah ketat menjadi **Bagian I (Naskah Soal Bersih)** dan **Bagian II (Pembahasan Mandiri)**: setiap penyelesaian diawali kotak *Strategi Penyelesaian* dan berdiri sendiri tanpa merujuk dokumen materi maupun soal lain, dilengkapi kotak *Audit Solusi Beredar* atas lima kekeliruan teknis pada berkas solusi tulisan tangan `EL3015_UAS_23_Solusi.pdf`.
- ***Cheat Sheet* & Ringkasan Lengkap** (`4` halaman A4 dua kolom tanpa pemangkasan materi): memuat resep lengkap kompensator *Root Locus* (PI/PD/PID/Lead/Lag/Lag-Lead), diagram Bode asimtotik & puncak resonansi, kriteria Nyquist ($Z=P-N$) & kontur detour, desain kompensator Bode, tabel Transformasi-$z$ & ZOH, uji kestabilan Jury & Bilinear bidang-$w$, $K_p/K_v/K_a$ diskrit, persamaan beda PID digital (Tustin/Euler), pohon keputusan 150 menit, dan **10 Jebakan Klasik UAS EL3015**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uas/`)

| Urutan | Cakupan Silabus UAS (Pekan 9--15) | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| 1 | Desain Kompensator melalui *Root Locus*: pemetaan spesifikasi transien ke bidang-$s$, pengendali PI/Lag ($e_{\text{ss}}$), PD/Lead (transien), PID & Lag-Lead dua tahap, verifikasi dominansi orde-2, dan realisasi rangkaian Op-Amp/RC | 12 hal · 5.425 kata · 5 vektor · 2 sumber · 2 plot | [Modul 01](01-materi-uas/Modul-01_Desain-Kompensator-melalui-Root-Locus.pdf) |
| 2 | Analisis Domain Frekuensi: bentuk konstanta waktu Bode, sketsa asimtotik magnitudo & fasa, respons frekuensi loop tertutup ($M_p, \omega_p, \omega_{\text{BW}}$), kontur Nyquist dengan detour sumbu-$j\omega$, dan kriteria kestabilan $Z = P - N$ | 11 hal · 4.676 kata · 3 vektor · 2 sumber · 4 plot | [Modul 02](01-materi-uas/Modul-02_Analisis-Domain-Frekuensi_Diagram-Bode-dan-Kriteria-Nyquist.pdf) |
| 3 | Margin Kestabilan & Desain Kompensator Domain Frekuensi: pembacaan $\omega_{gc}, \omega_{pc}, \text{GM}, \text{PM}$, relasi $\zeta\text{--}\text{PM}$, penyetelan penguatan $K$, serta desain kompensator *Lag*, *Lead*, dan *Lag-Lead* di diagram Bode | 11 hal · 4.077 kata · 2 vektor · 3 sumber · 3 plot | [Modul 03](01-materi-uas/Modul-03_Margin-Kestabilan_dan_Desain-Kompensator-Domain-Frekuensi.pdf) |
| 4 | Pengenalan Sistem Kendali Digital, ZOH, & Transformasi-$z$: konversi A/D--D/A, pemodelan *sampler* ideal & ZOH $(1-e^{-sT})/s$, tabel Transformasi-$z$ & inversi, fungsi alih pulsa $G(z)$, dan reduksi diagram blok ber-*sampler* | 10 hal · 4.040 kata · 4 vektor · 4 sumber · 1 plot | [Modul 04](01-materi-uas/Modul-04_Pengenalan-Sistem-Kendali-Digital_ZOH-dan-Transformasi-Z.pdf) |
| 5 | Kestabilan, Respons Transien Diskrit, & PID Digital: pemetaan $z=e^{sT}$ ke lingkaran satuan, Uji Kestabilan Jury & Transformasi Bilinear bidang-$w$, $K_p/K_v/K_a$ diskrit, diskretisasi Tustin/Euler, persamaan beda PID, dan *anti-windup* | 11 hal · 4.970 kata · 2 vektor · 2 sumber · 2 plot | [Modul 05](01-materi-uas/Modul-05_Kestabilan-Respon-Transien-Diskrit_dan_PID-Digital.pdf) |

### Tahap 2: Bank Soal Resmi & Studi Kasus Nise (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian & Studi Kasus | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | Arsip penuh UAS EL3015 Tahun 2023 (dengan audit silang 5 kekeliruan solusi beredar `EL3015_UAS_23_Solusi.pdf`), UAS 2024 (termasuk plot Bode MATLAB resmi 300 DPI untuk $K=7.000$), Kuis 2 2025 (Nyquist nonminimum-fasa), serta kurasi *high-yield* PR7, PR10, PR11, dan TP2 | 18 hal · 7.837 kata · 4 vektor · 1 sumber · 3 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_UAS-EL3015_2023-2024_dan_PR-Pasca-UTS.pdf) |
| **Bank Soal 02** | Arsip penuh UAS EL3015 Tahun 2025 (*Root Locus* $\zeta \ge 0{,}5$ eksak $K \le 6$ & Nyquist detour, Bode $K=100$ & desain kompensator *lead* $\%OS = 5\%$, kendali digital ZOH $K/(s+0{,}1)$ vs kontinu), Kuis 3 2026 (UAV *pitch* & disk analog), serta 2 studi kasus integratif Nise (*Lag-Lead* Bode + PID Digital Tustin & Jury orde-3) | 15 hal · 5.897 kata · 6 vektor · 2 sumber · 6 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_UAS-EL3015_2025_dan_Studi-Kasus-Nise.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UAS** | Panduan komprehensif dua kolom tanpa pemangkasan: kompensator *Root Locus*, Bode asimtotik & resonansi, Nyquist ($Z=P-N$) & detour, desain kompensator Bode, tabel Transformasi-$z$ & ZOH, Jury & Bilinear bidang-$w$, $e_{\text{ss}}$ diskrit, PID digital Tustin/Euler, strategi 150 menit, dan 10 Jebakan Klasik | 4 hal · 4.190 kata · 2 vektor · 0 sumber · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UAS_EL3015.pdf) |
| **Simulasi Prediksi UAS 2026/2027** | 4 soal esai integratif mode tutup buku 150 menit berkaliber UAS ITB 2025/2026 (*Root Locus* Lead-Lag, Nyquist detour dengan $P=1$, Bode & desain *Lead*, serta kendali digital ZOH Jury/Bilinear + Tustin) lengkap dengan pembahasan mandiri dan rubrik 100 poin | 12 hal · 5.283 kata · 3 vektor · 0 sumber · 3 plot | [Simulasi UAS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_EL3015_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh kode sumber `.tex`, paket gaya bersama (`common/el3015-control.sty`, `common/el3015-diagrams.sty`, `common/el3015-summary.sty`), penguji EYD V/independensi/provenansi/log (`build_and_lint.py`), pengekstrak figur referensi 300 DPI (`tools/extract_ref_uas_materi.py`, `tools/extract_ref_uas_exams.py`), serta kedua skrip verifikasi matematis (`tools/verify_el3015_uas_materi.py`, `tools/verify_el3015_uas_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memverifikasi seluruh perhitungan, provenansi gambar 300 DPI, dan membangun ulang kesembilan PDF secara ketat:

```bash
cd latex-src
python3 tools/extract_ref_uas_materi.py --verify
python3 tools/extract_ref_uas_exams.py --verify
python3 tools/verify_el3015_uas_materi.py
python3 tools/verify_el3015_uas_exams.py
python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Inventaris lengkap seluruh buku acuan (Nise 7e, Ogata 5e), slide kuliah resmi (`08b`--`13`, `Extra_Digital_Control`), serta arsip naskah ujian UAS 2023--2025, Kuis 2--3, dan PR7--PR11 tercantum pada [`00-arsip-mentah/`](00-arsip-mentah/README.md).
