# EL3011 Arsitektur Sistem Komputer

Paket terstruktur untuk persiapan **Ujian Akhir Semester (UAS) EL3011 Arsitektur Sistem Komputer**, Teknik Elektro ITB, dengan standardisasi penuh ke arsitektur **RISC-V RV32I**. Seluruh **10 dokumen (102 halaman, 46.175 kata, 48 gambar vektor TikZ, 2 grafik vektor PGFPlots)** disusun dalam LaTeX native dengan rujukan materi **David A. Patterson & John L. Hennessy, *Computer Organization and Design RISC-V Edition*** serta kurikulum resmi EL3011 ITB.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`tectonic`, keluarga huruf berbasis `TeX Gyre` & font mono kode terstruktur, `babel`, `microtype`, `tikz`, `pgfplots`, `tcolorbox`), menghasilkan 100% PDF vektor tanpa gambar raster (`\includegraphics`).
- Bahasa Indonesia akademik (EYD V) yang distandardisasi sesuai diksi kuliah arsitektur komputer (istilah teknis baku seperti *cache*, *pipeline*, *stall*, *forwarding*, *array*, serta tanpa kalimat retoris penuntun, tanpa tanda seru naratif, dan tanpa *em-dash*).
- Penurunan mekanisme dan jejak eksekusi lengkap tanpa celah (*zero-gap derivations*) disertai verifikasi programatik atas simulator eksekusi RV32I, memori *little-endian*, *pipeline cycle*, konfigurasi *cache*/SRAM/AMAT, serta translasi *Virtual Memory*/TLB (`latex-src/tools/verify_el3011_m00_m02.py`, `verify_el3011_m03_m05.py`, dan `verify_el3011_exams.py`).
- **Bank Soal 01**, **Bank Soal 02**, dan **Simulasi UAS** dipisah ketat menjadi **Bagian I (Naskah Soal)** dan **Bagian II (Pembahasan Independen)**: setiap butir diselesaikan tuntas secara mandiri tanpa merujuk modul materi, bab buku, maupun soal lain, dilengkapi kotak audit untuk salah cetak naskah asli atau adaptasi ISA klasik ke RV32I.
- ***Cheat Sheet* & Ringkasan Lengkap** (`4` halaman A4): merangkum kartu referensi RV32I (*Green Card*), peta pengacakan bit immediate B/J, tabel kontrol prosesor *Single-Cycle*, persamaan *Forwarding* & *Load-Use Stall* *Pipeline*, rumus *Cache*/SRAM/AMAT & *Virtual Memory*/TLB/VIPT, pohon keputusan soal ujian, serta **10 Jebakan Klasik UAS EL3011**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uas/`)

| Urutan | Cakupan Silabus (RISC-V RV32I) | Hal. / Kata / Vektor | PDF |
|:---:|:---|:---:|:---:|
| 0 | Fondasi ISA RV32I: Representasi Data, Format Instruksi (`R/I/S/B/U/J`), *Data Transfer* *Little-Endian*, Prosedur *Stack*, & Struktur Data (*Array*/*Struct*) | 11 hal · 4.955 · 5 tikz · 0 plot | [Modul 00](01-materi-uas/Modul-00_ISA-RISC-V_Format-Instruksi_Data-Transfer_Prosedur-Stack-dan-Struktur-Data.pdf) |
| 1 | Desain Prosesor RISC-V: ALU & *Carry-Lookahead Adder*, *Datapath* & Kontrol *Single-Cycle*, Jalur Kritis, serta Pengantar *Multicycle* & CPI | 10 hal · 4.173 · 4 tikz · 0 plot | [Modul 01](01-materi-uas/Modul-01_Desain-Prosesor-RISC-V_ALU_Datapath-Single-Cycle-dan-Multicycle.pdf) |
| 2 | *Pipelining* Prosesor 5-Tahap (`IF-ID-EX-MEM-WB`), Register Antartahap, serta Analisis *Speedup*, *Throughput*, & Ketidakseimbangan Tahap | 8 hal · 4.068 · 5 tikz · 1 plot | [Modul 02](01-materi-uas/Modul-02_Pipelining-Prosesor-RISC-V_Tahapan-Lima-Tingkat-dan-Analisis-Kinerja.pdf) |
| 3 | *Pipeline Hazards*: Dependensi Data RAW, *Forwarding* (`EX/MEM` & `MEM/WB`), *Load-Use Stall*, *Instruction Reordering*, & Prediksi Cabang 1/2-Bit | 12 hal · 6.053 · 13 tikz · 0 plot | [Modul 03](01-materi-uas/Modul-03_Pipeline-Hazards_Forwarding-Stalling-dan-Branch-Prediction.pdf) |
| 4 | Hirarki Memori & *Cache*: Prinsip Lokalitas, Pemetaan *Direct-Mapped* / *Set-Associative* / *Fully-Associative*, Anggaran SRAM, *Miss* 3C, & AMAT | 12 hal · 5.814 · 5 tikz · 1 plot | [Modul 04](01-materi-uas/Modul-04_Hirarki-Memori-dan-Cache_Direct-Mapped_Set-Associative-dan-AMAT.pdf) |
| 5 | *Virtual Memory*: Translasi VA ke PA, *Page Table* 1-Level & 2-Level (`Sv32`), TLB, *Page Fault*, serta Integrasi TLB/*Cache* & Pengindeksan Paralel VIPT | 9 hal · 4.362 · 4 tikz · 0 plot | [Modul 05](01-materi-uas/Modul-05_Virtual-Memory_Tabel-Halaman_TLB-dan-Integrasi-Cache.pdf) |

### Tahap 2: Bank Soal Resmi & Kurasi Arsip UAS (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian | Hal. / Kata / Vektor | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | Latihan Resmi K03 & Tugas RISC-V 2026: *Latihan #2 Data Transfer* (pelacakan *stack* & rekonstruksi kode C), *RISC-V Instruction Formats* (*Tugas 6* 1a/1b/2a/2b + audit ralat `0xCB8C9263`), *Tugas 5*, & *Tutorial 23/10/2026 No. 5* | 13 hal · 4.758 · 4 tikz · 0 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_Latihan-Resmi-K03_dan_Tugas-RISC-V-2026.pdf) |
| **Bank Soal 02** | Kurasi 7 Soal Arsip UAS ITB (Bundel 2017 adaptasi RV32I & arsip klasik): *loop/pointer/rekursi stack frame*, *datapath single-cycle*, *pipeline hazard & reordering*, lokalitas *array* 2D, *cache* 13-bit 2-*way*/SRAM/AMAT, serta translasi VA/TLB/PT/*Cache*, `Sv32`, & VIPT | 15 hal · 6.329 · 5 tikz · 0 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_Kurasi-Arsip-UAS-Prosesor-Pipelining-Cache-dan-Virtual-Memory_RV32I.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. / Kata / Vektor | PDF |
|:---|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UAS** | Kartu referensi RV32I (*Green Card*), peta pengacakan B/J, tabel kontrol *Single-Cycle*, logika *Forwarding/Stall*, rumus *Cache*/SRAM/AMAT & *Virtual Memory*/TLB/VIPT, pohon keputusan, serta 10 jebakan klasik UAS EL3011 | 4 hal · 2.398 · 1 tikz · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UAS_EL3011.pdf) |
| **Simulasi Prediksi UAS 2026/2027** | 5 soal integratif mode ujian tutup buku 150 menit (enkode/dekode & *Little-Endian*, *Single-Cycle* & `sltiu`, *Double Data Hazard* & prediktor 2-bit, *Cache* LRU & AMAT, serta VA/TLB/PT & bukti VIPT) beserta kunci terverifikasi dan rubrik 100 poin | 8 hal · 3.265 · 2 tikz · 0 plot | [Simulasi UAS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_EL3011_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh kode sumber `.tex`, paket gaya bersama (`common/el3011-riscv.sty`, `el3011-datapath.sty`, `el3011-summary.sty`), penguji gaya/independensi/log (`build_and_lint.py`), serta tiga skrip verifikasi matematis dan simulasi (`tools/verify_el3011_m00_m02.py`, `tools/verify_el3011_m03_m05.py`, dan `tools/verify_el3011_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memeriksa seluruh perhitungan dan membangun ulang ke-10 PDF:

```bash
cd latex-src
python3 tools/verify_el3011_m00_m02.py
python3 tools/verify_el3011_m03_m05.py
python3 tools/verify_el3011_exams.py
make all   # atau: python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Seluruh berkas sumber latihan kelas K03 (*Latihan #2*, *RISC-V Instruction Formats*), tugas dan kuis publik (`Tugas-2` sampai `Tugas-6`, `Kuis_16-09-2026`), serta paket tutorial tanggal 23 Oktober 2026 beserta catatan batas repositori tersimpan di [`00-arsip-mentah/`](00-arsip-mentah/README.md).
