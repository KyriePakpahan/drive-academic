# Latihan #2 : RISCV DATA TRANSFER (EL3011 - K03)

> Transkripsi verbatim dari berkas resmi `Latihan #2 _ RISCV DATA TRANSFER.pdf` (EL3011 - K03, 2026).

---

## Naskah Soal Verbatim

**Latihan #2 : RISCV DATA TRANSFER**
**EL3011 - K03**

Dibawah ini merupakan instruksi assembly dari ISA RISCV RV32I dan tabel alamat dan isi data dari register dan beberapa memori.

1. Kerjakan setiap assembly instruksi berikut lalu berikan nilai akhir dari tabel register dan memori!
2. Buatkan perkiraan kode C asli yang merepresentasikan dari algoritma ini?

### Kode Assembly RV32I

```asm
Setup:
  slli t2, t1, 2
  sub t2, t2, t1
  sub a0, t2, t0
  addi a1, t1, 1
  slli t0, a0, 2
  sub sp, sp, t0
  add s0, sp, zero
  sub sp, sp, a1
  add s1, sp, zero

Calc1:
  lw t0, 0(s0)
  lw t1, 8(s0)
  add t0, t0, t1
  lw t1, 4(s0)
  sub t0, t0, t1
  sw t0, 8(s0)

Calc2:
  lw t0, 0(s0)
  srli t0, t0, 8
  andi t0, t0, 0xFF
  lbu t1, 1(s1)
  lbu t2, 2(s1)
  add t1, t1, t2
  sub t1, t1, t0
  sb t1, 4(s1)
```

### Tabel Register Awal

| Register | Data |
| :--- | :--- |
| `x2` | `0x0000011C` |
| `x5` | `0x00000009` |
| `x6` | `0x00000004` |
| `x7` | *(kosong)* |
| `x8` | `0x00000100` |
| `x9` | *(kosong)* |
| `x10` | *(kosong)* |
| `x11` | *(kosong)* |

### Tabel Memori Awal

| Alamat Memori | +3 | +2 | +1 | +0 |
| :--- | :--- | :--- | :--- | :--- |
| `0x100` | `0xAA` | `0x12` | `0x23` | `0x45` |
| `0x104` | `0xFF` | `0x98` | `0xAB` | `0xCD` |
| `0x108` | `0xF1` | `0x11` | `0x73` | `0x24` |
| `0x10C` | `0x2A` | `0xB4` | `0x55` | `0x6C` |
| `0x110` | `0x00` | `0x00` | `0x10` | `0xA3` |
| `0x114` | `0xFF` | `0XFF` | `0xE1` | `0x18` |
| `0x118` | `0x00` | `0x00` | `0x10` | `0x4F` |
| `0x11C` | `0x00` | `0x00` | `0x00` | `0x00` |

> **Catatan cetak naskah asli:** Pada alamat `0x114` kolom `+2`, tertulis `0XFF` dengan huruf `X` kapital (secara nilai sama dengan `0xFF`). Pada bagian bawah lembar soal tercetak catatan:
> `RISCV Green Card: In attached file in this assignment or can use in internet or any you find in internet https://dejazzer.com/coen2710/lectures/RISC-V-Reference-Data-Green-Card.pd`
