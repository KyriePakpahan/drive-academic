# EL3012 Sistem Mikroprosesor

Paket terstruktur untuk persiapan **Ujian Akhir Semester (UAS) EL3012 Sistem Mikroprosesor**, Teknik Elektro ITB, berbasis arsitektur **ESP32 (LOLIN32 Lite)** dan perbandingan terukur terhadap **ATmega328**. Seluruh **11 dokumen (199 halaman, 76.337 kata, 130 gambar vektor TikZ/CircuiTikZ, 94 figur sumber resmi/referensi, 6 grafik vektor PGFPlots)** disusun dalam LaTeX native mengikuti silabus kisi-kisi resmi UAS EL3012 serta arsip ujian tahun 2016 sampai 2025.

**Ciri Edisi LaTeX:**
- Satu rantai alat: LaTeX (`tectonic`, keluarga huruf berbasis `TeX Gyre` & font monospace kode, `babel`, `microtype`, `tikz`, `circuitikz`, `pgfplots`, `tcolorbox`, `graphicx`), memadukan skema solusi `CircuiTikZ`/`TikZ` dan grafik `PGFPlots` buatan sendiri dengan **72 aset figur sumber resmi** (*datasheet* Espressif, Kolban, Valvano, Barry FreeRTOS, slide kuliah EL3012 ITB, serta potongan naskah asli UAS 2016--2025) di `latex-src/figures/`.
- Bahasa Indonesia akademik (EYD V) sesuai diksi kuliah Teknik Elektro ITB (memakai istilah standar *filter*, *sampel*, *noise*, *antarmuka*, *variabel*, *flag*, *protocol stack*, *current sink*, *body diode*, *priority inversion/inheritance*, tanpa kalimat retoris penuntun, tanpa tanda seru naratif, dan tanpa karakter *em-dash*).
- Verifikasi programatik penuh atas perhitungan pembagi tegangan, driver transistor BJT/MOSFET, penjadwalan *Rate Monotonic* (RMS) & RTA, bus I2C/SPI/UART/RS-485, anggaran daya LoRa/ESP32, serta filter digital LTI melalui empat skrip uji di `latex-src/tools/` (`verify_el3012_m00_m02.py`, `verify_el3012_m01.py`, `verify_el3012_m03_m05.py`, dan `verify_el3012_exams.py`).
- **Bank Soal 01**, **Bank Soal 02**, **Bank Soal 03**, dan **Simulasi UAS** dipisah ketat menjadi **Bagian I (Naskah Soal Bersih)** dan **Bagian II (Pembahasan Mandiri)**: tiap penyelesaian berdiri sendiri tanpa merujuk modul materi maupun soal lain, dilengkapi kotak audit naskah asli (`Pertanyaaan`/`DDC` pada UAS 2022, `a2.x(k-2)` serta pin `13` tercetak `GPIO0`/`SPIO` pada UAS 2024, dan tajuk `E-3012`, kotak `"Output Input analog"`, serta kalimat `"Lampu pertama"` ganda pada UAS 2025).
- ***Cheat Sheet* & Ringkasan Lengkap** (`5` halaman A4, tata letak dua kolom seimbang `multicols*`): memetakan blok fungsional SoC ESP32, seluruh 26 pin header ESP32 LOLIN32 Lite & batas DC, template Op-Amp $\pm 10\text{ V} \leftrightarrow 0\text{--}3{,}3\text{ V}$, driver NPN/relay/7-segmen/H-Bridge & pengubah level `BSS138`, matriks & rumus serial kabel/nirkabel beserta diagram pewaktuan UART/I2C/RS-485/BLE GATT, tiga template diagram alir arsitektur perangkat lunak (*Superloop*, *Timer ISR*, *FreeRTOS*) & transisi/sinkronisasi FreeRTOS, resep RMS + RTA, resep LTI Bilinear ke C-ISR & *rotary encoder*, dan **10 Jebakan Klasik UAS EL3012**.

---

## Peta Urutan Belajar (*Study Roadmap*)

### Tahap 1: Materi Inti Sesuai Silabus (`01-materi-uas/`)

| Urutan | Cakupan Silabus (ESP32 & ATmega328) | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| 0 | Fondasi Sistem ESP32: MPU/SBC/MCU, Peta Memori, Pinout LOLIN32 Lite, Driver IO Digital, ADC/DAC, Pengondisian Sinyal, Interupsi, & Timer | 28 hal · 10.752 kata · 16 vektor · 15 sumber · 1 plot | [Modul 00](01-materi-uas/Modul-00_Fondasi-Sistem-ESP32_Antarmuka-GPIO-ADC-DAC_Interupsi-dan-Timer.pdf) |
| 1 | Komunikasi Data Serial: UART Asinkron (`LSB-first` & RS-232), I2C (Resistor *Pull-Up* & Pengubah Level `BSS138`), SPI Cepat, & RS-485 Jarak Jauh ($1\text{ km}$) | 28 hal · 12.480 kata · 13 vektor · 17 sumber · 1 plot | [Modul 01](01-materi-uas/Modul-01_Komunikasi-Data-Serial_UART-I2C-SPI-dan-RS485.pdf) |
| 2 | Komunikasi Nirkabel & IoT: Bluetooth/BLE GATT, Wi-Fi `WIFI_STA`/`WIFI_AP`, Server Web HTTP (`GET` vs `POST` `ESPAsyncWebServer`), & LoRa Sub-GHz $1\text{ km}$ | 16 hal · 6.245 kata · 9 vektor · 5 sumber · 1 plot | [Modul 02](01-materi-uas/Modul-02_Komunikasi-Nirkabel-dan-IoT_Bluetooth-WiFi-dan-HTTP.pdf) |
| 3 | *Real-Time Operating System* (RTOS): Arsitektur Dual-Core FreeRTOS, `Task`/`Queue`/`Mutex` (*Priority Inheritance*), `vTaskDelayUntil`, serta Penjadwalan *Rate Monotonic* (RMS) & RTA | 20 hal · 6.666 kata · 5 vektor · 9 sumber · 1 plot | [Modul 03](01-materi-uas/Modul-03_Real-Time-Operating-System_FreeRTOS-Multithreading-dan-Penjadwalan-RMS.pdf) |
| 4 | Arsitektur Perangkat Lunak & Konfigurasi: *Superloop* GCD, Interupsi `IRAM_ATTR`, *Multi-Thread* RTOS, *Extended FSM* Berwaktu, & Persistensi Non-Volatil EEPROM/NVS | 14 hal · 5.517 kata · 6 vektor · 5 sumber · 0 plot | [Modul 04](01-materi-uas/Modul-04_Arsitektur-Perangkat-Lunak_Superloop-Interupsi-RTOS_FSM-dan-Konfigurasi-NVS.pdf) |
| 5 | Sintesis Aplikasi Terpadu: Penghitung Pulsa 3 Metode (*Polling*/IRQ/`PCNT`), Pengendali Motor DC + *Rotary Encoder* + PID, & Filter Digital LTI (*Prewarping* Bilinear ke C-ISR) | 18 hal · 6.312 kata · 11 vektor · 6 sumber · 2 plot | [Modul 05](01-materi-uas/Modul-05_Sintesis-Aplikasi-Terpadu_Penghitung-Pulsa_Filter-Digital-LTI_FSM-dan-IoT.pdf) |

### Tahap 2: Bank Soal Resmi & Studi Kasus Kisi-Kisi (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan Paket Ujian & Studi Kasus | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---:|:---|:---:|:---:|
| **Bank Soal 01** | Arsip UAS 2016, 2017, & 2018 (ATmega328 28-pin): tombol/LED *polling* vs interupsi, RS-232 MAX232 & serial $1200\text{ bps}$ dua ATmega328, kendali posisi/kecepatan motor DC + 7-segmen, filter audio PSD $44{,}1/48\text{ kHz}$, audit `"Dinginkan"`, serta referensi register `PORTxn`/`DDxn` | 18 hal · 7.139 kata · 15 vektor · 6 sumber · 0 plot | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_UAS-EL3012_2016-2018.pdf) |
| **Bank Soal 02** | Arsip UAS 2022 & 2023 (`Closed Book`): IO register murni `PORTC`/`DDRC`, motor PWM/H-Bridge, pengondisi PSD $\pm 0{,}5\text{ V} \to 0\text{--}2{,}5\text{ V} \to \pm 1\text{ V}$, penghitung frekuensi 4-digit 7-segmen CA ($R_s/R_b$), PID EEPROM, serta penjadwalan RMS $U=91{,}67\%$ + RTA $[0,20\text{ s}]$ | 19 hal · 6.471 kata · 15 vektor · 7 sumber · 0 plot | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_UAS-EL3012_2022-2023.pdf) |
| **Bank Soal 03** | Arsip UAS 2024 & 2025 + 5 Studi Kasus Kisi-Kisi (`K1--K5`): filter FIR $\pm 10\text{ V}$ pada ESP32 LOLIN32 Lite, serial `'A'` LSB-first, pengendali motor + *encoder* CW/CCW, LED periodik $3\text{ s}/5\text{ s}$, tautan RS-485 vs LoRa $1\text{ km}$, daya ULP, `BSS138` $400\text{ kHz}$, HTTP `POST`/NVS/`ADC1`, & FSM | 21 hal · 7.657 kata · 24 vektor · 6 sumber · 0 plot | [Bank Soal 03](02-bank-soal-dan-pembahasan/Bank-Soal-03_UAS-EL3012_2024-2025_dan_Studi-Kasus-Kisi-Kisi.pdf) |

### Tahap 3: *Cheat Sheet* & Simulasi Tutup Buku (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus Utama | Hal. · Kata · Vektor · Sumber · Plot | PDF |
|:---|:---|:---:|:---:|
| ***Cheat Sheet* & Ringkasan UAS** | Blok SoC ESP32, peta 26 pin LOLIN32 Lite & batas DC, template Op-Amp $\pm 10\text{ V} \leftrightarrow 0\text{--}3{,}3\text{ V}$, driver relay/H-Bridge & `BSS138`, matriks & pewaktuan UART/I2C/SPI/RS-485/BLE, 3 diagram alir arsitektur SW & FreeRTOS, resep RMS + RTA, resep LTI Bilinear ke C-ISR, dan 10 Jebakan Klasik | 5 hal · 2.546 kata · 4 vektor · 12 sumber · 0 plot | [*Cheat Sheet*](03-latihan-dan-ringkasan/Ringkasan-Lengkap_dan_Cheat-Sheet-Strategi-UAS_EL3012.pdf) |
| **Simulasi Prediksi UAS 2026/2027** | 5 soal integratif mode ujian tutup buku 120 menit (FIR orde-3 $\pm 10\text{ V}$ ESP32, FreeRTOS RMS $U=75\%$ + RTA, multi-protokol I2C/VSPI/RS-485 LOLIN32 Lite, kendali motor $500\text{ PPR}$ + NVS, & gerbang parkir IoT $10\text{ V}$/relay/`PCNT`/FSM) beserta kunci terverifikasi dan rubrik 100 poin | 12 hal · 4.552 kata · 12 vektor · 6 sumber · 0 plot | [Simulasi UAS](03-latihan-dan-ringkasan/Simulasi-Prediksi-UAS_EL3012_2026-2027.pdf) |

---

## Sumber LaTeX & Verifikasi (`latex-src/`)

Seluruh kode sumber `.tex`, paket gaya bersama (`common/el3012-esp32.sty`, `common/el3012-circuits.sty`, `common/el3012-summary.sty`), penguji gaya/EYD V/independensi/log (`build_and_lint.py`), serta keempat skrip verifikasi matematis (`tools/verify_el3012_m00_m02.py`, `tools/verify_el3012_m01.py`, `tools/verify_el3012_m03_m05.py`, dan `tools/verify_el3012_exams.py`) tersimpan di [`latex-src/`](latex-src/). Untuk memeriksa seluruh perhitungan dan membangun ulang ke-11 PDF secara ketat:

```bash
cd latex-src
python3 tools/verify_el3012_m00_m02.py
python3 tools/verify_el3012_m01.py
python3 tools/verify_el3012_m03_m05.py
python3 tools/verify_el3012_exams.py
make all   # atau: python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Berkas resmi kisi-kisi UAS dan naskah ujian asli tahun `2016--2025` (`EL3012_UAS_2016.pdf` sampai `EL3012_UAS_2025.pdf`) serta catatan batas repositori tercantum pada [`00-arsip-mentah/`](00-arsip-mentah/README.md).
