# Arsip Mentah UAS EL3011 Arsitektur Sistem Komputer

Direktori ini menyimpan seluruh naskah soal latihan, tugas, kuis, dan tutorial resmi mata kuliah EL3011 Arsitektur Sistem Komputer yang dapat diarsipkan secara terbuka sebelum disusun menjadi modul materi dan bank soal.

> **Catatan Hak Cipta dan Batas Repositori:** Seluruh salinan slide kuliah dosen (`CS61C`, `DDCArv_Ch6`, seri `Bab07` sampai `Bab12`, seri `EL3011-07` sampai `EL3011-15`), kartu referensi (`RISC-V Reference Card.pdf`), rangkuman eksternal (`EL3011_Cheatsheet.pdf`, `EL3011_Rangkuman.pdf`), dan arsip bundel himpunan (`Bundel Soal Elektroteknik 2017.pdf`) disimpan hanya pada direktori *scratch* lokal dan **tidak** dimasukkan ke dalam repositori ini.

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
