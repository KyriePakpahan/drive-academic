#!/usr/bin/env python3
"""Verifikasi matematis dan numerik penuh untuk EL3012 Modul 01 (Komunikasi Data Serial).

Memeriksa seluruh penurunan rumus dan angka contoh/latihan secara eksak
(fractions.Fraction & math) sebelum dimasukkan ke dalam modul-01.tex:
  1. UART: baud rate, bit period, frame overhead, throughput efektif, dan
     toleransi drift clock maksimum dari sampling di tengah bit (middle-bit sampling).
  2. I2C: batas resistor pull-up Rp,min = (Vcc - Vol,max)/Iol,max dan
     Rp,max = tr,max / (0.8473 * Cbus) dari kurva RC eksponensial 0.3*Vcc -> 0.7*Vcc.
  3. Bidirectional MOSFET level converter (3.3V <-> 5V) pada 3 keadaan operasi.
  4. SPI: periode SCLK, waktu transfer burst, dan efektivitas throughput.
  5. RS-485: waktu propagasi kabel twisted-pair 1 km, arus terminasi 120 Ohm,
     rentang tegangan common-mode (-7V s.d. +12V), dan anggaran siklus polling 1 km.
"""
from fractions import Fraction
import math


def assert_close(a: float, b: float, tol: float = 1e-6, msg: str = "") -> None:
    err = abs(a - b)
    assert err <= tol, f"MISMATCH {msg}: {a} vs {b} (err={err})"


def verify_uart() -> None:
    print("[1] Memeriksa kalkulasi UART...")
    # A. Baud rate vs bit period & 8N1/8E1 effective byte throughput
    cases = [
        (9600, 10, 960.0),
        (19200, 10, 1920.0),
        (38400, 10, 3840.0),
        (57600, 10, 5760.0),
        (115200, 10, 11520.0),
        (115200, 11, 115200.0 / 11.0),
    ]
    for baud, frame_bits, expected_Bps in cases:
        tb_us = 1e6 / baud
        eff = Fraction(8, frame_bits)
        throughput = baud / frame_bits
        assert_close(throughput, expected_Bps, 1e-9, f"UART {baud} bps {frame_bits}b")
        assert_close(tb_us * baud, 1e6, 1e-9, f"UART Tb {baud}")
        if frame_bits == 10:
            assert eff == Fraction(4, 5)  # 80% payload, 20% overhead
        elif frame_bits == 11:
            assert eff == Fraction(8, 11)  # 72.73% payload, 27.27% overhead

    # B. ATmega328P UBRR & ESP32 APB 80 MHz baud divider checks
    # ATmega328P (Slide 230 #41-42): UBRR = round(f_osc/(S*Baud) - 1)
    for f_osc, s_div, baud, exp_ubrr, max_err_pct in [
        (16_000_000, 16, 9600, 103, 0.2),
        (16_000_000, 16, 115200, 8, 3.6),
        (16_000_000, 8, 115200, 16, 2.2),
        (11_059_200, 16, 9600, 71, 0.01),
        (11_059_200, 16, 115200, 5, 0.01),
    ]:
        ubrr = round(f_osc / (s_div * baud) - 1)
        assert ubrr == exp_ubrr, f"UBRR mismatch at {f_osc}/{baud}: {ubrr} vs {exp_ubrr}"
        baud_act = f_osc / (s_div * (ubrr + 1))
        err_pct = (baud_act / baud - 1.0) * 100.0
        assert abs(err_pct) <= max_err_pct, f"ATmega baud err too large: {err_pct}%"

    # ATmega328P Majority Voting 3-Sample Tolerance Formulas (Slide 230 #43-44)
    # R_slow = (D+1)*S / (S - 1 + D*S + S_F), R_fast = (D+2)*S / ((D+1)*S + S_M)
    for d_bits, s_os, sf, sm, exp_slow, exp_fast in [
        (8, 16, 8, 9, 95.36, 104.58),   # U2X=0, D=8 (8N1)
        (9, 16, 8, 9, 95.81, 104.14),   # U2X=0, D=9 (8E1)
        (8, 8, 4, 5, 96.00, 103.90),    # U2X=1, D=8 (8N1)
    ]:
        r_slow = (d_bits + 1) * s_os / (s_os - 1 + d_bits * s_os + sf) * 100.0
        r_fast = (d_bits + 2) * s_os / ((d_bits + 1) * s_os + sm) * 100.0
        assert_close(r_slow, exp_slow, 0.01, f"R_slow D={d_bits},S={s_os}")
        assert_close(r_fast, exp_fast, 0.01, f"R_fast D={d_bits},S={s_os}")

    # Slide 440 #18 & UAS 2017/2018/2024 exact numbers
    assert_close(11.0 / 1200.0 * 1e3, 9.166667, 1e-4, "Slide 440 11b @ 1200 bps (ms)")
    assert_close(11.0 / 115200.0 * 1e6, 95.4861, 1e-3, "Slide 440 11b @ 115200 bps (us)")
    assert_close(1000 * 10 / 1200.0, 8.333333, 1e-4, "UAS 2017 1000 chars @ 1200 8N1 (s)")
    assert_close(1200.0 / (2 + 8 + 1 + 1), 100.0, 1e-9, "UAS 2018 12-bit frame @ 1200 bps (B/s)")
    assert_close(100 * 10 / 9600.0 * 1e3, 104.1667, 1e-3, "UAS 2024 100B @ 9600 8N1 (ms)")
    # ASCII 'A' = 65 = 01000001 -> LSB-first = [1, 0, 0, 0, 0, 0, 1, 0]
    bits_A_lsb = [(65 >> i) & 1 for i in range(8)]
    assert bits_A_lsb == [1, 0, 0, 0, 0, 0, 1, 0]
    # Value 100 = 0x64 = 01100100 -> LSB-first = [0, 0, 1, 0, 0, 1, 1, 0]
    bits_100_lsb = [(100 >> i) & 1 for i in range(8)]
    assert bits_100_lsb == [0, 0, 1, 0, 0, 1, 1, 0]

    # ESP32 APB 80 MHz fractional baud divider check
    f_apb = 80_000_000
    for baud in (9600, 115200, 921600):
        div_exact = f_apb / baud
        # ESP32 UART_CLKDIV has 4-bit fractional field (resolution 1/16)
        div_quant = round(div_exact * 16) / 16.0
        baud_actual = f_apb / div_quant
        rel_err_pct = abs(baud_actual - baud) / baud * 100.0
        assert rel_err_pct < 0.05, f"ESP32 divider error too large at {baud}: {rel_err_pct}%"

    # C. Middle-bit sampling clock drift tolerance
    # Frame 8N1 (10 bit: bit 0=Start [0,T], bits 1..8=D0..D7, bit 9=Stop [9T,10T])
    # Ideal falling-edge trigger at t=0; receiver samples bit k at (k + 0.5)*T_rx.
    # Stop bit center is at k=9 -> t_samp(9) = 9.5 * T_rx, must lie inside (9*T_tx, 10*T_tx).
    n_total = 10
    center_stop = Fraction(2 * n_total - 1, 2)  # 9.5 = 19/2
    max_period_drift = Fraction(1, 2) / center_stop  # 1/19 = 5.26315789%
    assert max_period_drift == Fraction(1, 19)
    assert_close(float(max_period_drift) * 100.0, 5.2631578947, 1e-7, "8N1 max total drift %")
    # Per-side symmetric drift (if Tx and Rx drift in opposite directions): +/- 2.6316%
    assert_close(float(max_period_drift / 2) * 100.0, 2.631578947, 1e-7, "8N1 per-node drift %")

    # With 16x oversampling quantization jitter (up to 1/16 T_tx start-edge delay):
    # Remaining margin at stop-bit center = (0.5 - 1/16) = 7/16 T_tx -> (7/16)/9.5 = 7/152 = 4.605%
    drift_16x = Fraction(7, 16) / center_stop
    assert drift_16x == Fraction(7, 152)
    assert_close(float(drift_16x) * 100.0, 4.605263158, 1e-7, "8N1 16x oversample drift %")

    # 8E1 (11 bit: Stop at k=10 -> 10.5 T): 0.5 / 10.5 = 1/21 = 4.7619%
    drift_11b = Fraction(1, 2) / Fraction(21, 2)
    assert drift_11b == Fraction(1, 21)
    assert_close(float(drift_11b) * 100.0, 4.761904762, 1e-7, "8E1 max total drift %")

    # Time-domain bit-sampling simulation check for 8N1
    for eps in (-0.052, 0.0, +0.052):
        t_rx = 1.0 * (1.0 + eps)
        t_stop_samp = 9.5 * t_rx
        assert 9.0 < t_stop_samp < 10.0, f"Stop bit missed at eps={eps}: t={t_stop_samp}"
    for eps in (-0.055, +0.055):
        t_rx = 1.0 * (1.0 + eps)
        t_stop_samp = 9.5 * t_rx
        assert not (9.0 < t_stop_samp < 10.0), f"Expected failure at eps={eps}"

    # D. Contoh & Latihan M01 UART checks
    # Contoh 1.1: 1200 bps 8N1 (120 B/s, 1000B=8.333s) vs 12-bit 2S+8D+1P+1St (100 B/s, 1000B=10.0s)
    assert_close(1200 / 10.0, 120.0, 1e-9, "Ex1.1 1200 8N1 B/s")
    assert_close(1000 * 10 / 1200.0, 8.333333, 1e-4, "Ex1.1 1000B 8N1 s")
    assert_close(1200 / 12.0, 100.0, 1e-9, "Ex1.1 1200 12b B/s")
    assert_close(1000 * 12 / 1200.0, 10.0, 1e-9, "Ex1.1 1000B 12b s")
    # Latihan 1.1: 19200 bps, 8O1 (11 bit/byte), 500 bytes
    assert_close(1e6 / 19200.0, 52.083333, 1e-4, "Lat1.1 Tb us")
    assert_close(500 * 11 / 19200.0 * 1e3, 286.458333, 1e-3, "Lat1.1 500B ms")
    assert_close(0.5 / 10.5 * 100.0, 4.761905, 1e-4, "Lat1.1 drift %")

    print(
        f"  PASS UART: 8N1 max drift = +/-{float(max_period_drift)*100:.2f}% total "
        f"(+/-{float(max_period_drift/2)*100:.2f}% per node; 16x oversample = {float(drift_16x)*100:.2f}%)"
    )


def verify_i2c_pullup_and_level_shifter() -> None:
    print("[2] Memeriksa penurunan pull-up I2C dan level converter MOSFET...")
    # A. Exact exponential charging derivation:
    # vC(t) = Vcc * (1 - exp(-t/(Rp*Cbus)))
    # t1 at 0.3*Vcc: exp(-t1/tau) = 0.7 -> t1 = tau * ln(10/7)
    # t2 at 0.7*Vcc: exp(-t2/tau) = 0.3 -> t2 = tau * ln(10/3)
    # tr = t2 - t1 = tau * ln(7/3)
    ln_factor = math.log(7.0 / 3.0)
    assert_close(ln_factor, 0.847297860387, 1e-10, "ln(7/3)")
    assert abs(ln_factor - 0.8473) < 2.2e-6

    # Check direct evaluation of RC charging formula
    def vc_norm(t_over_tau: float) -> float:
        return 1.0 - math.exp(-t_over_tau)

    t1_norm = math.log(1.0 / 0.7)
    t2_norm = math.log(1.0 / 0.3)
    assert_close(vc_norm(t1_norm), 0.3, 1e-12, "vC(t1) = 0.3 Vcc")
    assert_close(vc_norm(t2_norm), 0.7, 1e-12, "vC(t2) = 0.7 Vcc")
    assert_close(t2_norm - t1_norm, ln_factor, 1e-12, "t2 - t1 = ln(7/3)*tau")

    # B. Standard-mode (100 kHz, tr_max = 1000 ns) & Fast-mode (400 kHz, tr_max = 300 ns)
    # Typical UM10204 specs: Vol_max = 0.4 V, Iol_max = 3 mA
    specs = [
        ("Standard 3.3V, 100pF", 3.3, 0.4, 3e-3, 1000e-9, 100e-12),
        ("Standard 3.3V, 200pF", 3.3, 0.4, 3e-3, 1000e-9, 200e-12),
        ("Fast 3.3V, 100pF", 3.3, 0.4, 3e-3, 300e-9, 100e-12),
        ("Fast 3.3V, 200pF", 3.3, 0.4, 3e-3, 300e-9, 200e-12),
        ("Fast 5.0V, 150pF", 5.0, 0.4, 3e-3, 300e-9, 150e-12),
    ]
    for name, vcc, vol, iol, tr_max, cbus in specs:
        rp_min = (vcc - vol) / iol
        rp_max_exact = tr_max / (ln_factor * cbus)
        rp_max_08473 = tr_max / (0.8473 * cbus)
        assert rp_min < rp_max_exact, f"No valid resistor window for {name}"
        assert abs(rp_max_exact - rp_max_08473) / rp_max_exact < 3e-5
        print(
            f"  I2C [{name}]: Rp,min = {rp_min:.1f} Ohm, "
            f"Rp,max = {rp_max_exact/1e3:.2f} kOhm (0.8473: {rp_max_08473/1e3:.2f} kOhm)"
        )

    # D. Resistive dividers (Slide BLC #3: 10k/20k & Slide 230 #23 ST7789: 2.2k/3.3k)
    assert_close(5.0 * 20.0 / (10.0 + 20.0), 3.333333, 1e-4, "BLC resistive divider 5V -> 3.33V")
    assert_close(5.0 * 3.3 / (2.2 + 3.3), 3.0, 1e-9, "ST7789 resistive divider 5V -> 3.0V")

    # E. Bidirectional MOSFET Level Converter (3.3V <-> 5V, BSS138) across 3 states
    v_l = 3.3
    v_h = 5.0
    r1 = 10_000.0
    r2 = 10_000.0
    v_th = 1.5     # BSS138 max threshold (Slide BLC #4: 0.8..1.5 V, typ 1.3 V)
    rds_on = 6.0   # BSS138 max at Vgs=4.5V (Slide BLC #4: 3.5 Ohm @ 10V, 6.0 Ohm @ 4.5V)
    v_f = 0.8      # body diode V_SD (Slide BLC #4: 0.8..1.4 V)

    # State 1: Idle (both HIGH)
    v_lv_1, v_hv_1 = v_l, v_h
    v_gs_1 = v_l - v_lv_1
    v_ak_1 = v_lv_1 - v_hv_1  # body diode anode (LV) - cathode (HV)
    assert_close(v_gs_1, 0.0, 1e-12, "State 1 Vgs")
    assert v_gs_1 < v_th
    assert_close(v_ak_1, -1.7, 1e-12, "State 1 Vak")  # reverse-biased

    # State 2: LV pulls LOW (V_LV = 0 V)
    v_lv_2 = 0.0
    v_gs_2 = v_l - v_lv_2
    assert_close(v_gs_2, 3.3, 1e-12, "State 2 Vgs")
    assert v_gs_2 > v_th
    i_hv_2 = v_h / (r2 + rds_on)
    v_hv_2 = i_hv_2 * rds_on
    assert_close(i_hv_2 * 1e3, 0.5, 1e-3, "State 2 I_R2 mA")
    assert v_hv_2 < 0.005  # ~1.75 mV

    # State 3: HV pulls LOW (V_HV = 0 V)
    # Initial conduction via body diode pulls Vs -> V_HV + Vf = 0.8 V -> Vgs = 3.3 - 0.8 = 2.5 V > Vth
    v_s_init = v_f
    v_gs_init = v_l - v_s_init
    assert_close(v_gs_init, 2.5, 1e-12, "State 3 initial Vgs")
    assert v_gs_init > v_th
    # Once MOSFET channel turns ON, current flows through R1 and Rds_on (body diode bypassed)
    i_lv_3 = v_l / (r1 + rds_on)
    v_lv_3 = i_lv_3 * rds_on
    assert_close(i_lv_3 * 1e3, 0.33, 1e-3, "State 3 I_R1 mA")
    assert v_lv_3 < 0.005  # ~1.15 mV
    # Contoh 1.2: 3.3V, 150 pF (Standard vs Fast) + Latihan 1.2: 5.0V, 200 pF Fast + Ex 1.5: 3.3V, 80pF
    rp_min_33 = (3.3 - 0.4) / 3e-3
    rp_max_f150 = 300e-9 / (0.8473 * 150e-12)
    rp_max_s150 = 1000e-9 / (0.8473 * 150e-12)
    assert_close(rp_min_33, 966.6667, 0.1, "Ex1.2 Rp,min")
    assert_close(rp_max_f150 / 1e3, 2.3604, 0.01, "Ex1.2 Rp,max Fast 150pF")
    assert_close(rp_max_s150 / 1e3, 7.8681, 0.01, "Ex1.2 Rp,max Std 150pF")
    assert_close(0.8473 * 2200 * 150e-12 * 1e9, 279.609, 0.1, "Ex1.2 tr at 2.2k")
    assert_close(0.8473 * 4700 * 150e-12 * 1e9, 597.3465, 0.2, "Ex1.2 tr at 4.7k")
    assert_close(0.8473 * 10000 * 150e-12 * 1e9, 1270.95, 0.2, "Ex1.2 tr at 10k fails 1000ns")
    assert_close((3.3 - 0.4) / 2200 * 1e3, 1.3182, 0.01, "Ex1.2 Iol at 2.2k mA")

    # Latihan 1.2: 5.0V, Vol=0.4V, Iol=3mA, Cbus=200pF, Fast 400kHz
    rp_min_50 = (5.0 - 0.4) / 3e-3
    rp_max_f200 = 300e-9 / (0.8473 * 200e-12)
    assert_close(rp_min_50, 1533.333, 0.1, "Lat1.2 Rp,min 5V")
    assert_close(rp_max_f200 / 1e3, 1.7703, 0.01, "Lat1.2 Rp,max 200pF")
    assert rp_min_50 < 1600.0 < rp_max_f200

    # Latihan 1.3: V_L = 1.8 V with BSS138 (Vsd=0.8V, Vth_max=1.5V) -> Vgs=1.0V < 1.5V
    assert_close(1.8 - 0.8, 1.0, 1e-12, "Lat1.3 1.8V Vgs insufficient for BSS138")

    # Ex 1.5 I2C segment: 3.3V, Cbus=80pF, 100kHz, Rp=4.7k
    assert_close(1000e-9 / (0.8473 * 80e-12) / 1e3, 14.7527, 0.02, "Ex1.5 Rp,max 80pF")
    assert_close(0.8473 * 4700 * 80e-12 * 1e9, 318.5848, 0.2, "Ex1.5 tr at 4.7k 80pF")

    print(
        f"  PASS Level Shifter: State1(Vgs={v_gs_1:.1f}V, Vak={v_ak_1:.1f}V), "
        f"State2(Vgs={v_gs_2:.1f}V, Vhv={v_hv_2*1e3:.2f}mV), "
        f"State3(Vgs_init={v_gs_init:.1f}V -> Vlv={v_lv_3*1e3:.2f}mV)"
    )


def verify_spi() -> None:
    print("[3] Memeriksa kalkulasi SPI...")
    # Clock period & burst transfer timing
    for f_mhz, n_cmd, n_data, t_cs_setup_ns, t_cs_hold_ns in [
        (1.0, 1, 6, 100.0, 100.0),    # e.g. 6-byte IMU burst at 1 MHz
        (4.0, 1, 6, 100.0, 100.0),    # e.g. 6-byte IMU burst at 4 MHz
        (10.0, 1, 256, 50.0, 50.0),   # e.g. 256-byte flash page read at 10 MHz
        (20.0, 4, 512, 50.0, 50.0),   # e.g. 4-byte cmd+addr + 512-byte read at 20 MHz
    ]:
        t_sclk_us = 1.0 / f_mhz
        total_bits = 8 * (n_cmd + n_data)
        t_data_us = total_bits * t_sclk_us
        t_total_us = t_data_us + (t_cs_setup_ns + t_cs_hold_ns) / 1000.0
        eff_kBps = (n_data / t_total_us) * 1e3
        print(
            f"  SPI {f_mhz:.0f} MHz ({n_cmd}+{n_data} B): T_sclk={t_sclk_us*1e3:.0f} ns, "
            f"T_total={t_total_us:.2f} us, payload={eff_kBps:.1f} kB/s"
        )
    # Exact check for Contoh 1.3: 4 MHz, 1 cmd + 6 data bytes, 100 ns setup + 100 ns hold -> 14.2 us
    assert_close(56 * (1.0 / 4.0) + 0.2, 14.2, 1e-9, "SPI 4MHz 7-byte burst")
    # Latihan 1.4: Mode 3, 8 MHz, 1 cmd + 16 data bytes, 200 ns CS overhead -> 17.2 us
    assert_close(17 * 8 * (1.0 / 8.0) + 0.2, 17.2, 1e-9, "Lat1.4 SPI 8MHz 17-byte burst")
    assert_close(16.0 / 17.2 * 1e3, 930.2326, 0.1, "Lat1.4 SPI payload kB/s")


def verify_rs485_1km() -> None:
    print("[4] Memeriksa kalkulasi RS-485 1 km...")
    length_m = 1000.0
    # Twisted pair velocity factor ~ 0.66c (tau_prop ~ 5.05 ns/m; standard engineering 5 ns/m)
    c0 = 299_792_458.0
    vf = 0.66
    v_prop = vf * c0
    t_prop_exact_us = (length_m / v_prop) * 1e6
    assert 4.8 <= t_prop_exact_us <= 5.2, f"Unexpected prop delay: {t_prop_exact_us}"
    # Standard 5 ns/m approximation -> 5.0 us one-way, 10.0 us round-trip
    t_prop_1km_us = 5.0
    t_rtt_us = 2.0 * t_prop_1km_us
    assert t_rtt_us == 10.0

    # Termination: 120 Ohm at BOTH ends -> Req = 120 || 120 = 60 Ohm
    r_term = 120.0
    r_eq = (r_term * r_term) / (r_term + r_term)
    assert r_eq == 60.0

    # EIA-485 minimum differential output Vod_min = 1.5 V across 54-60 Ohm load
    # Plus 24 AWG twisted pair DC resistance (~84.2 Ohm/km per wire -> ~168.4 Ohm loop)
    i_term_min_mA = (1.5 / r_eq) * 1e3  # 25.0 mA at driver across ideal 60 Ohm
    assert_close(i_term_min_mA, 25.0, 1e-9, "I_term at Vod=1.5V, Req=60 Ohm")
    # With 5 V MAX485 unloaded Vod ~ 3.3 V -> across 60 Ohm: 55 mA; with 1 km 24 AWG loop (~168 Ohm)
    # Far-end parallel load: R_loop + R_term = 168.4 + 120 = 288.4 Ohm, in parallel with near-end 120 Ohm:
    r_loop_24awg = 168.4
    r_far_branch = r_loop_24awg + r_term
    r_driver_load = (r_term * r_far_branch) / (r_term + r_far_branch)
    # Voltage divider to far-end 120 Ohm resistor:
    far_end_ratio = r_term / r_far_branch
    # Even with Vod = 2.5 V, far-end differential voltage = 2.5 * (120 / 288.4) = 1.04 V >> 200 mV threshold!
    v_far = 2.5 * far_end_ratio
    assert v_far > 0.2, f"Far-end voltage below RS-485 200 mV receiver threshold: {v_far}"

    # Common-mode range check: -7 V to +12 V
    v_cm_min, v_cm_max = -7.0, 12.0
    assert v_cm_max - v_cm_min == 19.0

    # Polling cycle budget example for 1 km sensor-to-LCD system (at 9600 bps, 8N1)
    # Suppose Request frame = 6 bytes, turnaround >= 1 ms, Response frame = 10 bytes, prop = 5 us each way
    baud = 9600.0
    t_byte_ms = (10.0 / baud) * 1e3  # 1.04167 ms/byte
    t_req_ms = 6 * t_byte_ms
    t_resp_ms = 10 * t_byte_ms
    t_turnaround_ms = 1.0
    t_prop_ms = t_prop_1km_us / 1e3  # 0.005 ms
    t_cycle_ms = t_req_ms + t_resp_ms + 2 * t_turnaround_ms + 2 * t_prop_ms
    max_poll_hz = 1000.0 / t_cycle_ms
    assert t_cycle_ms < 20.0
    assert_close(t_cycle_ms, 18.6767, 0.01, "Ex1.4 RS485 9600 cycle ms")
    # At 10 Hz polling (100 ms period), bus utilization = 18.68%
    assert_close(t_cycle_ms / 100.0 * 100.0, 18.6767, 0.01, "Ex1.4 utilization %")

    # Latihan 1.5: 115200 bps, 12B frame + 0.5 ms turnaround, 100 frames/s
    t_frame_115k_ms = (12 * 10 / 115200.0) * 1e3
    t_slot_115k_ms = t_frame_115k_ms + 0.5 + 0.005
    assert_close(t_frame_115k_ms, 1.041667, 1e-4, "Lat1.5 12B frame at 115200 ms")
    assert_close(t_slot_115k_ms, 1.546667, 1e-4, "Lat1.5 slot ms")
    assert_close(100 * t_slot_115k_ms, 154.6667, 0.01, "Lat1.5 100 frames total ms")
    print(
        f"  PASS RS-485 1 km: t_prop~{t_prop_exact_us:.2f} us (5 us nom), Req=60 Ohm, "
        f"I_term(1.5V)={i_term_min_mA:.1f} mA, V_far(2.5V,24AWG)={v_far:.2f} V (>0.2 V), "
        f"poll cycle(6+10B @9600)={t_cycle_ms:.2f} ms ({max_poll_hz:.1f} Hz)"
    )


def main() -> None:
    verify_uart()
    verify_i2c_pullup_and_level_shifter()
    verify_spi()
    verify_rs485_1km()
    print("\nALL VERIFICATIONS PASSED.")


if __name__ == "__main__":
    main()
