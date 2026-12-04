# Arsip Sumber Mentah — UTS EL3015 Sistem Kendali (STEI ITB)

Folder ini menyimpan inventaris referensi sumber mentah resmi yang digunakan untuk menyusun seluruh dokumen materi, bank soal, ringkasan, dan simulasi prediksi UTS **EL3015 Sistem Kendali** STEI ITB. Berkas biner besar (PDF asli, slide, buku teks) tidak dikomit ke repositori Git agar repositori tetap ringan dan bebas pelanggaran hak cipta; salinan kerja lokal diunduh ke `/tmp/sem6_sources/el3015/`.

---

## 1. Buku Teks Acuan Utama
| Sumber | Penulis / Penerbit | Cakupan UTS |
| :--- | :--- | :--- |
| *Control Systems Engineering*, 7th Edition (2015) | Norman S. Nise (John Wiley & Sons) | Bab 1 (Pengantar), Bab 2 (Pemodelan Domain Frekuensi), Bab 3 (State-Space), Bab 4 (Respons Waktu), Bab 5 (Reduksi Diagram Blok & SFG), Bab 6 (Kestabilan Routh-Hurwitz), Bab 7 (Error Steady-State & Sensitivitas), Bab 8 (Teknik Root Locus) |
| *Solutions Manual — Control Systems Engineering* | Norman S. Nise | Kunci verifikasi soal latihan & studi kasus |
| *Modern Control Engineering*, 5th Edition (2010) | Katsuhiko Ogata (Prentice Hall) | Tabel penalaan PID metode kedua Ziegler-Nichols (Tabel 8-2) & analisis kestabilan |

---

## 2. Slide Kuliah Resmi EL3015 ITB (Cakupan UTS)
| Berkas Sumber | Halaman | Topik Utama | Pemetaan Modul UTS |
| :--- | :---: | :--- | :--- |
| `01a_introduction-ppt.pdf` | 27 | Pengantar dan contoh aplikasi sistem kendali | Modul 01 |
| `01b_elementsofsystem.pdf` | 33 | Sistem *open-loop* vs *closed-loop*, linearitas, linearisasi Taylor, Transformasi Laplace, fungsi alih | Modul 01 |
| `02a_mathmodeling_rev1.pdf` | 21 | Pemodelan jaringan listrik (*mesh*, *nodal*, Cramer), mekanik translasi, analogi elektrik–mekanik | Modul 01 |
| `02b_mathmodeling_rotational_rev1.pdf` | 18 | Pemodelan mekanik rotasi, sistem transmisi roda gigi (*gear train*), linearisasi rangkaian nonlinear | Modul 01 |
| `02c_DC-Motor.pdf` | 5 | Pemodelan elektromekanikal motor DC (Prof. Arief Syaichu Rohman) | Modul 01 |

---

## 3. Arsip Soal UTS, Solusi Resmi, Kuis, & PR EL3015 ITB
| Berkas Sumber | Jenis & Tanggal | Cakupan Soal | Pemetaan Bank Soal |
| :--- | :--- | :--- | :--- |
| `Bundel_Sem6_2018.pdf` (hlm. 14–29) | UTS 2015/2016 & UTS 2016/2017 + Solusi | Rangkaian RLC state-space, PI paralel, sensitivitas, motor servo tachometer, Root Locus | Bank Soal 01 |
| `[Soal] 2021_UTSGenap2_EL3015.pdf` | Ujian 1 (27 Feb 2021) | *Belt printer* (SFG/Mason/Routh), kendali posisi motor DC, $K_v$ & sensitivitas, orde-2 $\zeta=0{,}45$ | Bank Soal 01 |
| `[Outdated]2021_UTSGenap_EL3015.pdf` | Ujian 1/2 (27 Feb 2021, Soal 1) | Root Locus orde-4 $G(s) = K(s+2)/(s(s+1)(s^2+7s+12))$ | Bank Soal 01 |
| `[Soal] 2022_UTSGenap_EL3015.pdf` + `EL3015_UTS_22_Solusi.pdf` | Ujian 1 (26 Feb 2022) + Solusi | Rangkaian RLC orde-2 (blok/SFG/Mason), motor DC *power tools*, umpan balik ganda, PID Ziegler-Nichols | Bank Soal 01 |
| `[Soal] 2023_UTSGenap_EL3015.pdf` + `EL3015_UTS_23_Solusi.pdf` | UTS 22-23/II (14 Mar 2023) + Solusi | Sistem rotasional 3-poros 2-gear, reduksi non-unity feedback, PID Ziegler-Nichols, Root Locus lingkaran | Bank Soal 01 |
| `[Soal] 2025_UTSGenap_EL3015.pdf` | UTS 24-25/II (17 Apr 2025) | Interface inverting PI op-amp + buffer + servomotor DC state-space, PID *pitch* F-4C Phantom, Root Locus non-unity feedback | Bank Soal 02 |
| `[Soal] 2026_UTSGenap_EL3015.pdf` | UTS 25-26/II (9 Apr 2026) | Robot lengan-tunggal 1-DoF motor DC + gear, PID *positive feedback* & gangguan $D(s)$, Root Locus redaman negatif | Bank Soal 02 |
| `[Soal] Kuis 1 2026.pdf` | Kuis 1 25-26/II (12 Mar 2026) | Reduksi diagram blok multi-loop (pole/zero), desain orde-2 $10\%\text{ OS}$ & batas stabilitas | Bank Soal 02 |
| `BukanKuis2.pdf` | Kuis 2 Root Locus (Apr 2026) | Root Locus lengkap aturan 1–8 untuk $KG(s) = K(s+3)/(s^2-2s+2)$ & uji $\zeta=0{,}5, \omega_n=4{,}7$ | Bank Soal 02 |
| `PR1.pdf`–`PR6.pdf` & `TP2.pdf` | PR & Tugas Praktikum 2024/2025 | Pemodelan TF/state-space, motor DC, diagram blok, Routh-Hurwitz, PID & saturasi, Root Locus | Modul 01–05 & Bank Soal 02 |

---

## 4. Catatan Audit Sumber Kritis
1. **Orientasi Terminal Op-Amp UTS 2025 Soal 1**: Pada Gambar 1 `2025_UTSGenap_EL3015.pdf`, *Rangkaian interface* menempatkan terminal inverting (`-`) di atas dan non-inverting (`+`) di bawah (terhubung ke referensi), membentuk konfigurasi **inverting PI** dengan fungsi alih $-\left(\frac{R_2}{R_1} + \frac{1}{R_1 C s}\right)$, sedangkan *Rangkaian buffer* menempatkan terminal `+` di atas dan `-` di bawah (*non-inverting voltage follower* dengan penguatan $+1$).
2. **Tanda *Summing Junction* UTS 2026 Soal 2**: Loop umpan balik dalam melalui $K_2(s)$ bertanda **positif (`+`)**, yang tepat menghasilkan fungsi alih pengendali PI $V(s)/E(s) = K_p(1 + K_i/s)$ saat $K_1(s)=K_p$ dan $K_2(s)=K_i/(s+K_i)$; masukan gangguan $D(s)$ dan umpan balik $H(s)$ masuk ke *summing junction* ketiga dengan tanda negatif (`-`).
