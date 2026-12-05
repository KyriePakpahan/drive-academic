# Arsip Sumber Mentah: UTS EL3016 Sistem Komunikasi (STEI ITB)

Folder ini menyimpan inventaris referensi sumber mentah resmi yang digunakan untuk menyusun seluruh dokumen materi, bank soal, ringkasan, dan simulasi prediksi UTS **EL3016 Sistem Komunikasi** STEI ITB. Berkas biner besar (PDF buku teks, slide kuliah, dan pindaian soal asli) tidak dikomit ke repositori Git agar repositori tetap ringan dan menghormati hak cipta; salinan kerja lokal diunduh ke `/tmp/sem6_sources/el3016/` (dengan `Bundel_Sem6_2018.pdf` di `/tmp/sem6_sources/`).

---

## 1. Buku Teks Acuan Utama
| Sumber | Penulis / Penerbit | Cakupan UTS |
| :--- | :--- | :--- |
| *Communication Systems*, 4th Edition (2001) | Simon Haykin (John Wiley & Sons) | Bab 1 (Proses Acak WSS, Autokorelasi, PSD, Sistem LTI, *White & Narrowband Noise*) dan Bab 2 (Modulasi Gelombang Kontinu: Full AM, DSB-SC, QAM, SSB, VSB, FDM, PM/FM, Kurva Bessel, Aturan Carson, Kurva Universal, Penerima Superheterodyne, Analisis *Noise* & *Figure of Merit* AM/FM, *Pre-emphasis/De-emphasis*) |
| *Schaum's Outline of Analog and Digital Communications* | Hwei P. Hsu (McGraw-Hill) | Bab 3 (Modulasi Amplitudo), Bab 4 (Modulasi Sudut), Bab 7 (Proses Acak), Bab 8 (*Noise* pada Sistem Komunikasi Analog) |
| *A First Course in Digital Communications* (2009) | Ha H. Nguyen & Ed Shwedyk (Cambridge University Press) | Bab 2 (Transformasi Fourier & Sinyal Deterministik) dan Bab 3 (Probabilitas, Variabel Acak, Proses Acak WSS, & PSD) |

---

## 2. Slide Kuliah Resmi EL3016 ITB (Cakupan UTS)
| Berkas Sumber | Halaman | Topik Utama | Pemetaan Modul UTS |
| :--- | :---: | :--- | :--- |
| `Kuliah 1 Siskom AM.pdf` | 59 | Full AM, DSB-SC, SSB, VSB, FDM, *envelope detector* & demodulasi koheren (Emir M. Husni, STEI ITB) | Modul 01 |
| `Kuliah 2e Siskom Super Heterodyne Receiver.pdf` | 5 | Prinsip penerima superheterodyne, frekuensi antara (IF), dan *image frequency* | Modul 01 |
| `Kuliah 2f Siskom Super Heterodyne Receiver.pdf` | 6 | Blok diagram RF–Mixer–LO–IF–Detektor & contoh perancangan penerima AM/FM | Modul 01 |
| `Kuliah 2 Siskom FM PM.pdf` | 11 | Modulasi sudut PM & FM, frekuensi sesaat, dan indeks modulasi $\beta$ | Modul 02 |
| `Kuliah 2b Siskom FM.pdf` | 2 | *Narrowband FM* (NBFM) dan aproksimasi spektral | Modul 02 |
| `Kuliah 2c Siskom FM PM.pdf` | 4 | *Wideband FM* (WBFM), fungsi Bessel $J_n(\beta)$, aturan Carson, dan kurva universal | Modul 02 |
| `Kuliah 2d Siskom FM.pdf` | 5 | Demodulasi sinyal FM/PM (diskriminator frekuensi & PLL) | Modul 02 |
| `Kuliah 3b Siskom RandomProcesses.pdf` | 54 | Variabel acak, fungsi kerapatan probabilitas, dan proses acak stasioner | Modul 03 |
| `Kuliah 3c Siskom Signals & Random Processes.pdf` | 28 | Proses acak WSS, autokorelasi, teorema Wiener–Khinchin, PSD, dan sistem LTI | Modul 03 |
| `Kuliah 3a Siskom noise AM.pdf` | 14 | Model kanal AWGN, SNR keluaran, dan *Figure of Merit* (FOM) sistem AM & FM | Modul 04 |
| `Trig_Cheat_Sheet_Reduced.pdf` | 2 | Ringkasan identitas trigonometri acuan ujian | Modul 01–04 & Ringkasan |

---

## 3. Arsip Soal UTS, Latihan UTS, Kuis 1, & Bundel 2018 EL3016 ITB
| Berkas Sumber | Jenis & Periode | Cakupan Soal | Pemetaan Bank Soal |
| :--- | :--- | :--- | :--- |
| `[Soal] 2016_UTS_EL3016.pdf` (`Bundel_Sem6_2018.pdf` hlm. 56) | UTS 2015/2016 (Set A, 2 soal) | *Bandwidth* FM (*Carson* & penskalaan amplitudo/frekuensi), autokorelasi keluaran LTI $R_{xx}(\tau)=Ae^{-a|\tau|}$ | Bank Soal 01 |
| `[Soal] 2017_UTS_EL3016.pdf` (`Bundel_Sem6_2018.pdf` hlm. 57–60) | UTS 2015/2016 (Set B, 3 soal + solusi bundel) | FM/PM sinyal *piecewise* terbatas, PSD keluaran sistem 2-noise ($H_1$ diferensiator, $H_2$ LPF), SNR DSB-SC (atenuasi 60 dB) | Bank Soal 01 |
| `[Soal] 2018_UTS_EL3016.pdf` (`Bundel_Sem6_2018.pdf` hlm. 61–63) | UTS 2016/2017 (Nomor 3–8) | FM $\beta=50$, WSS & PSD $Y(t)=AX(t)\cos(\omega_c t+\theta)$, DSB 50% + SNR, PSD sistem integrator + 2 noise, proses Gaussian lewat filter $1/T$, MAP/LRT ambang bipolar | Bank Soal 01 |
| `[Soal] 2020_UTS_EL3016.pdf` | UTS Sem. I 2020/2021 (4 soal) | AM *dual-tone* & efisiensi $\eta$, *bandwidth* FM, perbandingan penskalaan *bandwidth* FM vs PM, demodulasi koheren DSB-AM dengan error fasa $\theta(t)$ | Bank Soal 01 |
| `[Soal] 2021_UTS_EL3016.pdf` | UTS Sem. II 2020/2021 (8 Mar 2021, 4 soal) | Full AM ($\mu=0{,}5 \to 0{,}8$) & peningkatan FOM (dB), sistem FDM dua sinyal, FM *dual-tone*, FM *single-tone* & daya pesan | Bank Soal 01 |
| `[Soal] 2022_UTS_EL3016.pdf` | UTS Sem. II 2021/2022 (18 Mar 2022, 4 soal) | Penskalaan FM vs PM, syarat WSS $X(t)=A+\cos(\omega t+\Theta)$, AM *dual-tone* & FOM, FM *single-tone* & FOM | Bank Soal 02 |
| `[Soal] 2025_UTS_EL3016.pdf` | UTS 2024/2025 (4 soal) | Demodulasi koheren DSB-AM + blok diagram, *dual-tone* AM/PM/FM (Carson, kurva universal, FOM), bukti WSS & PSD $X_{\text{AM}}(t)$, autokorelasi & PSD sinyal dua kosinus | Bank Soal 02 |
| `[Soal] LatihanUTS_EL3016.pdf` (`Bundel_Sem6_2018.pdf` hlm. 64–66) | Latihan UTS (6 soal) | Proses WSS $A\cos\omega t + B\sin\omega t$ + filter selisih, SSB USB/LSB & transformasi Hilbert, *quadrature upconverter* $s_{\text{BB}}(t)=p(t)+jq(t)$, FDM, autokorelasi/kroskorelasi pulsa, filter tunda + diferensiator | Bank Soal 02 |
| `[Soal]2025_Kuis1_Siskom.pdf` | Kuis 1 2024/2025 (2 soal) | AM $\mu=0{,}5$ + spektrum + FOM; PM/FM + aturan Carson + kurva universal + FOM FM | Bank Soal 02 |
| `[Soal]2026_Kuis1_Siskom.pdf` | Kuis 1 2025/2026 (31 Mar 2026, 2 soal) | AM $\mu=0{,}2$, uji *overmodulation*, spektrum & *bandwidth*; PM/FM $k_p=2$, $k_f=5\text{ kHz/V}$, klasifikasi NBFM/WBFM & Carson | Bank Soal 02 |

---

## 4. Catatan Audit Sumber Kritis UTS
1. **Kesamaan Arsip dengan `Bundel_Sem6_2018.pdf`**: Berkas `[Soal] 2016`, `[Soal] 2017`, `[Soal] 2018`, dan `[Soal] LatihanUTS` masing-masing identik dengan `Bundel_Sem6_2018.pdf` hlm. 56, 57, 61–63, dan 64–66. Seluruh solusi mahasiswa pada `Bundel_Sem6_2018.pdf` hlm. 58–60 telah diaudit dan dikoreksi secara matematis (antara lain: integral akumulasi FM untuk $t>3$ yang bernilai $1-e^{-4}$ dan bukan nol, deviasi frekuensi maksimum PM $\Delta f = 0{,}8\pi\text{ Hz}$ dan bukan $8\pi\text{ Hz}$, serta faktor $1/2$ daya pembawa DSB-SC dan relasi $B_T = 2W = 5\text{ kHz}$ pada Soal 3).
2. **Anomali Teks vs Gambar UTS 2021 Soal 2**: Teks soal menulis batas pita `500 rad/sec`, tetapi gambar spektrum resmi menunjukkan batas `[-5000, 5000] rad/s` yang konsisten dengan frekuensi osilator `10000 rad/s` dan `20000 rad/s`.
3. **Kurva Universal Terpotong & Konvensi $k_a$ pada UTS 2025 Soal 2**: Pindaian kurva universal di hlm. 2 UTS 2025 memotong label sumbu horizontal $\beta$; pembacaan eksak diverifikasi memakai Kurva Universal Haykin Ed. 4 Fig. 2.26 (utuh di Kuis 1 2025 & buku teks Haykin PDF hlm. 140). Selain itu, butir 2a tidak menyatakan nilai $k_a$ secara eksplisit sehingga pembahasan menyajikan bentuk simbolik $k_a$ beserta evaluasi baku konvensi $[A_c + m(t)]\cos\omega_c t$ ($k_a = 1/A_c = 0{,}05\text{ V}^{-1}$, $\mu = 0{,}6$).
