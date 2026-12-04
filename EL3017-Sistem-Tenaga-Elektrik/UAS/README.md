# EL3017 Sistem Tenaga Elektrik (UAS)

Paket terstruktur untuk persiapan **Ujian Akhir Semester (UAS) EL3017 Sistem Tenaga Elektrik**, Teknik Elektro ITB, mencakup silabus paruh kedua (Pekan 9--15: analisis aliran daya, analisis hubung singkat dan komponen simetris, kendali frekuensi-tegangan serta harmonisa kualitas daya, sistem proteksi arus lebih dan tegangan lebih, SCADA, *Smart Grid*, perencanaan spasial PLTS, dan asesmen energi angin). Seluruh **9 dokumen (129 halaman, 55.336 kata, 49 gambar vektor TikZ/CircuiTikZ, 21 figur sumber resmi 300 DPI, 12 grafik vektor PGFPlots)** disusun dalam LaTeX native mengikuti slide kuliah resmi Dr. Fathin Saifur Rahman, S.T., M.T. dan Dr. Ir. J. Furqani, buku acuan standar (Saadat, Glover-Overbye-Sarma, Grainger-Stevenson, SEL, Schneider Electric), serta rekonstruksi penuh naskah UAS tahun 2025.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`tectonic`, keluarga huruf `NewTX` serif & `TeX Gyre Heros` sans, `babel` Indonesia, `microtype`, `tikz`, `circuitikz`, `pgfplots`, `tcolorbox`, `graphicx`), memadukan diagram satu garis (SLD), rangkaian urutan, dan kurva karakteristik `PGFPlots` buatan sendiri dengan **21 aset figur sumber resmi 300 DPI bebas watermark** (`latex-src/assets/figures/`, teregistrasi pada `PROVENANCE_m01.json`, `PROVENANCE_m02_m05.json`, dan `PROVENANCE_uas_exams.json`).
- Bahasa Indonesia akademik (EYD V) sesuai diksi kuliah Teknik Elektro ITB (istilah baku *linear*, *fasa*, *filter*, *sampel*, *noise*, *variabel*, *steady-state*, penulisan serangkai *subjaringan*, *nonlinear*, *pascagangguan*, tanpa tanda seru naratif dan tanpa karakter *em-dash*).
- Verifikasi programatik penuh atas seluruh perhitungan suku antara dan hasil akhir (matriks $\mathbf{Y}_{\text{bus}}/\mathbf{Z}_{\text{bus}}$, Gauss-Seidel, Newton-Raphson polar, FDPF, gangguan 3-fasa/SLG/LL/DLG, *governor droop* LFC, kompensasi kapasitor/AVR, $\text{THD}_V/\text{THD}_I$ & filter pasif LC, koordinasi rele IEC 50/51 & diferensial 87, serta perencanaan PLTS/angin/BESS) melalui tiga skrip uji di `latex-src/tools/` (`verify_el3017_m01.py`, `verify_el3017_uas_m02_m05.py`, dan `verify_el3017_uas_exams.py`).
- **Bank Soal 01**, **Bank Soal 02**, dan **Simulasi UAS** dipisah ketat menjadi **Bagian I (Naskah Soal Bersih)** dan **Bagian II (Pembahasan Mandiri)**: setiap penyelesaian diawali kotak *Strategi Penyelesaian* dan berdiri sendiri tanpa merujuk modul materi maupun soal lain, dilengkapi kotak *Audit Naskah Asli* atas artefak ekspor CBT Edunex UAS 2025 (*mojibake* simbol $\delta/\varepsilon$, duplikasi `Option 1`/`Option 2`, pemotongan opsi Nomor 23, dan rekonstruksi SLD yang tidak ikut terekspor).
- ***Cheat Sheet* & Ringkasan Lengkap** (`3` halaman A4 dua kolom seimbang): memuat panduan visual dan rumus lengkap $\mathbf{Y}_{\text{bus}}/\mathbf{Z}_{\text{bus}}$, matriks keputusan GS/NR/FDPF/DC, komponen simetris & aturan sakelar urutan nol transformator, tabel interkoneksi SLG/LL/DLG, rumus LFC/AVR/harmonisa/filter LC, kurva IEC 60255 & resep koordinasi OCR/diferensial 87/rele jarak 21/proteksi petir, ringkasan SCADA/*Smart Grid*/PLTS/angin, dan **10 Jebakan Klasik UAS EL3017**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uas/`)

| Urutan | Cakupan Silabus UAS (Pekan 9--15) | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| 1 | Matriks Jaringan & Analisis Aliran Daya: SLD, sistem per-unit, model $\pi$ saluran & trafo *off-nominal tap*, $\mathbf{Y}_{\text{bus}}/\mathbf{Z}_{\text{bus}}$, fisika $P\text{--}\delta$ & $Q\text{--}|V|$, Gauss-Seidel, Newton-Raphson Polar, FDPF, & *DC Power Flow* | 23 hal · 10.710 kata · 7 vektor · 4 sumber · 1 plot | [Modul 01](01-materi-uas/Modul-01_Matriks-Jaringan-dan-Analisis-Aliran-Daya.pdf) |
| 2 | Analisis Hubung Singkat & Komponen Simetris: gangguan 3-fasa simetris ($X''_d, X'_d, X_d$), rating CB, teorema Fortescue ($a=1\angle 120^\circ$), jaringan urutan $+,-,0$ & sakelar $\Delta/\text{Y}_g$, serta gangguan SLG, LL, dan DLG | 15 hal · 6.724 kata · 6 vektor · 3 sumber · 0 plot | [Modul 02](01-materi-uas/Modul-02_Analisis-Hubung-Singkat-dan-Komponen-Simetris.pdf) |
| 3 | Kendali Tegangan-Frekuensi, Harmonisa, & Kualitas Daya: persamaan ayunan, *governor speed droop* & LFC primer/sekunder (AGC/ACE), AVR/OLTC/kapasitor shunt, urutan harmonisa, $\text{THD}_V/\text{THD}_I$, *True PF*, & filter pasif LC | 12 hal · 4.957 kata · 7 vektor · 0 sumber · 4 plot | [Modul 03](01-materi-uas/Modul-03_Kendali-Tegangan-Frekuensi-Harmonisa-dan-Kualitas-Daya.pdf) |
| 4 | Sistem Proteksi Arus Lebih & Tegangan Lebih: zona tumpang-tindih, CT/VT (IEC/IEEE), koordinasi rele OCR IEC 60255 (50/51) & CTI, rele diferensial (87), rele jarak (21), serta gelombang berjalan & *lightning arrester* ZnO (BIL) | 12 hal · 4.883 kata · 7 vektor · 4 sumber · 2 plot | [Modul 04](01-materi-uas/Modul-04_Sistem-Proteksi-Arus-Lebih-dan-Tegangan-Lebih.pdf) |
| 5 | SCADA, *Smart Grid*, & Integrasi EBT: arsitektur MTU/RTU/IED, *time stamping* GPS & IEC 61850/104/DNP3, *Microgrid* (*grid-connected* vs *islanded*), perencanaan spasial PLTS (STC/PSH/PR/CF), & asesmen angin (Betz, logaritmik, Weibull) | 12 hal · 4.740 kata · 4 vektor · 6 sumber · 3 plot | [Modul 05](01-materi-uas/Modul-05_SCADA_Smart-Grid_dan-Integrasi-Pembangkit-Terbarukan.pdf) |

### Tahap 2: Bank Soal Resmi & Soal Analitis Esai (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian & Studi Kasus | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | Rekonstruksi penuh naskah UAS EL3017 Tahun 2025 (29 PG + 2 Esai, total 82 poin) mencakup aliran daya, hubung singkat, proteksi, SCADA, EBT, dan kuliah umum PLTGU, lengkap dengan kotak *Audit Naskah Asli* CBT Edunex dan pembahasan mandiri | 24 hal · 8.373 kata · 6 vektor · 2 sumber · 0 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_Rekonstruksi-UAS-EL3017-2025.pdf) |
| **Bank Soal 02** | 6 soal analitis esai berkaliber ujian ITB (kurasi Saadat, Glover-Overbye, & kasus kuliah): aliran daya 3-bus (GS/NR/FDPF), gangguan SLG/LL/DLG jaringan urutan, *governor droop* LFC & kompensasi kapasitor/AVR, $\text{THD}$ & filter LC, koordinasi OCR 50/51 (TCC) + diferensial 87, serta PLTS/angin/*microgrid* BESS | 18 hal · 8.264 kata · 7 vektor · 2 sumber · 2 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_Soal-Analitis-Esai-UAS_Aliran-Daya_Hubung-Singkat_dan_Proteksi.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UAS** | Panduan komprehensif dua kolom: $\mathbf{Y}_{\text{bus}}/\mathbf{Z}_{\text{bus}}$, tabel keputusan & rumus penuh GS/NR/FDPF/DC, komponen simetris & sakelar urutan nol, rumus SLG/LL/DLG, LFC/AVR/harmonisa/filter LC, kurva IEC 60255 & proteksi 50/51/87/21/petir, SCADA/EBT, dan 10 Jebakan Klasik | 3 hal · 2.747 kata · 1 vektor · 0 sumber · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UAS_EL3017.pdf) |
| **Simulasi Prediksi UAS 2026/2027** | 5 soal esai integratif mode tutup buku 120 menit (aliran daya 3-bus GS/NR, hubung singkat 3-fasa/SLG/LL, LFC *droop* + harmonisa/filter LC, koordinasi OCR IEC 51 + proteksi petir, dan SCADA/PLTS/angin) dengan pembahasan mandiri dan rubrik 100 poin | 10 hal · 3.938 kata · 4 vektor · 0 sumber · 0 plot | [Simulasi UAS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_EL3017_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh kode sumber `.tex`, paket gaya bersama (`common/el3017-power.sty`, `common/el3017-circuits.sty`, `common/el3017-summary.sty`), penguji EYD V/independensi/provenansi/log (`build_and_lint.py`), pengekstrak figur referensi 300 DPI (`tools/extract_ref_figures.py`, `tools/extract_ref_uas_m02_m05.py`, `tools/extract_ref_uas_exams.py`), serta ketiga skrip verifikasi matematis (`tools/verify_el3017_m01.py`, `tools/verify_el3017_uas_m02_m05.py`, `tools/verify_el3017_uas_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memverifikasi seluruh perhitungan, provenansi gambar, dan membangun ulang kesembilan PDF secara ketat:

```bash
cd latex-src
python3 tools/extract_ref_figures.py --verify
python3 tools/extract_ref_uas_m02_m05.py --verify
python3 tools/extract_ref_uas_exams.py --verify
python3 tools/verify_el3017_m01.py
python3 tools/verify_el3017_uas_m02_m05.py
python3 tools/verify_el3017_uas_exams.py
python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Inventaris lengkap seluruh slide kuliah resmi (`STE_07` sampai `STE_13`) dan naskah ujian `EL3017_UAS_25.pdf` beserta catatan kebijakan berkas biner tercantum pada [`00-arsip-mentah/`](00-arsip-mentah/README.md).
