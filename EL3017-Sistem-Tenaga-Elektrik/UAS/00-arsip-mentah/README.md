# Arsip Mentah UAS EL3017 Sistem Tenaga Elektrik

Direktori ini mendokumentasikan inventaris lengkap berkas sumber resmi lingkup Ujian Akhir Semester (UAS) mata kuliah **EL3017 Sistem Tenaga Elektrik** (silabus SIX 53274, Sekolah Teknik Elektro dan Informatika, Institut Teknologi Bandung) yang diunduh dari repositori kuliah sebelum diolah menjadi modul pembelajaran, rangkuman rumus, dan bank soal terverifikasi.

> **Catatan Hak Cipta dan Batas Repositori:** Seluruh salinan berkas PDF slide kuliah dosen (seri `STE_07` sampai `STE_13`) serta pindaian naskah ujian CBT (`EL3017_UAS_25.pdf`) hanya disimpan pada direktori *scratch* lokal (`/tmp/sem6_sources/el3017/`) selama proses penyusunan modul dan ekstraksi gambar referensi beresolusi tinggi ($\ge 300\text{ DPI}$), serta **tidak** dimasukkan ke dalam repositori Git ini.

## Inventaris Berkas Sumber Resmi (Lingkup UAS)

| Nama Berkas | Halaman | Ukuran | Pengampu / Sumber | Cakupan Materi Utama |
| :-- | :-: | :-: | :-- | :-- |
| `STE_07_Analisis-Aliran-Daya_WM.pdf` | 57 | 1,68 MiB | Dr. Fathin Saifur Rahman, S.T., M.T. | Representasi SLD dan data sistem, klasifikasi bus (*slack/swing*, PV, PQ), kurva kapabilitas generator, penyusunan matriks admitansi bus ($Y_{\text{bus}}$), formulasi persamaan aliran daya nonlinear, metode iterasi Gauss-Seidel, Newton-Raphson polar (matriks Jacobian $J_{11}$ sampai $J_{22}$), contoh numerik 2-bus beserta validasi DIgSILENT PowerFactory, serta metode *Fast Decoupled Power Flow*. |
| `STE_08_Analisis-Hubung-Singkat_WM.pdf` | 38 | 2,51 MiB | Dr. Fathin Saifur Rahman, S.T., M.T. | Jenis gangguan hubung singkat simetris dan tak simetris, transien arus gangguan pada mesin sinkron (reaktansi subtransien $X''_d$, transien $X'_d$, dan sinkron $X_d$), analisis gangguan 3-fasa simetris melalui metode analitik, Teorema Thevenin, superposisi, dan matriks impedansi bus ($Z_{\text{bus}}$), penentuan kapasitas pemutus tenaga (*Circuit Breaker*), serta pengantar komponen simetris (*symmetrical components*). |
| `STE_09_Sistem-Proteksi.pdf` | 41 | 2,53 MiB | Dr. Fathin Saifur Rahman, S.T., M.T. (merujuk SEL, 2013) | Konsekuensi gangguan, kriteria perancangan sistem proteksi (*selectivity, reliability, speed, simplicity, economy*), peralatan primer dan zona proteksi, kode fungsi perangkat standar IEEE C37.2, simbol SLD, karakteristik *Current Transformer* (CT) dan *Voltage Transformer* (VT) menurut IEEE/IEC, proteksi arus lebih seketika (50) dan tunda waktu (51), koordinasi *Coordination Time Interval* (CTI), kurva standar waktu-arus, rele diferensial (87), serta rele jarak (*distance relay* / 21). |
| `STE_10_SCADA_WM.pdf` | 22 | 1,10 MiB | Dr. Fathin Saifur Rahman, S.T., M.T. | Pengantar, sejarah, fungsi utama (*data acquisition, control and alarm, archive, visual information*), dan arsitektur SCADA (MTU, HMI, RTU, PLC, IED), perbandingan SCADA industri vs SCADA sistem tenaga listrik, protokol komunikasi interoperabel (IEC 61850, IEC 60870-5-104, DNP3, Modbus), *time stamping* untuk analisis kronologis pascagangguan, serta penerapan SCADA pada jaringan transmisi PLN. |
| `STE_12_Smart-Grid.pdf` | 27 | 1,88 MiB | Dr. Fathin Saifur Rahman, S.T., M.T. | Perbandingan jaringan listrik konvensional dan *microgrid*, interaksi *grid-connected* vs *islanded*, arsitektur konseptual dan evolusi *Smart Grid* 3.0 (NIST/EPRI), *Advanced Metering Infrastructure* (AMI) dan sensor mutakhir, konsep *Power-Net*, pemanfaatan *Distributed Generation* (DG) untuk resiliensi bencana, serta integrasi kendaraan listrik (*Electric Vehicle*). |
| `STE_13_Spatial-Planning-PV.pdf` | 38 | 3,11 MiB | Dr. Ir. J. Furqani | Transisi energi (*Paris Agreement*), komponen sistem fotovoltaik (modul surya, kurva $I\text{--}V$, STC, inverter, baterai, *Solar Charge Controller*), topologi sistem PV (*off-grid, on-grid, hybrid*), alur perencanaan spasial, potensi iradiasi dan *Sun Peak Hour* (SPH), estimasi *Performance Ratio* (PR), serta studi kasus perhitungan dimensi peralatan PV. |
| `STE_13_Wind-Energy-Assessment.pdf` | 24 | 1,50 MiB | Dr. Fathin Saifur Rahman, S.T., M.T. | Peta potensi angin Indonesia (*Wind Atlas*), *Wind Rose*, persamaan daya angin, *height scaling* kecepatan angin (hukum pangkat dan logaritmik), distribusi probabilitas Weibull, kurva daya turbin angin (*cut-in, rated, cut-out wind speed*), efek *wake* penempatan turbin, serta studi kasus estimasi produksi energi tahunan (*Annual Energy Production*). |
| `EL3017_UAS_25.pdf` | 23 | 5,80 MiB | Ujian Akhir Semester 2025 (Dr. Fathin Saifur Rahman, S.T., M.T.) | Pindaian ekspor CBT/Edunex berisi 29 soal pilihan ganda (Nomor 1 sampai 29) dan 2 soal esai (Nomor 30 dan 31). Distribusi soal mencakup Analisis Aliran Daya (7 PG + Esai 1), Analisis Hubung Singkat (6 PG), Sistem Proteksi (5 PG + Esai 2a), SCADA (4 PG + Esai 2b), Energi Baru Terbarukan (6 PG), serta Kuliah Umum pembangkit siklus gabungan *combined cycle* (1 PG). |

## Pemetaan Silabus Resmi SIX 53274 (Bagian UAS, Pekan 9 sampai 15)

Berdasarkan silabus SIX 53274 EL3017 dan proporsi soal resmi `EL3017_UAS_25.pdf`, materi UAS dipetakan menjadi lima modul inti:

1. **Modul 01: Matriks Jaringan dan Analisis Aliran Daya** (`STE_07`, `EL3017_UAS_25` No. 1 sampai 7 dan Esai 1): pemodelan $Y_{\text{bus}}$, spesifikasi bus (*slack*, PV, PQ) dan dimensi matriks Jacobian, metode Gauss-Seidel, Newton-Raphson polar, *Fast Decoupled*, dan aproksimasi aliran daya DC.
2. **Modul 02: Analisis Hubung Singkat dan Komponen Simetris** (`STE_08`, `EL3017_UAS_25` No. 8 sampai 13): penyebab dan dampak hubung singkat, gangguan 3-fasa simetris berbasis Thevenin dan $Z_{\text{bus}}$, transien mesin sinkron, pemilihan rating *Circuit Breaker*, serta komponen simetris untuk gangguan tak simetris (SLG, LL, DLG).
3. **Modul 03: Sistem Proteksi Tenaga Listrik** (`STE_09`, `EL3017_UAS_25` No. 14 sampai 18 dan Esai 2a): kriteria desain dan zona proteksi, CT/VT, proteksi arus lebih (50/51) dan koordinasi CTI, rele diferensial (87), rele jarak (21), serta perbandingan proteksi arus lebih dan proteksi tegangan lebih petir (*arrester, shield wire, grounding, arcing horn*).
4. **Modul 04: SCADA, Otomasi Gardu Induk, dan Smart Grid** (`STE_10`, `STE_12`, `EL3017_UAS_25` No. 19 sampai 22 dan Esai 2b): arsitektur MTU/HMI/RTU/PLC/IED, fungsi inti SCADA, *time stamping* pascagangguan, interoperabilitas protokol IEC 61850 / IEC 60870-5-104 / DNP3, *microgrid*, dan kerangka *Smart Grid*.
5. **Modul 05: Integrasi Energi Baru Terbarukan (PV, Angin, Mikro/Pikohidro, dan ESS)** (`STE_13_Spatial-Planning-PV`, `STE_13_Wind-Energy-Assessment`, `EL3017_UAS_25` No. 23 sampai 29): perancangan sistem PV dan peran SCC, asesmen energi angin (Weibull, *cut-in/rated/cut-out*), klasifikasi *picohydro* ($< 5\text{ kW}$), peran *Energy Storage System* (ESS), serta efisiensi siklus gabungan (*combined cycle*).

## Pustaka dan Buku Teks Acuan

1. H. Saadat, *Power System Analysis*, Edisi ke-3, PSA Publishing / McGraw-Hill.
2. J. D. Glover, T. J. Overbye, dan M. S. Sarma, *Power System Analysis and Design*, Edisi ke-6, Cengage Learning.
3. J. J. Grainger dan W. D. Stevenson, *Power System Analysis*, McGraw-Hill (acuan tabel spesifikasi bus dan formulasi matriks Jacobian pada `STE_07`).
4. S. J. Chapman, *Electric Machinery Fundamentals*, Edisi ke-4 dan ke-5, McGraw-Hill.
5. T. Wildi, *Electrical Machines, Drives, and Power Systems*, Edisi ke-6, Prentice Hall.
6. Schweitzer Engineering Laboratories (SEL), *Protection Basics*, 2013 (acuan sistem proteksi pada `STE_09`).
7. Schneider Electric, *Basics of SCADA*; KTH, *SCADA and Central Applications: An Introduction*; serta materi kuliah tamu Tatas Aji (2022) pada `STE_10`.
8. NIST *Framework and Roadmap for Smart Grid Interoperability Standards* dan EPRI *Smart Grid Roadmap* (acuan pada `STE_12`).
