# EL3011 Arsitektur Sistem Komputer

Paket terstruktur untuk persiapan **Ujian Akhir Semester (UAS) EL3011 Arsitektur Sistem Komputer**, Teknik Elektro ITB, dengan standardisasi penuh ke arsitektur **RISC-V RV32I**. Seluruh **11 dokumen (137 halaman, 56.500 kata, 32 diagram vektor TikZ, 60 penempatan figur sumber referensi dari 42 aset gambar, 2 grafik vektor PGFPlots)** disusun dalam LaTeX native dengan rujukan materi **David A. Patterson & John L. Hennessy (*Computer Organization and Design*)**, **Sarah L. Harris & David M. Harris (*Digital Design and Computer Architecture: RISC-V Edition*)**, **Randal E. Bryant & David R. O'Hallaron (*CS:APP3e*)**, **CS61C UC Berkeley (*RISC-V Reference Card*)**, serta kurikulum resmi dan handout kelas EL3011 ITB.

**Ciri Edisi LaTeX & Retrofit Referensi:**
- **Satu rantai alat LaTeX:** dikompilasi bersih via `tectonic` (`newtxtext`/`newtxmath`, `babel`, `microtype`, `tikz`, `pgfplots`, `tcolorbox`), memadukan **60 penempatan figur sumber resmi 300 DPI** (`\includegraphics` di `latex-src/figures/`) dengan **32 diagram vektor TikZ** (*trace* jalur aktif datapath, *stack frame*, *bit-field* instruksi, *pipeline grid*, dan FSM *Multicycle*) serta **2 grafik vektor PGFPlots**.
- **Bahasa Indonesia akademik (EYD V) & diksi natural Elektro ITB:** memakai istilah teknis baku kuliah arsitektur komputer (*cache*, *pipeline*, *stall*, *forwarding*, *array*, *flag Zero*, *signed/unsigned load*, *branch taken/not taken*, *pipeline register*, *stack frame*) tanpa terjemahan kaku maupun gaya penulisan AI.
- **Verifikasi matematis & simulator lengkap:** seluruh penurunan dan jejak eksekusi diuji terhadap empat skrip Python (`verify_el3011_m00_m02.py`, `verify_el3011_m03_m05.py`, `verify_el3011_m06.py`, dan `verify_el3011_exams.py`) yang memvalidasi encoder/decoder RV32I, memori *little-endian*, *pipeline cycle*, konfigurasi *cache*/SRAM/AMAT, translasi *Virtual Memory*/TLB/VIPT, hukum kinerja CPU, aritmetika *two's complement*, serta IEEE-754.
- **Independensi Mutlak Bagian I & II:** **Bank Soal 01**, **Bank Soal 02**, dan **Simulasi UAS** memisahkan **Bagian I (Naskah Soal)** dan **Bagian II (Pembahasan Independen)** secara ketat tanpa rujukan ke modul materi, bab buku, maupun soal lain, dilengkapi kotak `auditnote` untuk ketidaksesuaian naskah asli (termasuk audit Gambar 3 datapath MIPS pada handout kuliah serta ralat `0xCB8C9263` pada Tugas 6).
- ***Cheat Sheet* & Ringkasan Lengkap (`6` halaman A4 dua kolom):** halaman 1--4 memprioritaskan materi **Kisi-Kisi UAS 2026** (Teori Dasar Komputer, *Green Card* RV32I, *Little-Endian*, Format B/J, Datapath & Tabel Kontrol CS61C/Harris--Harris), sedangkan halaman 5--6 merangkum pengayaan *Pipeline*/*Cache*/*Virtual Memory*, *Decision Tree*, dan **10 Jebakan Klasik UAS EL3011**.

---

## Peta Fokus Kisi-Kisi UAS 2026

Sesuai kisi-kisi resmi UAS EL3011 (**RISC-V *Assembly*, *Branch*, *Instruction Format*, *Single-Cycle Datapath*, serta soal singkat teori dasar komputer ala UTS**), berkas pada paket ini dikelompokkan menjadi **Materi Inti Fokus UAS 2026** dan **Materi Pengayaan Arsip Klasik**:

| Kategori | Dokumen Terkait | Fokus Kisi-Kisi UAS 2026 |
|:---|:---|:---|
| **Fokus Utama UAS 2026 (Wajib)** | **Modul 00**, **Modul 01**, **Modul 06**, **Bank Soal 01**, ***Cheat Sheet*** (hal. 1--4), **Simulasi UAS** | *Assembly* & *branching* RV32I (`beq/bne/blt/bge/bltu/bgeu`, `jal/jalr`, *stack* & *little-endian*), format instruksi `R/I/S/B/U/J` & *bit-scrambling*, *Datapath* & tabel kontrol *Single-Cycle* (CS61C & Harris--Harris + 5 tahap `IF-ID-EX-MEM-WB` + jalur kritis), serta teori dasar komputer (*Iron Law*, Hukum Amdahl, integer *unsigned*/*two's complement*, shift/cast C, IEEE-754). |
| **Pengayaan Lanjutan & Arsip** | **Modul 02--05**, **Bank Soal 02**, ***Cheat Sheet*** (hal. 5--6) | *Pipelining* 5-tahap, *Pipeline Hazards* (*Forwarding*, *Load-Use Stall*, *Instruction Reordering*, *Branch Predictor* 1/2-bit), Hierarki Memori & *Cache* (DM/SA/FA, SRAM, 3C, AMAT), serta *Virtual Memory* (PT 1/2-level `Sv32`, TLB, *Page Fault*, VIPT). |

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Kuliah & Suplemen Teori Dasar (`01-materi-uas/`)

| Urutan | Status UAS | Cakupan Silabus (RISC-V RV32I) | Hal. / Kata / Figur | PDF |
|:---:|:---:|:---|:---:|:---:|
| 0 | **Fokus UAS** | Fondasi ISA RV32I: Representasi Data, *Branching* & Lompatan, Format Instruksi (`R/I/S/B/U/J`), *Data Transfer* *Little-Endian*, Prosedur *Stack*, & *Array*/*Struct* | 13 hal · 5.624 · 3 vektor · 5 sumber · 0 plot | [Modul 00](01-materi-uas/Modul-00_ISA-RISC-V_Format-Instruksi_Data-Transfer_Prosedur-Stack-dan-Struktur-Data.pdf) |
| 1 | **Fokus UAS** | Desain Prosesor RISC-V: ALU 1-Bit/*Flag Zero* & CLA, *Datapath* & Kontrol *Single-Cycle* (CS61C & Harris--Harris + Audit Gambar 3 MIPS), Jalur Kritis, serta *Multicycle* & CPI | 13 hal · 4.683 · 3 vektor · 6 sumber · 0 plot | [Modul 01](01-materi-uas/Modul-01_Desain-Prosesor-RISC-V_ALU_Datapath-Single-Cycle-dan-Multicycle.pdf) |
| 2 | Pengayaan | *Pipelining* Prosesor 5-Tahap (`IF-ID-EX-MEM-WB`), *Pipeline Register*, Kontrol Terpipa, serta Analisis *Speedup*, *Throughput*, & Ketidakseimbangan Tahap | 9 hal · 4.075 · 4 vektor · 2 sumber · 1 plot | [Modul 02](01-materi-uas/Modul-02_Pipelining-Prosesor-RISC-V_Tahapan-Lima-Tingkat-dan-Analisis-Kinerja.pdf) |
| 3 | Pengayaan | *Pipeline Hazards*: Dependensi Data RAW, *Forwarding* (`EX/MEM` & `MEM/WB`), *Load-Use Stall*, *Instruction Reordering*, & *Branch Prediction* 1/2-Bit | 13 hal · 6.030 · 10 vektor · 4 sumber · 0 plot | [Modul 03](01-materi-uas/Modul-03_Pipeline-Hazards_Forwarding-Stalling-dan-Branch-Prediction.pdf) |
| 4 | Pengayaan | Hirarki Memori & *Cache*: Prinsip Lokalitas, Pemetaan *Direct-Mapped* / *Set-Associative* / *Fully-Associative*, Anggaran SRAM, *Miss* 3C, & AMAT | 13 hal · 5.874 · 2 vektor · 9 sumber · 1 plot | [Modul 04](01-materi-uas/Modul-04_Hirarki-Memori-dan-Cache_Direct-Mapped_Set-Associative-dan-AMAT.pdf) |
| 5 | Pengayaan | *Virtual Memory*: Translasi VA ke PA, *Page Table* 1-Level & 2-Level (`Sv32`), TLB, *Page Fault*, serta Integrasi TLB/*Cache* & Pengindeksan Paralel VIPT | 11 hal · 4.399 · 1 vektor · 7 sumber · 0 plot | [Modul 05](01-materi-uas/Modul-05_Virtual-Memory_Tabel-Halaman_TLB-dan-Integrasi-Cache.pdf) |
| 6 | **Fokus UAS** | Suplemen Kisi-Kisi UAS: Abstraksi Komputer, Alur Kompilasi C, *Iron Law* & Hukum Amdahl, Representasi Bit/Hex, Integer *Two's Complement*/*Overflow*, & IEEE-754 + *Round-to-Even* | 13 hal · 5.371 · 0 vektor · 7 sumber · 0 plot | [Modul 06](01-materi-uas/Modul-06_Suplemen-Kisi-Kisi-UAS_Teori-Dasar-Komputer_Kinerja-CPU_Integer_dan_IEEE-754.pdf) |

### Tahap 2: Bank Soal Resmi & Kurasi Arsip UAS (`02-bank-soal-dan-pembahasan/`)

| Bundel | Status UAS | Cakupan Paket Ujian | Hal. / Kata / Figur | PDF |
|:---:|:---:|:---|:---:|:---:|
| **Bank Soal 01** | **Fokus UAS** | Latihan Resmi K03, Datapath, Tugas 2--6, Kuis 01, & Tutorial 2026: *Latihan #2 Data Transfer*, *Tugas 6* Format Instruksi (`0xCB8C9263`), *Tugas 5*, *Tutorial No. 5*, *Latihan Datapath & Control* (CS61C, Harris--Harris, & Audit Gambar 3 MIPS), serta kurasi Teori Dasar Komputer (*Kuis 01*, *Tugas 2--4*, *Tutorial No. 1--4*) | 22 hal · 8.126 · 4 vektor · 3 sumber · 0 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_Latihan-Resmi-K03_dan_Tugas-RISC-V-2026.pdf) |
| **Bank Soal 02** | Pengayaan | Kurasi 7 Soal Arsip UAS ITB (Bundel 2017 adaptasi RV32I & arsip klasik): *loop/pointer/rekursi stack frame*, *datapath single-cycle*, *pipeline hazard & reordering*, lokalitas *array* 2D, *cache* 13-bit 2-*way*/SRAM/AMAT, serta translasi VA/TLB/PT/*Cache*, `Sv32`, & VIPT | 17 hal · 6.501 · 4 vektor · 5 sumber · 0 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_Kurasi-Arsip-UAS-Prosesor-Pipelining-Cache-dan-Virtual-Memory_RV32I.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Status UAS | Fokus Utama | Hal. / Kata / Figur | PDF |
|:---|:---:|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UAS** | **Fokus UAS** | Halaman 1--4: Kinerja CPU/Integer/IEEE-754, *Green Card* RV32I & *Little-Endian*, Format B/J & ALU/CLA, serta *Datapath* & Kontrol CS61C/Harris--Harris; Halaman 5--6: *Pipeline*/*Forwarding*/*Branch Predictor*, *Cache*/VM/TLB/VIPT, *Decision Tree*, dan 10 Jebakan Klasik UAS | 6 hal · 2.874 · 0 vektor · 11 sumber · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UAS_EL3011.pdf) |
| **Simulasi Prediksi UAS 2026/2027** | **Fokus UAS** | 4 Bagian (100 poin) mode ujian tutup buku 150 menit selaras Kisi-Kisi UAS 2026: Bagian A Teori Dasar Komputer (*Iron Law*/Amdahl/Integer/IEEE-754), Bagian B *Assembly* RV32I & *Branching*/*Little-Endian*, Bagian C Format Instruksi & `lui+addi`, Bagian D *Single-Cycle Datapath* CS61C (5 tahap, tabel kontrol, jalur kritis) beserta rubrik | 7 hal · 2.943 · 1 vektor · 1 sumber · 0 plot | [Simulasi UAS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_EL3011_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh kode sumber `.tex`, paket gaya bersama (`common/el3011-riscv.sty`, `common/el3011-datapath.sty`, `common/el3011-summary.sty`), 42 aset gambar 300 DPI (`figures/`), penguji gaya/diksi/independensi/log (`build_and_lint.py`), serta keempat skrip verifikasi matematis dan simulasi (`tools/verify_el3011_m00_m02.py`, `tools/verify_el3011_m03_m05.py`, `tools/verify_el3011_m06.py`, dan `tools/verify_el3011_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memeriksa seluruh perhitungan dan membangun ulang ke-11 PDF secara ketat:

```bash
cd latex-src
python3 tools/verify_el3011_m00_m02.py
python3 tools/verify_el3011_m03_m05.py
python3 tools/verify_el3011_m06.py
python3 tools/verify_el3011_exams.py
make all   # atau: python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Seluruh berkas sumber latihan kelas K03 (*Latihan #2*, *RISC-V Instruction Formats*), tugas dan kuis publik (`Tugas-2` sampai `Tugas-6`, `Kuis_16-09-2026`, `Latihan_RISC-V_Datapath-and-Control.pdf`), serta paket tutorial tanggal 23 Oktober 2026 beserta catatan batas repositori tersimpan di [`00-arsip-mentah/`](00-arsip-mentah/README.md).
