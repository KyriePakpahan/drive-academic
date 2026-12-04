# RISC-V INSTRUCTION FORMATS (EL3011 - K03)

> Transkripsi verbatim dari berkas resmi `Tugas 6 RISC-V Instruction Format.pdf` (EL3011 Arsitektur Sistem Komputer - K03, 2026).

---

## Naskah Soal Verbatim

**EL3011 ARSITEKTUR SISTEM KOMPUTER**
**RISC-V INSTRUCTION FORMATS**

### 1. RISC-V Instruction Format Basics

**a.** Tuliskan instruksi RISC-V dari bilangan heksadesimal berikut:

| No | RISC-V Machine Language | RISC-V Assembly Language |
| :---: | :--- | :--- |
| 1 | `0x41FE83B3` | |
| 2 | `0xFDA48393` | |
| 3 | `0xFFA9A383` | |
| 4 | `0x01429BA3` | |

**b.** Tuliskan instruksi RISC-V berikut dalam bilangan heksadesimal::

| No | RISC-V Assembly Language | RISC-V Machine Language |
| :---: | :--- | :--- |
| 1 | `sub t2, t4, t6` | |
| 2 | `addi t2, s1, -38` | |
| 3 | `lb s4, 0x1F(s4)` | |
| 4 | `sw t2, -6(s3)` | |

> **Catatan cetak naskah asli:** Butir 1b, 2a, dan 2b tercetak menggunakan tanda titik dua ganda (`::`).

### 2. RISC-V Branch Instruction

**a.** Diketahui kode RISC-V sebagai berikut::

| Alamat | Instruksi |
| :--- | :--- |
| `0x00354` | `L1: addi S1, S1, 1` |
| `0x00358` | `    sub t0, t1, s7` |
| `…` | |
| `0x00EB0` | `    bne s8, s9, L1` |

> **Catatan cetak naskah asli:** Pada alamat `0x00354`, register tercetak `S1, S1` dengan huruf kapital; dalam konvensi ABI RISC-V standar register tersebut adalah `s1` (`x9`).

- Gambarkan format instruksi `bne`, tentukan `opcode` dan `funct3` dari *reference card*.
- Untuk instruksi `bne s8, s9, L1` tuliskan nilai register pada format instruksinya.
- Hitung *branch offset* `L1`, kemudian konstruksikan nilai *immediate*-nya. Gambarkan posisi bit *offset* alamat dalam membentuk nilai *immediate*-nya.
- Tuliskan instruksi dalam kode heksadesimal.

**b.** Diketahui kode RISC-V sebagai berikut::

| Alamat | Instruksi |
| :--- | :--- |
| `0x0540C` | `    jal ra, L2` |
| `0x05410` | `    add s1, s2, s3` |
| `…` | |
| `0xABC04` | `L2: add s4, s5, s8` |

- Gambarkan format instruksi `jal`, tentukan `opcode` dari *reference card*.
- Untuk instruksi `jal ra, L2` tuliskan nilai register pada format instruksinya.
- Hitung *branch offset* `L2`, kemudian konstruksikan nilai *immediate*-nya. Gambarkan posisi bit *offset* alamat dalam membentuk nilai *immediate*-nya.
- Tuliskan instruksi dalam kode heksadesimal.

> **Catatan cetak naskah asli:** Pada butir 2b poin ketiga tercetak frasa *"Hitung branch offset L2"* meskipun instruksi yang digunakan adalah `jal` (*jump and link*, format tipe-J).
