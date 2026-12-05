# Arsip Sumber Mentah: UAS EL3016 Sistem Komunikasi (STEI ITB)

Folder ini menyimpan inventaris referensi sumber mentah resmi yang digunakan untuk menyusun seluruh dokumen materi, bank soal, ringkasan, dan simulasi prediksi UAS **EL3016 Sistem Komunikasi** STEI ITB. Berkas biner besar (PDF buku teks, slide kuliah, dan pindaian soal asli) tidak dikomit ke repositori Git agar repositori tetap ringan dan menghormati hak cipta; salinan kerja lokal diunduh ke `/tmp/sem6_sources/el3016/`.

---

## 1. Buku Teks Acuan Utama
| Sumber | Penulis / Penerbit | Cakupan UAS |
| :--- | :--- | :--- |
| *A First Course in Digital Communications* (2009) | Ha H. Nguyen & Ed Shwedyk (Cambridge University Press) | Bab 3 (Variabel Acak Gaussian & Fungsi $Q$), Bab 4 (Sampling & Kuantisasi PCM), Bab 5 (Representasi Ruang Sinyal, Gram–Schmidt, Penerima Optimum *Correlator* & *Matched Filter*, Probabilitas Error), Bab 7 (Modulasi *Passband* Biner BASK/BPSK/BFSK Koheren & Nonkoheren), Bab 8 (Teknik Pensinyalan $M$-ary: QPSK, $M$-PSK, $M$-QAM, $M$-FSK) |
| *Digital Communications: Fundamentals and Applications*, 2nd Edition (2001) | Bernard Sklar (Prentice Hall) | Bab 2 (*Formatting*, PCM, *Line Coding* NRZ/RZ/AMI/Manchester & PSD), Bab 3 (Demodulasi & Deteksi *Baseband*, *Matched Filter*, Kurva BER, ISI & *Eye Pattern*), Bab 4 (Modulasi & Deteksi *Bandpass* Biner serta $M$-ary) |
| *Communication Systems*, 4th Edition (2001) | Simon Haykin (John Wiley & Sons) | Bab 4 (Transmisi Pulsa *Baseband* & *Matched Filter*), Bab 5 (Analisis Ruang Sinyal & Deteksi ML), Bab 6 (Transmisi Digital *Passband*) |
| *Schaum's Outline of Analog and Digital Communications* | Hwei P. Hsu (McGraw-Hill) | Bab 5 (Transmisi Digital Sinyal Analog / PCM) dan Bab 9 (Deteksi Optimum & Uji Hipotesis) |

---

## 2. Slide Kuliah Resmi EL3016 ITB & Tabel Acuan (Cakupan UAS)
| Berkas Sumber | Halaman | Topik Utama | Pemetaan Modul UAS |
| :--- | :---: | :--- | :--- |
| `Kuliah 3d Siskom Gaussian Distribution & BER.pdf` | 19 | Distribusi Gaussian, fungsi $Q(z)$, $\operatorname{erfc}(x)$, dan pengantar BER | Modul 01 |
| `Kuliah 3e Siskom Detector Treshold.pdf` | 7 | Deteksi ambang biner, kriteria MAP, ML, dan *Likelihood Ratio Test* (LRT) | Modul 01 |
| `Kuliah 4c2 Variance of Gaussian Noise.pdf` | 1 | Penurunan variansi komponen *noise* Gaussian $\sigma^2 = N_0/2$ pada basis ortonormal | Modul 01 & Modul 03 |
| `Qz Table.pdf` | 1 | Grafik vektor resmi fungsi $Q(z)$ untuk rentang $10^0$ hingga $10^{-10}$ ($z \in [0, 7]$) | Modul 01 & Ringkasan |
| `Kuliah 4a Siskom Signal Space.pdf` | 1 | Pengantar representasi ruang sinyal | Modul 02 |
| `Kuliah 4b Siskom Signal Space.pdf` | 2 | Prosedur ortogonalisasi Gram–Schmidt & koordinat vektor sinyal | Modul 02 |
| `Kuliah 4c Siskom Signal Space Examples.pdf` | 2 | Contoh-contoh konstruksi basis ortonormal & diagram konstelasi | Modul 02 |
| `Kuliah 4d Baseband Receiver.pdf` | 17 | Struktur penerima *baseband*, *correlator*, dan *matched filter* | Modul 03 |
| `Kuliah 4e Optimum Receiver dist.pdf` | 34 | Penerima optimum biner pada kanal AWGN, batas keputusan, & rotasi sumbu 1 *matched filter* | Modul 03 |
| `Kuliah 6d Receiver Performance.pdf` | 4 | Kinerja detektor & jarak Euclidean antarsinyal | Modul 03 |
| `Kuliah 6e BER function.pdf` | 2 | Rumus umum probabilitas error biner $P_B = \operatorname{Q}((a_1 - a_0)/(2\sigma_0))$ | Modul 03 |
| `Kuliah 5a Formatting and Line Coding.pdf` | 74 | *Formatting*, sampling, kuantisasi PCM ($\mu$-law/A-law), *line coding* & atribut spektral | Modul 04 |
| `Kuliah 5d Baseband BER.pdf` | 9 | Diagram konstelasi & analisis BER sistem *baseband* biner | Modul 04 |
| `Kuliah 6a Bandpass Signals.pdf` | 3 | Pengantar sinyal *bandpass* digital | Modul 05 |
| `Kuliah 6b Bandpass Modulation.pdf` | 50 | Modulasi digital BASK, BPSK, BFSK & skema demodulasi koheren/nonkoheren | Modul 05 |
| `Kuliah 6c Bandpass Modulation cont dist.pdf` | 29 | Analisis ruang sinyal & demodulasi *passband* digital lanjutan | Modul 05 |
| `Kuliah 6c2 Bandpass BER.pdf` | 10 | Perbandingan kurva BER *baseband* dan *bandpass* | Modul 05 |
| `Kuliah 6f Mary Modulation dist.pdf` | 43 | Teknik pensinyalan $M$-ary (QPSK, $M$-PSK, $M$-QAM, $M$-FSK) | Modul 05 |

---

## 3. Arsip Soal UAS & Kuis 2 EL3016 ITB
| Berkas Sumber | Jenis & Periode | Cakupan Soal | Pemetaan Bank Soal |
| :--- | :--- | :--- | :--- |
| `[Soal]2021_UAS_EL3016.pdf` | UAS Sem. II 2020/2021 (27 Mei 2021, 6 soal) | Gram–Schmidt 4 sinyal pulsa ($T/3, 2T/3, T$), rotasi sumbu 1 *matched filter* (pulsa $0..0{,}5T_b$ vs $0{,}5T_b..T_b$), BPSK $E_b/N_0 = 6{,}8\text{ dB}$, autokorelasi & PSD dua kosinus, *signal-space* & penerima optimum pulsa $3/4 T_b$, laju bit maksimum $P_e \le 10^{-6}$ & optimasi antipodal | Bank Soal 01 |
| `EL3016_UAS_24.pdf` (identik SHA256 dengan `[Soal]2025_UAS_EL3016.pdf`) | UAS 2023/2024 (foto layar `UAS EL3016 2024.pdf`, 4 soal) | Soal 1–2: sinyal *passband* $m(t)\cos(2\pi f_c t)$ (bit 1 NRZ $+V$, bit 0 half-RZ $-V$), Gram–Schmidt, $E_0, E_1, E_b$, $P_e$; Soal 3: pulsa *baseband* ortogonal $0{,}5T_b$; Soal 4: rekonstruksi dari ruang sinyal $(V\sqrt{T_b},0)$ dan $(0,V\sqrt{T_b})$, 1 *matched filter*, $r_{b,\max}$ | Bank Soal 01 |
| `[Soal]2026_Kuis2_Siskom.jpg` | Kuis 2 2025/2026 (19 Mei 2026, 1 soal 4 butir) | Gelombang *baseband* bit `0` ($+V$ penuh $T_b$) & bit `1` ($+V$ pada $[0,T_b/2]$, $-V$ pada $[T_b/2,T_b]$): Gram–Schmidt, ruang sinyal & daerah keputusan, penerima optimum 1 *matched filter* & respons impuls | Bank Soal 01 |
| `[Soal]2026_UAS_EL3016.pdf` | UAS 2025/2026 (3 soal lengkap) | Nomor 1: ruang sinyal $(V\sqrt{T_b},0)$ & $(0,V\sqrt{T_b})$, 1 *matched filter*, $r_{b,\max}$ ($P_e \le 10^{-3}$); Nomor 2: *passband* NRZ/half-RZ Gram–Schmidt, $E_1, E_2, E_b$, $P_e$; Nomor 3: perbandingan OOK vs antipodal (BPSK), konstelasi, $P_e$, $E_{b,\min}$ untuk $P_e \le 10^{-5}$, efisiensi daya | Bank Soal 02 |
| Studi Kasus Acuan Nguyen & Shwedyk / Sklar 2e | Bab 5, 7, & 8 Nguyen; Bab 2–4 Sklar | Studi kasus lanjutan *line coding* & PSD, deteksi MAP tak sama peluang, QPSK/16-QAM/8-PSK, dan BFSK nonkoheren | Bank Soal 02 |

---

## 4. Catatan Audit Sumber Kritis UAS
1. **Duplikasi Eksak `EL3016_UAS_24.pdf` dan `[Soal]2025_UAS_EL3016.pdf`**: Verifikasi hash SHA256 memastikan kedua berkas 100% identik (`6edb0cd58adb126fb7c03428029fc6d1ba31439c12690573eb44794b2b501c16`), berupa foto layar dokumen `UAS EL3016 2024.pdf`. Dengan demikian, soal-soal uniknya tidak diduplikasi antar bank soal.
2. **Anomali Glif Font & Typo pada `[Soal]2026_UAS_EL3016.pdf`**:
   - Peta Unicode glif huruf `y` hilang pada berkas PDF ketik ulang sehingga ekstraksi teks otomatis menghilangkan huruf `y`; seluruh naskah soal telah diverifikasi secara visual dari citra halaman PDF.
   - Pada **Nomor 1 (Figure 1)**, label `$\phi_1 = \phi_2$` di samping garis putus-putus penghubung $s_1$ dan $s_2$ adalah kesalahan ketik ulang; merujuk foto asli `UAS EL3016 2024.pdf` (Figure 3a), segmen tersebut menyatakan jarak Euclidean $d_{21}$, sedangkan batas keputusan optimum adalah garis lurus $y_1 = y_2$ yang melalui titik asal.
   - Pada **Nomor 2e**, penulisan $r_b = 10^{-10}$ dengan $N_0 = 10^{-10}\text{ W/Hz}$ dan $V = 2\text{ V}$ merupakan salah ketik satuan/tanda pangkat untuk **$T_b = 10^{-10}\text{ s}$** (atau **$r_b = 10^{10}\text{ bps}$**); jika dibaca harfiah $r_b = 10^{-10}\text{ bps}$ maka $T_b = 10^{10}\text{ s}$ sehingga $P_e \approx 0$, sedangkan dengan $T_b = 10^{-10}\text{ s}$ diperoleh $P_e = \operatorname{Q}(\sqrt{2{,}5}) \approx 0{,}05692$. Pembahasan Bank Soal 02 menyajikan kedua evaluasi secara transparan.
