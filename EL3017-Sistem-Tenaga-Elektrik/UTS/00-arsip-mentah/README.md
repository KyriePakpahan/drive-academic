# Arsip Mentah UTS EL3017 Sistem Tenaga Elektrik

Direktori ini mendokumentasikan inventaris lengkap berkas sumber resmi lingkup Ujian Tengah Semester (UTS) mata kuliah **EL3017 Sistem Tenaga Elektrik** (silabus SIX 53274, Sekolah Teknik Elektro dan Informatika, Institut Teknologi Bandung) yang diunduh dari repositori kuliah sebelum diolah menjadi modul pembelajaran, rangkuman rumus, dan bank soal terverifikasi.

> **Catatan Hak Cipta dan Batas Repositori:** Seluruh berkas PDF asli (slide kuliah dosen, pindaian soal ujian CBT, dan catatan tutorial berukuran besar) hanya disimpan pada direktori *scratch* lokal (`/tmp/sem6_sources/el3017/`) selama proses penyusunan modul dan ekstraksi gambar referensi beresolusi tinggi ($\ge 300\text{ DPI}$), serta **tidak** dimasukkan ke dalam repositori Git ini.

## Inventaris Berkas Sumber Resmi (Lingkup UTS)

| Nama Berkas | Halaman | Ukuran | Pengampu / Sumber | Cakupan Materi Utama |
| :-- | :-: | :-: | :-- | :-- |
| `4a_Mesin_DC.pdf` | 68 | 2,56 MiB | Dr. Fathin Saifur Rahman, S.T., M.T. | Silabus resmi EL3017 (hlm. 2), konversi energi elektromekanik, Hukum Faraday dan Lorentz, mesin DC linear, komutator vs *slip ring*, konstruksi mesin DC, rangkaian ekivalen generator dan motor DC (penguatan terpisah, *shunt*, seri, kompon), diagram aliran daya, efisiensi, serta metode *starting*. |
| `EL3017_UTS_25.pdf` | 103 | 21,56 MiB | Arsip pindaian CBT (CamScanner) | Memuat dua kumpulan bank soal pilihan ganda 60 nomor. Bagian A (hlm. 1 sampai 58, lengkap dengan kunci jawaban) mencakup dasar sistem tenaga, transmisi tegangan tinggi, sistem per-unit, energi mekanik dan *flywheel*, rangkaian DC/AC, bilangan kompleks fasor, serta daya AC 1-fasa dan 3-fasa (*Wye/Delta*). Bagian B (hlm. 59 sampai 103) mencakup mesin induksi 3-fasa, elektronika daya dan konverter, rangkaian magnetik, transformator, serta mesin DC. |
| `Persiapan_UTS_K02_2026.pdf` | 17 | 6,35 MiB | Tutorial Persiapan UTS K02 2026 | Ikhtisar konstruksi dan prinsip kerja mesin DC (hlm. 2 sampai 11) serta pembahasan dua soal lengkap Latihan Soal UTS 2021/2022: koreksi faktor daya beban 3-fasa (hlm. 12 sampai 13) dan sistem per-unit 2-generator, 2-transformator, saluran transmisi, dan 3-motor sinkron beserta perhitungan jatuh tegangan (hlm. 14 sampai 16). |
| `Rangkuman_Mesin_Sinkron.pdf` | 5 | 5,42 MiB | Catatan Rangkuman (Natanael, 18022032) | Tabel perbandingan terstruktur Mesin Sinkron vs Mesin Induksi (kecepatan sinkron, *slip*, frekuensi rotor, GGL induksi, torka, daya celah udara, rugi tembaga rotor), diagram fasor dan sudut daya $\delta$, operasi *stand-alone*, *synchronous condenser*, kendali frekuensi (*governor*), AVR, serta regulasi tegangan (*voltage regulation*). |
| `Tutorial_Mesin_DC.pdf` | 4 | 8,64 MiB | Catatan Tutorial Mahasiswa | Prinsip komutasi AC vs DC, Hukum Faraday dan Hukum Lorentz, persamaan KVL motor dan generator DC, relasi daya konversi $E_a I_a = T_{\text{ind}}\omega$, serta pembahasan soal latihan dari Chapman Edisi ke-4 (Soal 8.1). |

## Pemetaan Silabus Resmi SIX 53274 (Bagian UTS, Pekan 1 sampai 7)

Mengacu pada silabus resmi EL3017 (tercatat pada `4a_Mesin_DC.pdf`, hlm. 2) dan cakupan soal pada `EL3017_UTS_25.pdf` serta `Persiapan_UTS_K02_2026.pdf`, materi UTS terbagi menjadi enam pokok bahasan utama:

1. **Dasar Sistem Tenaga Elektrik, Sistem 3-Fasa, dan Sistem Per-Unit**: arsitektur pembangkitan, transmisi, dan distribusi; alasan dominasi sistem AC 3-fasa $50/60\text{ Hz}$ dan transmisi tegangan tinggi; daya aktif ($P$), reaktif ($Q$), dan semu ($S$); hubungan *Wye* dan *Delta*; koreksi faktor daya; konversi basis sistem per-unit; serta diagram impedansi dan *single-line diagram* (SLD).
2. **Rangkaian Magnetik dan Transformator**: Hukum Ampere dan Hukum Faraday, reluktansi inti magnetik, laminasi inti dan arus *eddy*, transformator ideal dan nonideal 1-fasa serta 3-fasa, uji rangkaian terbuka (*open-circuit test*) dan hubung singkat (*short-circuit test*), rujukan rangkaian ekivalen ke sisi primer atau sekunder, serta syarat operasi paralel transformator 3-fasa.
3. **Karakteristik Saluran Transmisi dan Kabel**: parameter resistansi ($R$), induktansi ($L$), dan kapasitansi ($C$) saluran, pemodelan rangkaian ekivalen saluran, serta perhitungan jatuh tegangan dan rugi-rugi transmisi.
4. **Konversi Energi Elektromekanik dan Mesin DC**: GGL induksi dan torka elektromagnetik, prinsip komutasi mekanik, klasifikasi penguatan (terpisah, *shunt*, seri, kompon panjang dan pendek), karakteristik kecepatan-torka, aliran daya dan efisiensi, serta *starting* motor DC.
5. **Mesin Induksi 3-Fasa**: medan putar stator, kecepatan sinkron dan *slip*, rangkaian ekivalen per fasa, uji tanpa beban (*no-load test*) dan rotor tertahan (*blocked-rotor test*), aliran daya dan efisiensi, karakteristik torka-kecepatan, serta metode *starting* dan pengendalian kecepatan dengan *Variable Frequency Drive* (VFD).
6. **Mesin Sinkron AC**: pemodelan generator dan motor sinkron, diagram fasor pada kondisi *under-excited* dan *over-excited*, kurva V dan *synchronous condenser*, sudut daya dan batas daya maksimum, operasi *stand-alone* vs *infinite bus*, kendali *governor* dan *Automatic Voltage Regulator* (AVR), serta proses sinkronisasi paralel pembangkit.

## Pustaka dan Buku Teks Acuan

1. S. J. Chapman, *Electric Machinery Fundamentals*, Edisi ke-4 dan ke-5, McGraw-Hill.
2. T. Wildi, *Electrical Machines, Drives, and Power Systems*, Edisi ke-6, Prentice Hall.
3. H. Saadat, *Power System Analysis*, Edisi ke-3, PSA Publishing / McGraw-Hill.
4. J. D. Glover, T. J. Overbye, dan M. S. Sarma, *Power System Analysis and Design*, Edisi ke-6, Cengage Learning.
5. G. G. Karady dan K. Holbert, *Lecture Notes: EEE 360 Energy Conversion and Transport*, Arizona State University (dirujuk pada slide `4a_Mesin_DC.pdf`).
