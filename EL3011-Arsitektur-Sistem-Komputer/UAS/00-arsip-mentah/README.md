# Arsip Mentah UAS EL3011 Arsitektur Sistem Komputer

Direktori ini menyimpan seluruh naskah soal latihan, tugas, kuis, dan tutorial resmi mata kuliah EL3011 Arsitektur Sistem Komputer yang dapat diarsipkan secara terbuka sebelum disusun menjadi modul materi dan bank soal.

> **Catatan Hak Cipta dan Batas Repositori:** Seluruh salinan slide kuliah dosen (`CS61C`, `DDCArv_Ch6`, seri `EL3011-01` sampai `EL3011-05`, seri `Bab01`, `Bab07` sampai `Bab12`, seri `EL3011-07` sampai `EL3011-15`), modul praktikum (`Modul_EL-3111_Arsikom_2023-2024.pdf`), kartu referensi kelas (`RISC-V Reference Card.pdf`), rangkuman eksternal (`EL3011_Cheatsheet.pdf`, `EL3011_Rangkuman.pdf`), dan arsip bundel himpunan (`Bundel Soal Elektroteknik 2017.pdf`) disimpan hanya pada direktori *scratch* lokal dan **tidak** dimasukkan ke dalam repositori ini. Kartu referensi standar **RISC-V Green Card** (`referensi-utama/`) serta naskah arsip UTS (`uts-referensi/`) diarsipkan di bawah ini sesuai ruang lingkup arsip terbuka paket UAS.

## Ringkasan Isi

1. **`latihan-k03-2026/`** (transkripsi verbatim dua berkas latihan resmi kelas K03 tahun 2026)
   - `Latihan-02_RISCV-Data-Transfer_EL3011-K03.md`: naskah lengkap *Latihan #2 : RISCV DATA TRANSFER (EL3011 - K03)* yang memuat segmen `Setup`, `Calc1`, `Calc2`, tabel register awal (`x2`, `x5` sampai `x11`), dan tabel memori *little-endian* alamat `0x100` sampai `0x11C`.
   - `RISCV-Instruction-Formats_EL3011-K03.md`: naskah lengkap *RISC-V INSTRUCTION FORMATS* (*Tugas 6*) yang memuat dekode heksadesimal ke assembly (butir 1a), pengkodean assembly ke heksadesimal (butir 1b), analisis format tipe-B `bne s8, s9, L1` (butir 2a), dan analisis format tipe-J `jal ra, L2` (butir 2b).

2. **`tugas-dan-kuis/`** (lembar soal tugas dan kuis publik EL3011 tahun 2026)
   - `Tugas-2_Representasi-Bit.pdf` (3 halaman, 64,6 KiB): latihan konversi basis biner-heksadesimal, aritmetika heksadesimal, operasi Boolean vektor bit, dan pergeseran bit.
   - `Tugas-3_Integer.pdf` (1 halaman, 51,4 KiB): latihan batas bilangan *unsigned* dan *two's complement*, ekspresi C 8-bit, serta pergeseran logika dan aritmetika 32-bit.
   - `Tugas-4_Floating-Point.pdf` (1 halaman, 61,6 KiB): latihan representasi IEEE 754 *single precision* 32-bit.
   - `Tugas-5_RISC-V-Assembly.pdf` (2 halaman, 46,5 KiB): delapan instruksi dasar RISC-V independen (*Data Memory* dan *Register*, soal 1) serta translasi kode array C ke RISC-V (soal 2).
   - `Tugas-6_RISC-V-Instruction-Format.pdf` (2 halaman, 50,3 KiB): salinan PDF asli untuk latihan *RISC-V Instruction Formats* kelas K03.
   - `Kuis_16-09-2026_Arsikom.pdf` (1 halaman, 61,5 KiB): naskah *Kuiz 01* berisi tabel evaluasi operasi bit dan aritmetika 4-bit *unsigned* serta *two's complement*.
   - `Latihan_RISC-V_Datapath-and-Control.pdf` (3 halaman, 395,5 KiB): handout latihan *RISC-V Datapath and Control* (*Single-Cycle CPU*) yang memuat diagram versi *CS61C Berkeley* (`Gambar 1`), *Harris & Harris* (`Gambar 2`), dan gambar berlabel *Patterson & Hennessy* (`Gambar 3`), disertai Soal 1 (penelusuran 5 tahapan `IF`, `ID`, `EX`, `MEM`, `WB` untuk `lw x13, 4(x10)`) dan Soal 2 (pengisian tabel sinyal kendali versi *CS61C* untuk `addi`, `lw`, `sw`, dan `beq`).

3. **`tutorial-2026/`** (paket soal dan pembahasan tutorial UTS tanggal 23 Oktober 2026)
   - `Tutorial-23-10-2026_Soal.pdf` (2 halaman, 2,0 MiB): 5 soal terpadu meliputi representasi integer, perkalian integer 3-bit, *shifting* dan *casting*, operasi *bitwise* *little-endian* serta *half-precision floating point*, dan eksekusi instruksi RISC-V (`slli`, `addi`, `lw`).
   - `Tutorial-23-10-2026_Jawaban.pdf` (3 halaman, 4,6 MiB): catatan pembahasan tulisan tangan resmi tutorial tanggal 23/24 Oktober 2026 yang mencakup penelusuran nilai memori dan register soal nomor 1 sampai 5.

4. **`referensi-utama/`** (kartu referensi resmi standar RV32I)
   - `RISC-V_Green-Card_Reference-Data.pdf` (2 halaman, 3,0 MiB): *RISC-V Reference Data Card ("Green Card")* resmi Patterson & Hennessy (*Computer Organization and Design: RISC-V Edition*), memuat set instruksi dasar `RV32I`, ekstensi `RV64M`/`RV32F`/`RV32D`/`RV32A`, tabel **Core Instruction Formats** (`R`, `I`, `S`, `SB`, `U`, `UJ`), daftar *Pseudo Instructions*, *Opcodes in Numerical Order*, konvensi register & ABI (`x0`--`x31`, `f0`--`f31`), standar IEEE 754, peta memori & *stack frame*, serta awalan ukuran desimal/biner. *(Catatan: berkas ini bersesuaian dengan tautan rujukan `RISC-V-Reference-Data-Green-Card.pdf` yang tercantum di `Latihan-02` kelas K03.)*

5. **`uts-referensi/`** (arsip naskah Ujian Tengah Semester EL3011)
   - `EL3011_UTS.pdf` (8 halaman, 617,7 KiB): arsip 6 soal UTS klasik EL3010/EL3011 (ISA IA32) yang meliputi operasi memori & register, batas bilangan & penjumlahan 5-bit serta fungsi *shift* C, *floating point* 7-bit, *condition codes* (`SF`, `ZF`, `OF`, `CF`), dan *disassembly* `_dofor` serta `_min1`.
   - `EL3011_UTS_2025.pdf` (3 halaman, 131,8 KiB): naskah UTS resmi EL3011 tanggal 29 Oktober 2025 yang memuat 7 soal mencakup penjumlahan 5-bit, perkalian 3-bit, fungsi *shift* C 32-bit (`fun1`/`fun2`), arsitektur 16-bit *little-endian* beserta IEEE-754 *half-precision*, *floating point* 12-bit, serta dua soal assembly RISC-V (`Soal 6` translasi ke C dan `Soal 7` eksekusi instruksi independen).
