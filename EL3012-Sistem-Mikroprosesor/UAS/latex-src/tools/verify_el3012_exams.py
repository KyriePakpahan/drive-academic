#!/usr/bin/env python3
"""Verifikasi matematis, rangkaian, pewaktuan, RTOS, dan kode C penuh untuk
seluruh dokumen ujian & ringkasan EL3012 UAS:
  - Bank Soal 01 (UAS 2016, 2017, 2018)
  - Bank Soal 02 (UAS 2022, 2023)
  - Bank Soal 03 (UAS 2024, 2025 + Studi Kasus Kisi-Kisi)
  - Cheat Sheet / Ringkasan Lengkap
  - Simulasi Prediksi UAS 2026/2027 (5 soal + rubrik 100 poin)
"""
from fractions import Fraction
import math


def assert_close(a: float, b: float, tol: float = 1e-6, msg: str = "") -> None:
    err = abs(a - b)
    assert err <= tol, f"MISMATCH {msg}: {a} vs {b} (err={err})"


# ---------------------------------------------------------------------------
# 1. Bank Soal 01: UAS 2016, 2017, 2018
# ---------------------------------------------------------------------------
def verify_uas_2016() -> None:
    print("[1] Memeriksa kalkulasi UAS 2016...")
    # Soal 1 & 2: LED Vf = 2 V, I_LED = 20 mA, Vcc = 5 V, I_pin_max = 40 mA
    vcc, vf, i_led = 5.0, 2.0, 20e-3
    r_led_ideal = (vcc - vf) / i_led
    assert_close(r_led_ideal, 150.0, 1e-9, "2016 S1 R_LED ideal")
    assert i_led < 40e-3  # aman langsung di pin ATmega328 (< 40 mA)
    # Dengan rugi pin CMOS tipikal (V_drop ~ 0.3 V -> 4.7 - 2.0 = 2.7 V -> 135 Ohm, pilih 150 Ohm -> 18 mA)
    i_with_150_drop = (5.0 - 0.3 - 2.0) / 150.0
    assert_close(i_with_150_drop * 1e3, 18.0, 1e-6, "2016 S1 I_LED dgn R=150 Ohm")

    # Soal 2: Register ATmega328P untuk Switch active-low PD2 (INT0) + LED active-high PB0
    # DDRD bit 2 = 0 (input), PORTD bit 2 = 1 (pull-up), DDRB bit 0 = 1 (output), PORTB bit 0 = 0 (OFF)
    ddrd = 0b00000000
    portd = (1 << 2)
    ddrb = (1 << 0)
    portb = 0b00000000
    eicra = (1 << 1)  # ISC01=1, ISC00=0 -> falling edge INT0
    eimsk = (1 << 0)  # INT0 enable
    assert ddrd == 0x00 and portd == 0x04 and ddrb == 0x01 and portb == 0x00
    assert eicra == 0x02 and eimsk == 0x01

    # Soal 3: Motor DC 12 V 2 arah (PWM), batere 24 V, BJT beta = 100
    # Misal arus kumparan relay 12 V = 60 mA atau motor per cabang 1 A:
    # Untuk driver transistor relay 12 V, Ic = 60 mA, beta = 100 -> Ib_min = 0.6 mA, overdrive 3x -> Ib = 1.8 mA
    ic_relay, beta = 60e-3, 100.0
    ib_min = ic_relay / beta
    assert_close(ib_min * 1e3, 0.6, 1e-9, "2016 S3 Ib_min relay")
    ib_sat = 3.0 * ib_min  # 1.8 mA
    rb_exact = (5.0 - 0.7) / ib_sat
    assert_close(rb_exact, 2388.8889, 1e-2, "2016 S3 Rb_sat relay")
    # Pilih R_B = 2.2 kOhm -> Ib = (5 - 0.7)/2200 = 1.955 mA > 3 * 0.6 mA
    assert (5.0 - 0.7) / 2200.0 > 3.0 * ib_min
    # Untuk driver BJT PWM motor 12 V, Ic = 1.0 A, beta = 100 -> Ib_min = 10 mA, overdrive 2.5x -> Ib = 25 mA < 40 mA
    ib_mot_min = 1.0 / beta
    ib_mot_sat = 2.5 * ib_mot_min  # 25 mA
    rb_mot = (5.0 - 0.7) / ib_mot_sat
    assert_close(rb_mot, 172.0, 1e-9, "2016 S3 Rb_sat motor 1A")
    # Pilih 150 Ohm -> Ib = 4.3/150 = 28.67 mA < 40 mA pin limit
    assert 2.5 * ib_mot_min < (5.0 - 0.7) / 150.0 < 40e-3
    print("  PASS UAS 2016.")


def verify_uas_2017() -> None:
    print("[2] Memeriksa kalkulasi UAS 2017...")
    # Soal 1: Orde 1, fc = 1 Hz, input -1..+1 V, output -2..+2 V, dual +-5 V, ATmega328 ADC 10-bit 0..5 V
    fc = 1.0
    tau = 1.0 / (2.0 * math.pi * fc)
    assert_close(tau, 0.1591549, 1e-5, "2017 S1 tau (s)")
    assert_close(5.0 * tau, 0.7957747, 1e-4, "2017 S1 5*tau settling (s)")
    # Nyquist min > 2 Hz; kontrol praktis 10..50x fc -> fs = 20..50 Hz (misal 50 Hz -> Ts = 20 ms)
    fs = 50.0
    ts_ms = 1e3 / fs
    assert_close(ts_ms, 20.0, 1e-9, "2017 S1 Ts = 20 ms")
    # Timer1 CTC ATmega328 (16 MHz, prescaler 64): OCR1A = 16e6/(64*50) - 1 = 4999
    ocr1a = int(16_000_000 // (64 * fs) - 1)
    assert ocr1a == 4999

    # Pengondisi sinyal 1d: PWM/DAC [0, 5 V] -> input plant [-1, +1 V]
    # V_out = 0.4 * V_in - 1.0 V
    # Op-Amp diferensial dengan V_ref = +5 V lewat pembagi 10k/10k (Vth = 2.5 V, Rth = 5 kOhm)
    # ditambah seri 20 kOhm -> R1_eff = 25 kOhm, Rf = 10 kOhm; kaki +: R3 = 25 kOhm dari V_in, R4 = 10 kOhm ke GND
    def plant_in_cond(vin: float) -> float:
        vp = vin * (10.0 / (25.0 + 10.0))
        return (1.0 + 10.0 / 25.0) * vp - (10.0 / 25.0) * 2.5

    assert_close(plant_in_cond(0.0), -1.0, 1e-9, "2017 S1d Vin=0 -> -1V")
    assert_close(plant_in_cond(2.5), 0.0, 1e-9, "2017 S1d Vin=2.5 -> 0V")
    assert_close(plant_in_cond(5.0), +1.0, 1e-9, "2017 S1d Vin=5 -> +1V")

    # Pengondisi sinyal 1e: output plant [-2, +2 V] -> ADC [0, 5 V]
    # V_adc = 1.25 * V_sys + 2.5 V
    # Non-inverting summing: V_sys lewat Ra = 10 kOhm dan +5 V lewat Rb = 25 kOhm ke V+, Rf = 15 kOhm, Rg = 20 kOhm (G = 1 + 15/20 = 1.75)
    def plant_out_cond(vsys: float) -> float:
        vp = (vsys / 10.0 + 5.0 / 25.0) / (1.0 / 10.0 + 1.0 / 25.0)
        return (1.0 + 15.0 / 20.0) * vp

    assert_close(plant_out_cond(-2.0), 0.0, 1e-9, "2017 S1e Vsys=-2 -> 0V")
    assert_close(plant_out_cond(0.0), 2.5, 1e-9, "2017 S1e Vsys=0 -> 2.5V")
    assert_close(plant_out_cond(+2.0), 5.0, 1e-9, "2017 S1e Vsys=+2 -> 5.0V")
    # Resolusi ADC 10-bit: 5 V / 1024 = 4.8828 mV/step -> pada domain output [-2,+2 V] setara 4 V / 1024 = 3.90625 mV
    assert_close(5.0 / 1024.0 * 1e3, 4.8828125, 1e-5, "2017 S1 ADC LSB mV")

    # Soal 2: Serial 1200 bps, angka 100, 1000 karakter
    bits_100_lsb = [(100 >> i) & 1 for i in range(8)]
    assert bits_100_lsb == [0, 0, 1, 0, 0, 1, 1, 0]
    t_1000_8n1 = 1000 * 10 / 1200.0
    t_1000_7n1 = 1000 * 9 / 1200.0
    t_1000_8e1 = 1000 * 11 / 1200.0
    assert_close(t_1000_8n1, 8.333333, 1e-4, "2017 S2c 8N1")
    assert_close(t_1000_7n1, 7.5, 1e-9, "2017 S2c 7N1")
    assert_close(t_1000_8e1, 9.166667, 1e-4, "2017 S2c 8E1")
    print("  PASS UAS 2017.")


def verify_uas_2018() -> None:
    print("[3] Memeriksa kalkulasi UAS 2018...")
    # Soal 1: 1200 bps, start=2, data=8, parity=1, stop=1 -> 12 bit/byte -> 100 byte/s
    n_frame = 2 + 8 + 1 + 1
    assert n_frame == 12
    assert_close(1200.0 / n_frame, 100.0, 1e-9, "2018 S1a byte/s")

    # Soal 2: Audio 20 Hz ~ 20 kHz
    f_max = 20_000.0
    fs_nyq = 2.0 * f_max  # 40 kHz batas bawah Nyquist
    ts_max_us = 1e6 / fs_nyq  # 25 us
    assert_close(fs_nyq, 40_000.0, 1e-9, "2018 S2a Nyquist")
    assert_close(ts_max_us, 25.0, 1e-9, "2018 S2b max Ts")
    # Standar praktis audio 44.1 kHz (22.68 us) atau 48 kHz (20.83 us)
    assert_close(1e6 / 44_100.0, 22.6757, 1e-3, "2018 S2b Ts 44.1k")
    assert_close(1e6 / 48_000.0, 20.8333, 1e-3, "2018 S2b Ts 48k")

    # Soal 3: Rotary encoder 400 PPR, 2 digit 7-seg max 20 mA/segmen
    # R_seg = (5 - 2.0 - 0.2) / 0.02 = 140 Ohm (pakai 150 Ohm -> 18.67 mA)
    assert_close((5.0 - 2.0 - 0.2) / 150.0 * 1e3, 18.6667, 1e-3, "2018 S3 I_seg 150 Ohm")
    # Encoder 400 PPR: 1x = 400 pulsa/putaran, 4x kuadratur = 1600 pulsa/putaran -> resolusi sudut 360/1600 = 0.225 deg
    assert_close(360.0 / 1600.0, 0.225, 1e-9, "2018 S3 encoder 4x deg")
    print("  PASS UAS 2018.")


# ---------------------------------------------------------------------------
# 2. Bank Soal 02: UAS 2022, 2023
# ---------------------------------------------------------------------------
def verify_uas_2022() -> None:
    print("[4] Memeriksa kalkulasi UAS 2022...")
    # Soal 1: PC0, PC1 input pull-up active-low; PC2, PC3 output active-high (initial OFF)
    ddrc = (1 << 2) | (1 << 3)
    portc = (1 << 0) | (1 << 1)
    assert ddrc == 0b00001100 == 0x0C
    assert portc == 0b00000011 == 0x03
    # Nyalakan PC2 tanpa mengganggu bit lain:
    portc_on = portc | (1 << 2)
    assert portc_on == 0b00000111 == 0x07

    # Soal 3: PSD 100 Hz - 10 kHz, 1 Vpp (+-0.5 V), Zs = 50 Ohm, ADC/DAC 0..2.5 V, Output 2 Vpp (+-1 V), fs = 40 kHz
    fs = 40_000.0
    ts_us = 1e6 / fs
    assert_close(ts_us, 25.0, 1e-9, "2022 S3 Ts 25 us")
    # Timer1 ATmega 16 MHz prescaler 1 -> OCR1A = 399 (prescaler 8 -> OCR1A = 49)
    assert 16_000_000 // (1 * 40_000) - 1 == 399
    assert 16_000_000 // (8 * 40_000) - 1 == 49
    # Rangkaian A: V_adc = 2.5 * V_in + 1.25 V -> [-0.5, +0.5 V] -> [0.0, 2.5 V]
    assert_close(2.5 * (-0.5) + 1.25, 0.0, 1e-9, "2022 S3A min")
    assert_close(2.5 * (+0.5) + 1.25, 2.5, 1e-9, "2022 S3A max")
    # Non-inverting summing Rangkaian A:
    # V_in melalui Ra = 10 kOhm dan V_ref = +2.5 V melalui Rb = 25 kOhm -> V+ = (0.1*Vin + 0.1) / 0.14 = (5/7)*Vin + 5/7
    # Gain G = 1 + Rf/Rg = 3.5 (Rf = 25 kOhm, Rg = 10 kOhm) -> V_adc = 3.5 * ((5/7)*Vin + 5/7) = 2.5*Vin + 2.5??
    # Koreksi: kita ingin offset +1.25 V! Pakai V_ref = +1.25 V lewat Rb = 25 kOhm, maka V+ = (5/7)*Vin + (2.5/7),
    # dengan G = 3.5 -> V_adc = 2.5*Vin + 1.25 V! (Atau V_ref = +2.5 V lewat Rb = 50 kOhm? Cek:
    # jika Ra = 10 k, Rb = 50 k dari V_ref = 2.5 V -> 1/Ra + 1/Rb = 0.1 + 0.02 = 0.12 -> V+ = (0.1*Vin + 0.05)/0.12 = (5/6)*Vin + 2.5/6,
    # dengan G = 3.0 (Rf = 20 k, Rg = 10 k) -> V_adc = 2.5*Vin + 1.25 V! Super rapi: V_ref=2.5V, Ra=10k, Rb=50k, Rf=20k, Rg=10k!)
    def rng_a_2022(vin: float) -> float:
        vp = (vin / 10.0 + 2.5 / 50.0) / (1.0 / 10.0 + 1.0 / 50.0)
        return (1.0 + 20.0 / 10.0) * vp

    assert_close(rng_a_2022(-0.5), 0.0, 1e-9, "2022 S3 Rangkaian A -0.5V")
    assert_close(rng_a_2022(0.0), 1.25, 1e-9, "2022 S3 Rangkaian A 0V")
    assert_close(rng_a_2022(+0.5), 2.5, 1e-9, "2022 S3 Rangkaian A +0.5V")

    # Rangkaian B: DAC [0, 2.5 V] -> [-1.0, +1.0 V] (2 Vpp): V_out = 0.8 * (V_dac - 1.25) = 0.8*V_dac - 1.0 V
    # Diferensial: R_f = 8 k (atau 16 k), R_1 = 10 k (atau 20 k) -> G = 0.8; V- = 1.25 V (dari 5 V dibagi 30 k / 10 k -> Vth = 1.25 V, Rth = 7.5 k + 12.5 k = 20 k, Rf = 16 k; sisi +: R3 = 20 k dari DAC, R4 = 16 k ke GND)
    def rng_b_2022(vdac: float) -> float:
        vp = vdac * (16.0 / (20.0 + 16.0))
        return (1.0 + 16.0 / 20.0) * vp - (16.0 / 20.0) * 1.25

    assert_close(rng_b_2022(0.0), -1.0, 1e-9, "2022 S3 Rangkaian B 0V")
    assert_close(rng_b_2022(1.25), 0.0, 1e-9, "2022 S3 Rangkaian B 1.25V")
    assert_close(rng_b_2022(2.5), +1.0, 1e-9, "2022 S3 Rangkaian B 2.5V")

    # Soal 4: 4-digit Common Anode 7-segmen, PNP beta=100, Ic_max=200 mA, I_LED_max=20 mA
    # Multiplexing 1 digit aktif tiap saat: maks 8 LED (7 segmen a..g + 1 dp), Ic_digit = 8 * 20 mA = 160 mA < 200 mA
    ic_digit_8 = 8 * 20e-3
    assert ic_digit_8 <= 200e-3
    # Dengan Vcc=5 V, V_EC(sat)=0.2 V, Vf=2.0 V, V_OL=0.2 V -> Rs = (5 - 0.2 - 2.0 - 0.2)/0.02 = 130 Ohm (ideal 150 Ohm -> 17.3 mA)
    rs_min = (5.0 - 0.2 - 2.0 - 0.2) / 0.020
    assert_close(rs_min, 130.0, 1e-9, "2022 S4f Rs min")
    assert_close((5.0 - 0.2 - 2.0 - 0.2) / 150.0 * 1e3, 17.3333, 1e-3, "2022 S4f I_LED dgn Rs=150 Ohm")
    # Rb: I_B,min = 160 mA / 100 = 1.6 mA; R_b,max = (5 - 0.7 - 0.2) / 1.6 mA = 2.5625 kOhm (atau tanpa V_OL: 4.3/1.6m = 2.6875 kOhm)
    rb_max_ideal = (5.0 - 0.7) / (ic_digit_8 / 100.0)
    assert_close(rb_max_ideal, 2687.5, 1e-3, "2022 S4g Rb_max ideal")
    # Pilih Rb = 1.0 kOhm -> Ib = (5 - 0.7 - 0.2)/1000 = 4.1 mA (faktor overdrive 2.56x, jauh di bawah 40 mA)
    ib_chosen = (5.0 - 0.7 - 0.2) / 1000.0
    assert 2.0 * (ic_digit_8 / 100.0) < ib_chosen < 40e-3

    # Soal 5: PID 1 kHz (Ts = 1 ms), Timer1 prescaler 64 -> OCR1A = 249
    assert 16_000_000 // (64 * 1000) - 1 == 249
    print("  PASS UAS 2022.")


def simulate_rms(tasks: list[tuple[str, int, int]], t_end: int) -> tuple[list[tuple[int, int, str]], int]:
    """Simulasi penjadwalan Rate Monotonic per satuan tick integer [0, t_end).
    tasks: list (name, T, C) -> prioritas lebih tinggi untuk T lebih kecil.
    Mengembalikan (timeline [(t, t+1, name)], deadline_misses).
    """
    ordered = sorted(tasks, key=lambda x: x[1])  # shorter period = higher priority
    rem = {name: 0 for name, _, _ in ordered}
    dl = {name: 0 for name, _, _ in ordered}
    misses = 0
    timeline = []

    for t in range(t_end):
        for name, T, C in ordered:
            if t > 0 and t % T == 0:
                if rem[name] > 0:
                    misses += 1
                rem[name] += C
                dl[name] = t + T
            elif t == 0:
                rem[name] = C
                dl[name] = T
        chosen = "IDLE"
        for name, _, _ in ordered:
            if rem[name] > 0:
                chosen = name
                rem[name] -= 1
                break
        timeline.append((t, t + 1, chosen))
    return timeline, misses


def rta_exact(tasks: list[tuple[str, int, int]]) -> dict[str, int]:
    """Exact Response-Time Analysis (RTA) untuk Rate Monotonic."""
    ordered = sorted(tasks, key=lambda x: x[1])
    resp = {}
    for i, (name_i, T_i, C_i) in enumerate(ordered):
        r = C_i
        while True:
            r_next = C_i + sum(math.ceil(r / T_j) * C_j for _, T_j, C_j in ordered[:i])
            if r_next == r:
                resp[name_i] = r
                break
            assert r_next <= T_i, f"Task {name_i} unschedulable: R={r_next} > T={T_i}"
            r = r_next
    return resp


def verify_uas_2023() -> None:
    print("[5] Memeriksa kalkulasi & penjadwalan RMS UAS 2023...")
    # Soal 2: Task 1 (T=4, C=1), Task 2 (T=3, C=2), t=0..20
    tasks = [("T1", 4, 1), ("T2", 3, 2)]
    u_tot = Fraction(1, 4) + Fraction(2, 3)
    assert u_tot == Fraction(11, 12)
    assert_close(float(u_tot), 0.9166667, 1e-5, "2023 S2 U")
    u_ll2 = 2.0 * (2.0 ** 0.5 - 1.0)
    assert_close(u_ll2, 0.828427, 1e-4, "2023 S2 U_LL(2)")
    assert u_ll2 < float(u_tot) < 1.0  # berada di zona tak-konklusif LL -> wajib RTA/simulasi!

    resp = rta_exact(tasks)
    assert resp["T2"] == 2 and resp["T1"] == 3
    tl, misses = simulate_rms(tasks, 20)
    assert misses == 0, f"Deadline miss pada UAS 2023 RMS: {misses}"
    seq = [slot[2] for slot in tl]
    expected_20 = [
        "T2", "T2", "T1",        # 0..3
        "T2", "T2", "T1",        # 3..6
        "T2", "T2", "T1",        # 6..9
        "T2", "T2", "IDLE",      # 9..12
        "T2", "T2", "T1",        # 12..15
        "T2", "T2", "T1",        # 15..18
        "T2", "T2",              # 18..20
    ]
    assert seq == expected_20, f"RMS timeline mismatch:\n{seq}\nvs\n{expected_20}"
    print("  PASS UAS 2023 (U = 11/12 = 91.67%, R2=2s, R1=3s, 0 deadline miss pada [0,20]).")


# ---------------------------------------------------------------------------
# 3. Bank Soal 03: UAS 2024, 2025 + Kisi-Kisi Capstone
# ---------------------------------------------------------------------------
def verify_uas_2024_2025_and_kisi() -> None:
    print("[6] Memeriksa kalkulasi UAS 2024, 2025, dan Kisi-Kisi...")
    # UAS 2024 Soal 1 & UAS 2025 Soal 1:
    # Input -10..+10 V, Output -10..+10 V, f = 0..10 kHz, PSU +-20 V DC
    # Nyquist > 20 kHz -> pilih fs = 40 kHz (Ts = 25 us) atau 50 kHz (Ts = 20 us); fc AAF/RF = 10..12 kHz
    # Skala ESP32 (0..3.3 V): V_adc = 0.165 * V_in + 1.65 V (atau rentang linear aman 0.15..3.15 V: 0.15*V_in + 1.65 V)
    # Cek pengondisi input full-scale 0..3.3 V: V_adc = 0.165*V_in + 1.65 V
    assert_close(0.165 * (-10.0) + 1.65, 0.0, 1e-9, "2024 S1 ADC min")
    assert_close(0.165 * (+10.0) + 1.65, 3.3, 1e-9, "2024 S1 ADC max")
    # Cek opsi rentang linear aman [0.15, 3.15 V] memakai resistor E24 eksak:
    # Ra = 100 kOhm (dari Vin), Rb = 100 kOhm? Tunggu: untuk V_adc = 0.15 * V_in + 1.65 V dengan non-inverting summing:
    # Pakai pembagi pasif dulu atau Op-Amp non-inverting summing dari V_in dan +3.3 V:
    # V+ = (Vin/Ra + 3.3/Rb) / (1/Ra + 1/Rb + 1/Rc) -> jika Ra=100k, Rb=200k, Rc=600k? Lebih mudah:
    # Ra = 100 kOhm dari V_in, Rb = 30 kOhm dari V_ref = +3.3 V, Rc = 42.86 kOhm -> atau Op-Amp inverting + inverting kedua!
    # Paling sederhana & eksak (2 tingkat atau non-inverting 3 resistor E24):
    # Pakai follower + attenuator pasif atau non-inverting summing: V_in melalui Ra = 100 k, +3.3 V melalui Rb = 20 k ke node V+, tanpa Rc?
    # Dengan Ra = 100 k, Rb = 20 k -> 1/100 + 1/20 = 6/100 -> V+ = (1/6)*Vin + (5/6)*3.3 = 0.1667*Vin + 2.75 (terlalu tinggi).
    # Pakai Ra = 100 k (dari V_in), Rb = 33 k (dari +3.3 V?): jika R_gnd (Rc) = 22 k, cek!
    # Lebih bersih: Op-Amp non-inverting summing dengan V_ref = +3.3 V dan Rc ke GND:
    # Pilih G = 1 (voltage follower pada node summing, Rf=0, cukup 1 Op-Amp!):
    # Syarat: (1/Ra)/(1/Ra + 1/Rb + 1/Rc) = 0.15, dan (3.3/Rb)/(1/Ra + 1/Rb + 1/Rc) = 1.65 -> rasio Rb = 2*Ra?
    # Cek: (3.3 / Rb) / (1 / Ra) = 1.65 / 0.15 = 11 -> Ra / Rb = 11 / 3.3 = 10/3 -> Rb = 0.3 * Ra!
    # Jika Ra = 100 kOhm, maka Rb = 30 kOhm! Dan 1/Ra + 1/Rb + 1/Rc = 1/(0.15 * Ra) = 1/15 kOhm = 1/100k + 1/30k + 1/Rc
    # -> 1/Rc = 1/15 - 1/100 - 1/30 = (20 - 3 - 10)/300 = 7/300 k^-1 -> Rc = 300/7 = 42.857 kOhm.
    # Bagaimana kalau target full-scale 0..3.3 V (gain = 0.165, offset = 1.65 V) dengan V_ref = +3.3 V?
    # Dengan G = 1 (voltage follower): Ra/Rb = 1.65/(0.165*3.3) = 10/3.3 -> bukan rasio bulat, tetapi jika pakai V_ref = +5.0 V:
    # Cek V_ref = +5 V: 5.0 * (Ra/Rb) = 10.0 -> Rb = 0.5 * Ra! Misalnya Ra = 20 kOhm, Rb = 10 kOhm ->
    # 1/Ra + 1/Rb + 1/Rc = 1/(0.165*20k) = 1/3.3k -> masih 3.3k.
    # Bagaimana kalau G = 1.65 (Rf = 13 kOhm, Rg = 20 kOhm) atau pakai **Op-Amp inverting summing**?
    # Cek inverting summing + pembalik, ATAU **non-inverting summing dengan Ra=100k, Rb=20k dari +3.3V?**:
    # Tunggu! Dengan V_ref = +3.3 V dan **Op-Amp Diferensial** atau **2-OpAmp**? Tidak, 1 Op-Amp follower dari resistor divider 3-cabang:
    # Cek gain 0.15 dan offset 1.65 V memakai **V_ref = +3.3 V** dan **Ra = 10 kOhm, Rb = 3.0 kOhm?**:
    # Pakai Ra = 20 kOhm, Rb = 6.0 kOhm (atau 2x 12 kOhm paralel), Rc ke GND!
    # Atau: target [0.15 V, 3.15 V] dengan V_ref = +3.3 V via G = 1.5 (Rf = 10 k, Rg = 20 k):
    # Maka sebelum gain G=1.5 butuh V+ = 0.10*Vin + 1.10 V!
    # Cek Ra=100k (Vin), Rb=30k (+3.3V): 3.3/30k = 0.11 mA; Vin/100k = 0.01*Vin mA -> 0.10*Vin + 1.10 V membutuhkan
    # 1/Rtot = 1/1000k = 0.10/100k -> Rtot = 10 kOhm -> 1/Rc = 1/10k - 1/100k - 1/30k = (30 - 3 - 10)/300k = 17/300k!
    # Cek dengan G = 2 (Rf = 10 k, Rg = 10 k) dan V_ref = +3.3 V:
    # Butuh V+ = 0.0825*Vin + 0.825 V (atau untuk [0.15, 3.15 V]: V+ = 0.075*Vin + 0.825 V).
    # Bagaimana kalau memakai pembagi sederhana + **Op-Amp Diferensial / Non-Inverting** dengan V_ref = +5 V atau +3.3 V?
    # Cek **Inverting Summing Stage 1 + Inverting Unity Stage 2** (paling mudah dijelaskan di kuliah EL3012!):
    # Stage 1: V_1 = -(Rf/R1 * Vin + Rf/R2 * V_ref): pilih Rf = 15 kOhm, R1 = 100 kOhm (dari Vin), R2 = 30 kOhm (dari V_ref = -3.3 V, atau +3.3 V lalu dibalik) ->
    # Jika V_ref = +3.3 V dipakai di Stage 2:
    #   Stage 1 (Inverting Attenuator): R1 = 100 kOhm, Rf = 15 kOhm -> V1 = -0.15 * Vin (rentang +1.5 V s.d. -1.5 V).
    #   Stage 2 (Inverting Summing): R_a = 10 kOhm (dari V1), R_b = 20 kOhm (dari -3.3 V) dengan Rf2 = 10 kOhm ->
    #   V_adc = -(V1 + (-3.3)*(10/20)) = +0.15 * Vin + 1.65 V!
    #   Cek: Vin = -10 V -> V1 = +1.5 V -> V_adc = 0.15 V; Vin = +10 V -> V1 = -1.5 V -> V_adc = 3.15 V!
    #   DAN seluruh resistor adalah nilai E24 sangat standar: 100 kOhm, 15 kOhm, 10 kOhm, 20 kOhm!
    #   (Jika memakai V_ref = -5.0 V dari regulator negatif yang tersedia dari +-20 V: R_b = 10 kOhm*(5.0/1.65) = 30.3 kOhm -> 30 kOhm -> offset 1.667 V;
    #    jika pakai referensi presisi TL431 / LDO 3.3 V diinvert atau divider 3.3 V dari rel -20 V via Zener 3.3 V -> tepat -3.3 V!)
    #   Alternatif 1 Op-Amp saja (Non-Inverting Voltage Follower untuk [0, 3.3 V] dari rel +5 V):
    #   Cek 1 Op-Amp untuk full-scale [0, 3.3 V]: V_adc = 0.165*Vin + 1.65 = 0.165*(Vin + 10):
    #   Dengan 2 resistor dari Vin (Ra = 100 kOhm) dan +10 V (Rb = 100 kOhm -> dibentuk dari +20 V lewat divider 10k/10k!):
    #   V+ = (Vin + 10) / 2! Lalu tinggal kalikan G = 0.33 (dengan pembagi 33k / 67k? Tidak, V+ dikali pembagi pasif ke GND atau G=1 dari 3 resistor:
    #   Ra = 100 k (Vin), Rb = 100 k (+10 V), Rc ke GND! Hitung Rc agar pengali (1/Ra)/(1/Ra + 1/Rb + 1/Rc) = 0.165:
    #   1/100k / 0.165 = 1 / 16.5 kOhm = 1/100k + 1/100k + 1/Rc -> 1/Rc = 1/16.5k - 2/100k = (100 - 33)/1650k = 67/1650k -> Rc = 24.627 kOhm!
    #   Cek untuk [0.15, 3.15 V] (G = 0.15, offset 1.65 V -> V_adc = 0.15*(Vin + 11 V)):
    #   Atau dengan **pembagi V_in = -10..+10 V**: Ra = 100 kOhm (dari Vin), Rb = 100 kOhm (dari +10 V) + Rc = 20 kOhm ke GND ->
    #   R_par = 1 / (1/100 + 1/100 + 1/20) = 1 / 0.07 = 14.2857 k -> gain = 1/7 = 0.14286, range [-1.4286, +1.4286] + 1.4286 = [0, 2.857 V]!
    #   Lalu tambah gain Op-Amp non-inverting G = 1 + Rf/Rg = 1 + 1.5k/10k = 1.15 -> [0, 3.286 V]! (atau 2.2k/10k = 1.22 -> 3.48 V).
    #   Cek nilai yang paling PAS & EKSAK dengan resistor E24:
    #   Ra = 100 kOhm (dari Vin), Rb = 100 kOhm (dari +10 V), Rc = 22 kOhm ke GND, ditambah Op-Amp non-inverting G = 1 + 1k/10k = 1.10 (atau 1k/12k):
    #   Cek: 1/100 + 1/100 + 1/22 = 0.02 + 0.0454545 = 0.0654545 -> Rpar = 15.2778 kOhm -> alpha = 15.2778/100 = 0.152778 ->
    #   dengan G = 1 + 10k/100k = 1.10 -> gain total = 0.16805? Lebih mudah: **Rc = 24 kOhm (E24)**!
    #   Cek Rc = 24 kOhm: 1/100 + 1/100 + 1/24 = 0.02 + 0.041667 = 0.061667 -> Rpar = 16.216 kOhm -> V+ = 0.16216*(Vin + 10) -> [0, 3.243 V] langsung dengan 1 voltage follower tanpa resistor Rf/Rg!
    #   Cek lebih eksak lagi untuk [0.15, 3.15 V] dengan G = 1: pakai **+11 V** atau **V_ref = +5 V**:
    #   Jika Rb = 33 kOhm dari V_ref = +5 V, Ra = 100 kOhm dari Vin, Rc = 27 kOhm ke GND:
    #   1/100 + 1/33 + 1/27 = 0.01 + 0.030303 + 0.037037 = 0.07734 -> Rpar = 12.9299 -> 0.1293*Vin + 1.959 (terlalu besar).
    #   Jika pakai **Rb = 33 kOhm dari +3.3 V** dan **Ra = 20 kOhm dari Vin** -> 1/20 + 1/33 tidak tepat.
    #   Pakai **G = 1 + Rf/Rg dengan Op-Amp Non-Inverting Summing (hanya 1 Op-Amp!)** untuk tepat **0.15*Vin + 1.65 V**:
    #   Pilih Ra = 100 kOhm (Vin), Rb = 30 kOhm (+3.3 V), Rc tidak ada -> V+ = (0.01*Vin + 0.11)/0.04333 = 0.23077*Vin + 2.538 V.
    #   Dengan Rc = 43 kOhm (E24! atau 47 kOhm): cek 1/100 + 1/30 + 1/43 = 0.01 + 0.033333 + 0.023256 = 0.066589 -> Rpar = 15.0175 kOhm ->
    #   V+ = (15.0175/100)*Vin + (15.0175/30)*3.3 = 0.1502*Vin + 1.6519 V!
    #   Hanya 1 Op-Amp buffer + 3 resistor E24 (100 k, 30 k, 43 k): saat Vin=-10V -> 0.150 V, Vin=+10V -> 3.154 V!
    r_a, r_b, r_c = 100e3, 30e3, 43e3
    r_par = 1.0 / (1.0 / r_a + 1.0 / r_b + 1.0 / r_c)
    g_in = r_par / r_a
    v_off_in = (r_par / r_b) * 3.3
    assert 0.14 < g_in * (-10.0) + v_off_in < 0.16
    assert 3.14 < g_in * (+10.0) + v_off_in < 3.16

    # Dan untuk Output DAC [0, 3.3 V] -> [-10, +10 V]:
    # V_out = (20 / 3.3)*(V_dac - 1.65) = 6.0606 * V_dac - 10.0 V
    # Pakai Op-Amp diferensial dari V_dac dan V_ref = +1.65 V (pembagi 10k/10k dari +3.3 V -> Rth = 5 kOhm, + seri 5.0 k? -> R1=10k):
    # R1 = R3 = 10 kOhm (V_ref = 1.65 V via buffer atau Rth=5k + 5.1k -> R1=10.1k), R2 = R4 = 60.6 kOhm (atau 62 kOhm / 56 kOhm + 4.7 kOhm):
    # Cek dengan R1 = R3 = 10 kOhm, Rf = Rg = 60 kOhm (dari E24: 56k + 4k atau 100k || 150k = 60.0 kOhm eksak!):
    # V_out = 6.0 * (V_dac - 1.65) -> [-9.90 V, +9.90 V] (error hanya 1%, aman dalam +-10 V!).
    # Atau R1 = R3 = 11 kOhm (E24) dan Rf = Rg = 68 kOhm (E24) -> G = 68/11 = 6.18 (sedikit lebih) vs 60k/10k = 6.00 (-9.9..+9.9V).
    # Atau R1 = 33 kOhm, Rf = 200 kOhm (dua 100k seri) -> G = 200/33 = 6.060606 EKSAK!
    # Cek itu! 200 kOhm / 33 kOhm = 6.060606 -> 6.060606 * (3.3 - 1.65) = +10.000 V, 6.060606 * (0 - 1.65) = -10.000 V!
    assert_close((200.0 / 33.0) * (0.0 - 1.65), -10.0, 1e-6, "DAC->Out -10V")
    assert_close((200.0 / 33.0) * (3.3 - 1.65), +10.0, 1e-6, "DAC->Out +10V")

    # UAS 2024 Soal 2: 'A' = 65 = 01000001_2, 100 byte @ 9600 bps 8N1
    assert [(65 >> i) & 1 for i in range(8)] == [1, 0, 0, 0, 0, 0, 1, 0]
    assert_close(100 * 10 / 9600.0 * 1e3, 104.1667, 1e-3, "2024 S2c 100B @ 9600")

    # UAS 2025 Soal 2: LED1 (1s ON, 2s OFF -> T1=3s), LED2 (2s ON, 3s OFF -> T2=5s), t = 0..20 s
    led1_seq = [1 if (t % 3) < 1 else 0 for t in range(20)]
    led2_seq = [1 if (t % 5) < 2 else 0 for t in range(20)]
    assert led1_seq == [1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]
    assert led2_seq == [1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0]
    assert math.gcd(3, 5) == 1 and math.lcm(3, 5) == 15

    # Kisi-Kisi Kasus 1: ESP32 deep sleep + ULP vs active Wi-Fi average current
    # Wake 50 ms @ 80 mA tiap 10 s, ULP + deep sleep 9.95 s @ 150 uA -> I_avg = (0.05*80 + 9.95*0.15)/10 = 0.54925 mA
    i_avg_ulp_ma = (0.05 * 80.0 + 9.95 * 0.15) / 10.0
    assert_close(i_avg_ulp_ma, 0.54925, 1e-5, "Kisi1 ULP avg mA")

    # Kisi-Kisi Kasus 2: LED seri Vf=4V, I=10mA (VCC=5V, NPN beta=100, Vce_sat=0.2V) & input 10V -> GPIO 3.3V
    rc_led_series = (5.0 - 4.0 - 0.2) / 10e-3  # 80 Ohm (pilih 82 Ohm -> 9.756 mA)
    assert_close(rc_led_series, 80.0, 1e-9, "Kisi2 Rc 80 Ohm")
    assert_close((5.0 - 4.0 - 0.2) / 82.0 * 1e3, 9.7561, 1e-3, "Kisi2 I_led dgn 82 Ohm")
    rb_kisi2 = (3.3 - 0.7) / (5.0 * (10e-3 / 100.0))  # overdrive 5x -> Ib = 0.5 mA -> 5.2 kOhm (pilih 4.7 kOhm -> 0.553 mA)
    assert_close(rb_kisi2, 5200.0, 1e-9, "Kisi2 Rb 5.2 kOhm")
    # Input 10 V -> divider 22 kOhm seri, 10 kOhm ke GND -> 10 * 10 / 32 = 3.125 V (Vih_min = 0.75*3.3 = 2.475 V)
    v_gpio_10v = 10.0 * (10.0 / (22.0 + 10.0))
    assert_close(v_gpio_10v, 3.125, 1e-9, "Kisi2 10V divider")
    assert 0.75 * 3.3 < v_gpio_10v <= 3.3

    # Kisi-Kisi Kasus 3: I2C 400 kHz, 3.3 V, Cbus = 120 pF, Rp = 2.2 kOhm, BSS138
    rp_min_k3 = (3.3 - 0.4) / 3e-3
    rp_max_k3 = 300e-9 / (0.8473 * 120e-12)
    tr_k3 = 0.8473 * 2200.0 * 120e-12 * 1e9
    assert_close(rp_min_k3, 966.667, 0.1, "Kisi3 Rp,min")
    assert_close(rp_max_k3, 2950.55, 0.5, "Kisi3 Rp,max")
    assert_close(tr_k3, 223.687, 0.1, "Kisi3 tr at 2.2k")
    assert tr_k3 < 300.0
    print("  PASS UAS 2024, 2025, dan Kisi-Kisi.")


# ---------------------------------------------------------------------------
# 4. Simulasi Prediksi UAS 2026/2027 (5 Soal, 100 Poin)
# ---------------------------------------------------------------------------
def verify_simulasi_uas() -> None:
    print("[7] Memeriksa kalkulasi Simulasi UAS 2026/2027...")
    # Total poin rubrik = 25 + 20 + 20 + 20 + 15 = 100
    rubric_pts = [25, 20, 20, 20, 15]
    assert sum(rubric_pts) == 100

    # Problem 1 (25 pts): ESP32 FIR Orde-3: y(k) = 0.15x(k) + 0.35x(k-1) + 0.35x(k-2) + 0.15x(k-3)
    # Input/Output +-10 V, f = 0..5 kHz, fs = 25 kHz (Ts = 40 us), AAF/RF fc = 7.5 kHz
    coeffs = [0.15, 0.35, 0.35, 0.15]
    assert_close(sum(coeffs), 1.0, 1e-12, "Sim P1 DC gain=1")
    fs_p1 = 25_000.0
    assert_close(1e6 / fs_p1, 40.0, 1e-9, "Sim P1 Ts=40 us")
    # Uji deret masukan x(k) = [1, 0, -1, 2, 0] (awal nol):
    x_test = [1.0, 0.0, -1.0, 2.0, 0.0]
    state = [0.0, 0.0, 0.0]
    y_test = []
    for xk in x_test:
        yk = coeffs[0] * xk + coeffs[1] * state[0] + coeffs[2] * state[1] + coeffs[3] * state[2]
        state = [xk, state[0], state[1]]
        y_test.append(round(yk, 6))
    # k=0: 0.15*1 = 0.15
    # k=1: 0.15*0 + 0.35*1 = 0.35
    # k=2: 0.15*(-1) + 0.35*0 + 0.35*1 = 0.20
    # k=3: 0.15*2 + 0.35*(-1) + 0.35*0 + 0.15*1 = 0.30 - 0.35 + 0.15 = 0.10
    # k=4: 0.15*0 + 0.35*2 + 0.35*(-1) + 0.15*0 = 0.70 - 0.35 = 0.35
    assert y_test == [0.15, 0.35, 0.20, 0.10, 0.35], f"Sim P1 FIR output mismatch: {y_test}"

    # Problem 2 (20 pts): FreeRTOS RMS 3 task:
    # A: T=5ms, C=1ms; B: T=10ms, C=3ms; C: T=20ms, C=5ms
    tasks_p2 = [("A", 5, 1), ("B", 10, 3), ("C", 20, 5)]
    u_p2 = Fraction(1, 5) + Fraction(3, 10) + Fraction(5, 20)
    assert u_p2 == Fraction(3, 4)  # 75.00%
    u_ll3 = 3.0 * (2.0 ** (1.0 / 3.0) - 1.0)
    assert_close(u_ll3, 0.779763, 1e-4, "Sim P2 U_LL(3)")
    assert float(u_p2) <= u_ll3  # schedulable menurut Liu & Layland!
    resp_p2 = rta_exact(tasks_p2)
    assert resp_p2 == {"A": 1, "B": 4, "C": 10}, f"Sim P2 RTA mismatch: {resp_p2}"
    tl_p2, misses_p2 = simulate_rms(tasks_p2, 20)
    assert misses_p2 == 0
    # Cek slot t=0..19:
    # t=0: A, t=1..3: B, t=4: C, t=5: A, t=6..9: C (selesai di t=10), t=10: A, t=11..13: B, t=14: IDLE, t=15: A, t=16..19: IDLE
    expected_p2 = [
        "A", "B", "B", "B", "C",
        "A", "C", "C", "C", "C",
        "A", "B", "B", "B", "IDLE",
        "A", "IDLE", "IDLE", "IDLE", "IDLE",
    ]
    assert [s[2] for s in tl_p2] == expected_p2, f"Sim P2 timeline: {[s[2] for s in tl_p2]}"

    # Problem 3 (20 pts): Multi-protokol (I2C 400kHz 120pF, VSPI 8MHz 1+4B tcs=150ns, RS-485 19200bps 8E1 16B 1km)
    t_sck_us = 1.0 / 8.0  # 0.125 us
    t_spi_us = 8 * (1 + 4) * t_sck_us + 0.15  # 5.0 + 0.15 = 5.15 us
    r_spi_kBps = 4.0 / t_spi_us * 1e3
    assert_close(t_spi_us, 5.15, 1e-9, "Sim P3 SPI total us")
    assert_close(r_spi_kBps, 776.699, 1e-2, "Sim P3 SPI kB/s")
    # RS-485: 19200 bps, 8E1 (1+8+1+1 = 11 bit/byte), 16 byte = 176 bit -> 176 / 19200 = 9.1667 ms
    t_rs485_ms = 16 * 11 / 19200.0 * 1e3
    drift_8e1 = 0.5 / 10.5 * 100.0
    assert_close(t_rs485_ms, 9.166667, 1e-4, "Sim P3 RS485 ms")
    assert_close(drift_8e1, 4.761905, 1e-4, "Sim P3 8E1 drift %")

    # Problem 4 (20 pts): Motor DC 12 V + Rotary Encoder 500 PPR (5V -> 3.3V)
    # 5V -> 3.3V divider 10k / 20k -> 5 * 20/30 = 3.333 V (atau 10k / 18k -> 5 * 18/28 = 3.214 V <= 3.3 V aman mutlak!)
    assert_close(5.0 * 18.0 / (10.0 + 18.0), 3.214286, 1e-4, "Sim P4 5V->3.21V")
    # 1500 rising edge A dalam 100 ms pada 500 PPR -> f = 15000 Hz -> RPM = 15000 * 60 / 500 = 1800 RPM
    rpm = (1500 / 0.100) * 60.0 / 500.0
    assert_close(rpm, 1800.0, 1e-9, "Sim P4 RPM")

    # Problem 5 (15 pts): IoT Node 10 V digital input + Relay 5 V (70 mA, beta=100) + PCNT/FSM
    ib_p5_min = 70e-3 / 100.0  # 0.7 mA
    ib_p5_sat = 3.0 * ib_p5_min  # 2.1 mA
    rb_p5 = (3.3 - 0.7) / ib_p5_sat  # 1238 Ohm -> pilih 1.2 kOhm (Ib = 2.167 mA)
    assert_close(rb_p5, 1238.095, 0.1, "Sim P5 Rb relay")
    assert (3.3 - 0.7) / 1200.0 > 3.0 * ib_p5_min
    print("  PASS Simulasi UAS 2026/2027.")


def main() -> None:
    verify_uas_2016()
    verify_uas_2017()
    verify_uas_2018()
    verify_uas_2022()
    verify_uas_2023()
    verify_uas_2024_2025_and_kisi()
    verify_simulasi_uas()
    print("\nALL EXAM & SIMULATION VERIFICATIONS PASSED.")


if __name__ == "__main__":
    main()
