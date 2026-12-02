# EL3009 Elektronika II · Paket Persiapan UAS (ITB · Edisi v8, LaTeX Gaya Buku Sedra)

Repositori terstruktur untuk persiapan **Ujian Akhir Semester (Ujian 2) EL3009 Elektronika II**, Teknik Elektro ITB. Seluruh **12 dokumen (240 halaman, 120.263 kata, 250 skematik vektor CircuiTikZ, 36 grafik vektor pgfplots)** disusun dengan LaTeX native dan difokuskan pada 5 topik kisi-kisi pekan 9 sampai 15: *DC-DC Converter*, *Building Block IC*, *Differential Amplifier*, *Multistage Amplifier*, dan *Operational Amplifier* CMOS. Acuan utama adalah **Adel S. Sedra & Kenneth C. Smith, *Microelectronic Circuits* Ed. 7/8**, dengan **Daniel W. Hart (*Power Electronics*)** untuk Topik 1.

**Ciri Edisi v8:**
- Satu rantai alat: LaTeX (`pdflatex`, `newtx` 10,5 pt, `babel-indonesian`, `microtype`, `circuitikz`, `pgfplots`, `tcolorbox`), menghasilkan PDF vektor penuh rata kiri-kanan dengan indentasi dan spasi seragam.
- Bahasa Indonesia akademik (EYD V) bergaya paragraf buku Sedra, tanpa slogan gaya tutor, tanpa tanda seru naratif, dan tanpa *em-dash*.
- Penurunan eksak tanpa celah (*zero-gap derivations*): setiap langkah KCL/KVL, model sinyal kecil, syarat keberlakuan kuantitatif, serta verifikasi numerik `tools/verify_math_v8.py` diselaraskan di seluruh modul.
- Bank soal dan simulasi dipisah menjadi **Bagian I** (lembar soal bersih) dan **Bagian II** (pembahasan mandiri dengan rangkaian DC dan sinyal kecil bertahap).
- *Cheat Sheet* tepat 3 halaman (Bagian A = 2 halaman A4 bolak-balik, Bagian B = halaman 3).

---

## Tahap 1: Materi (`01-materi-uas/`)

| Urutan | Cakupan | Hal. / Kata | PDF |
|:---:|:---|:---:|:---:|
| 0 | Prasyarat: model MOSFET, sumber uji $(v_x, i_x)$, hukum konverter daya | 20 · 11.150 | [Modul 00](01-materi-uas/Modul-00_Prasyarat-Fondasi_Model-MOSFET-dan-Konverter-Daya.pdf) |
| 1 | Topik 1 · DC-DC Converter (*buck*, *boost*, *buck-boost*, non-ideal, DCM) | 25 · 12.357 | [Modul 01](01-materi-uas/Modul-01_Topik-1_DC-DC-Converter_Buck-Boost-dan-Buck-Boost.pdf) |
| 2 | Topik 2 · Building Block IC (*current mirror*, *steering*, *cascode*) | 19 · 9.978 | [Modul 02](01-materi-uas/Modul-02_Topik-2_Building-Block-IC_Current-Mirror-Steering-dan-Cascode.pdf) |
| 3 | Topik 3 · Differential Amplifier (beban resistor dan aktif) | 27 · 14.452 | [Modul 03](01-materi-uas/Modul-03_Topik-3_Differential-Amplifier_Beban-Resistor-dan-Aktif.pdf) |
| 4 | Topik 4 · Multistage Amplifier (Sedra 1.5.2, 8.7, 9.6) | 23 · 11.198 | [Modul 04](01-materi-uas/Modul-04_Topik-4_Multistage-Amplifier_Interstage-Loading-dan-Kompensasi.pdf) |
| 5 | Topik 5 · Op-Amp CMOS (*two-stage*, Miller 13.1.5, *folded cascode*) | 22 · 12.144 | [Modul 05](01-materi-uas/Modul-05_Topik-5_Operational-Amplifier-CMOS_Two-Stage-dan-Folded-Cascode.pdf) |

## Tahap 2: Bank Soal (`02-bank-soal-dan-pembahasan/`)

| Bundel | Cakupan | Hal. / Kata | PDF |
|:---:|:---|:---:|:---:|
| 01 | UAS 2024 dan Ujian 2 2025 | 19 · 8.387 | [Bank Soal 01](02-bank-soal-dan-pembahasan/Bank-Soal-01_UAS-EL3009_2024-dan-2025_Fokus-Kisi-Kisi.pdf) |
| 02 | UAS 2021, UTS 2022, HME 2022 *buck-boost* | 15 · 7.152 | [Bank Soal 02](02-bank-soal-dan-pembahasan/Bank-Soal-02_Arsip-Kisi-Kisi_UAS-2021_UTS-2022_dan_HME-Buck-Boost.pdf) |
| 03 | Kurasi PR pekan 9 sampai 15 dan Kuis 4 | 28 · 12.436 | [Bank Soal 03](02-bank-soal-dan-pembahasan/Bank-Soal-03_Kurasi-PR-Pekan-9-15_dan_Kuis-4-EL3009.pdf) |
| 04 | Bundel Elektroteknik 2018 (5 topik) | 23 · 10.390 | [Bank Soal 04](02-bank-soal-dan-pembahasan/Bank-Soal-04_Bundel-Elektroteknik-2018_Fokus-5-Topik-UAS.pdf) |

## Tahap 3: Ringkasan dan Latihan (`03-latihan-dan-ringkasan/`)

| Dokumen | Fokus | Hal. / Kata | PDF |
|:---|:---|:---:|:---:|
| *Cheat Sheet* & Strategi Ujian 2 | Lembar rumus 2 halaman + strategi 150 menit | 3 · 3.406 | [PDF](03-latihan-dan-ringkasan/Cheat-Sheet_dan_Strategi-Ujian-2_EL3009.pdf) |
| Simulasi Prediksi Ujian 2 | 5 soal sintesis 150 menit + pembahasan mandiri | 16 · 7.213 | [PDF](03-latihan-dan-ringkasan/Simulasi-Prediksi-Ujian-2_EL3009_2026-2027.pdf) |

---

## Sumber LaTeX (`latex-src/`)

Seluruh sumber `.tex` dan paket bersama (`common/el3009-sedra.sty`, `el3009-circuits.sty`, `el3009-cheat.sty`) ada di [`latex-src/`](latex-src/). Untuk membangun ulang dan menjalankan pemeriksaan gaya:

```bash
cd latex-src
make all   # atau: python3 build_and_lint.py --all --strict
```

### Arsip Mentah Sumber (`00-arsip-mentah/`)

Berkas sumber asli (kisi-kisi, soal UAS/UTS 2021 sampai 2025, HME 2022, PR 2024 sampai 2026, Kuis 4 2025, dan Bundel Elektroteknik 2018/2019) tersimpan di [`00-arsip-mentah/`](00-arsip-mentah/README.md). Buku teks berhak cipta dan slide kuliah tidak diunggah ke repositori publik ini.
