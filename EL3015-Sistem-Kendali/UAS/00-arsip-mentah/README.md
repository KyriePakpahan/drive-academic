# Arsip Sumber Mentah — UAS EL3015 Sistem Kendali (STEI ITB)

Folder ini menyimpan inventaris referensi sumber mentah resmi yang digunakan untuk menyusun seluruh dokumen materi, bank soal, ringkasan, dan simulasi prediksi UAS **EL3015 Sistem Kendali** STEI ITB. Berkas biner besar (PDF asli, slide, buku teks) tidak dikomit ke repositori Git; salinan kerja lokal diunduh ke `/tmp/sem6_sources/el3015/`.

---

## 1. Buku Teks Acuan Utama
| Sumber | Penulis / Penerbit | Cakupan UAS |
| :--- | :--- | :--- |
| *Control Systems Engineering*, 7th Edition (2015) | Norman S. Nise (John Wiley & Sons) | Bab 9 (Desain Kompensator via Root Locus), Bab 10 (Teknik Respons Frekuensi: Bode & Nyquist), Bab 11 (Desain via Respons Frekuensi), Bab 13 (Sistem Kendali Digital) |
| *Solutions Manual — Control Systems Engineering* | Norman S. Nise | Kunci verifikasi studi kasus & latihan Bab 9, 10, 11, dan 13 |
| *Modern Control Engineering*, 5th Edition (2010) | Katsuhiko Ogata (Prentice Hall) | Sketsa plot polar/Nyquist & contoh stabilitas pole di sumbu $j\omega$ |

---

## 2. Slide Kuliah Resmi EL3015 ITB (Cakupan UAS)
| Berkas Sumber | Halaman | Topik Utama | Pemetaan Modul UAS |
| :--- | :---: | :--- | :--- |
| `08b_design_via_root_locus.pdf` | 20 | Desain via Root Locus (1): kompensasi PI ideal & kompensator Lag | Modul 01 |
| `08c_design_via_root_locus.pdf` | 18 | Desain via Root Locus (2): kompensasi PD ideal & kompensator Lead | Modul 01 |
| `08d_design_via_root_locus.pdf` | 35 | Desain via Root Locus (3): PID, Lag-Lead, realisasi rangkaian aktif/pasif (Tabel 9.10–9.11) | Modul 01 |
| `09b_nyquistcriterion.pdf` | 23 | Kriteria Nyquist, pemetaan kontur, dan indentasi pole pada sumbu $j\omega$ | Modul 02 |
| `10a_stability_analysis.pdf` | 29 | Kestabilan via Nyquist, margin penguatan & fasa, katalog plot polar (Ogata) | Modul 02, 03 |
| `10b_analysis_via_bodeplot.pdf` | 35 | Margin kestabilan di Bode, relasi $\zeta$–$\Phi_M$–$\omega_{BW}$, *gain adjustment*, pembacaan $K_p/K_v/K_a$ | Modul 02, 03 |
| `12_digitalcontrol_ztransform.pdf` | 30 | Konversi A/D–D/A, pemodelan sampler & ZOH, Transformasi-Z, fungsi alih pulsa & reduksi blok | Modul 04 |
| `13_digitalcontrol_2_stability.pdf` | 22 | Kestabilan bidang-$z$, transformasi bilinear + Routh-Hurwitz, error *steady-state* & transien bidang-$z$ | Modul 05 |
| `Extra_Digital_Control.pdf` | 20 | Saturasi aktuator, *integrator wind-up*, *anti-windup*, *aliasing*, algoritma PID digital (posisi & kecepatan), H-bridge PWM | Modul 05 |

---

## 3. Arsip Soal UAS, Solusi Resmi, Kuis Pasca-UTS, & PR EL3015 ITB
| Berkas Sumber | Jenis & Tanggal | Cakupan Soal | Pemetaan Bank Soal |
| :--- | :--- | :--- | :--- |
| `EL3015_UAS_23.pdf` + `EL3015_UAS_23_Solusi.pdf` | UAS 22-23/II (16 Mei 2023) + Solusi | Kompensator PI via Root Locus, Nyquist & Bode + desain kompensator $K_v=10$, kendali digital ZOH $K/(s+1)$ | Bank Soal 01 |
| `EL3015_UAS_24.pdf` | UAS 23-24/II (5 Juni 2024) | Root Locus & Nyquist $K/(s(s+8)(s+20))$, desain gain via Bode MATLAB ($K=7000$, $\zeta=0{,}47774$), kendali digital ZOH $K/(s+2)$ | Bank Soal 01 |
| `EL3015_UAS_25.pdf` | UAS 24-25/II (20 Juni 2025) | Root Locus & Nyquist $K(s+2)/(s(s+1)(s+4))$, desain pengendali via Bode ($K=100$, target $5\%\text{ OS}$), kendali digital ZOH $K/(s+0{,}1)$ vs kontinu | Bank Soal 02 |
| `Kuis 2 24-25/II` (dalam `PR9.pdf`) | Kuis 2 (8 Mei 2025) | Sistem *non-minimum phase* $L(s)=K(s-2)^2/((s+1)(s+2))$: Nyquist, $\omega_{gc}/\omega_{pc}$, GM/PM, Routh-Hurwitz | Bank Soal 01 |
| `Kuis_3_2026.pdf` & `BukanKuis.pdf` | Kuis 3 Kendali Digital (2026) | Batas $K$ dan batas periode sampling $T$ pada sistem ZOH orde-2 (UAV *pitch*, analog disk) serta $e_{ss}$ digital | Bank Soal 01 & 02 |
| `[Outdated]2021_UTSGenap_EL3015.pdf` (Soal 2–4) | Ujian 2021 | Desain kompensator Lead/Lag/PID via Root Locus, Bode & margin, identifikasi TF dari plot Bode | Bank Soal 02 |
| `Bundel_Sem6_2018.pdf` (hlm. 30–54) | UTS II 15/16, UTS II 16/17, UAS 16/17 + Solusi | Lead/Lag/PI Root Locus & Bode, Nyquist, transformasi bilinear kendali digital | Bank Soal 01 & 02 |
| `PR7.pdf`–`PR11.pdf` | PR Pasca-UTS 2024/2025 | Desain Root Locus, Nyquist & Bode non-unity feedback, Kuis 2 2025, Lag domain frekuensi (Nise 11.3), ZOH & stabilitas diskrit (Nise 13.4, 13.7) | Bank Soal 01 & Modul 01–05 |

---

## 4. Catatan Audit Sumber Kritis
1. **Plot Bode Resmi UAS 2024 Soal 2**: Berkas `EL3015_UAS_24.pdf` (hlm. 2) menyediakan grafik Bode MATLAB bersih dengan dua *data cursor* terverifikasi untuk $K = 7000$: pada $\omega = 4{,}27\text{ rad/s}$ ($18{,}9\text{ dB}, -130^\circ$) dan pada $\omega = 12{,}6\text{ rad/s}$ ($3{,}97\text{ dB}, -180^\circ$).
2. **Soal Digital UAS 2023/2024/2025 butir *unit ramp***: Plant $G_1(s) = K/(s+a)$ tanpa integrator murni menghasilkan sistem diskrit tipe 0 sehingga error *steady-state* terhadap masukan *unit ramp* bernilai tak hingga ($\infty$) untuk sebarang $K$ dan $T$ (tidak bergantung pada $T$); pembuktian formal dilakukan menggunakan teorema nilai akhir diskrit.
