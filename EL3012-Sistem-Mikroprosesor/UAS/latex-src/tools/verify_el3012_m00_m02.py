#!/usr/bin/env python3
"""
Numerical Verification Suite for EL3012 Modules 00 & 02.

Verifies every quantitative equation, circuit design, timing calculation,
RF Friis link budget, LoRa time-on-air, and IoT battery budget used across:
  - modul-00.tex (ESP32 architecture, memory, GPIO DC interface, ADC/DAC, Op-Amp, Timers)
  - modul-02.tex (Bluetooth/BLE, Wi-Fi STA/AP, HTTP GET/POST, 1 km wireless IoT design)
"""
import math
import sys


def verify_m00_memory_and_power() -> None:
    """Verify endianness, internal memory sizes, and cyclic sleep battery life."""
    val = 0x12345678
    le_bytes = list(val.to_bytes(4, "little"))
    be_bytes = list(val.to_bytes(4, "big"))
    assert le_bytes == [0x78, 0x56, 0x34, 0x12]
    assert be_bytes == [0x12, 0x34, 0x56, 0x78]

    # Example: 1000 mAh battery, 1 s active @ 120 mA, 59 s Deep-Sleep ULP @ 150 uA
    cap_mah = 1000.0
    i_avg_ma = (1.0 * 120.0 + 59.0 * 0.150) / 60.0
    hours = cap_mah / i_avg_ma
    days = hours / 24.0
    assert abs(i_avg_ma - 2.1475) < 1e-4
    assert abs(hours - 465.6577) < 0.05
    assert abs(days - 19.40) < 0.05
    print(f"  PASS M00 Memory/Power: LE={ [hex(b) for b in le_bytes] }, "
          f"I_avg={i_avg_ma:.4f} mA -> {hours:.1f} jam ({days:.2f} hari)")


def verify_m00_gpio_interfaces() -> None:
    """Verify GPIO DC limits, 4 V series LED BJT switch, 10 V divider, and MOSFET load."""
    vdd = 3.3
    vih_min = 0.75 * vdd
    vil_max = 0.25 * vdd
    voh_min = 0.80 * vdd
    vol_max = 0.10 * vdd
    assert abs(vih_min - 2.475) < 1e-6
    assert abs(vil_max - 0.825) < 1e-6
    assert abs(voh_min - 2.64) < 1e-6
    assert abs(vol_max - 0.33) < 1e-6

    # 1. Kisi-kisi Bab 3: LED seri 4 V @ 10 mA on ESP32 (3.3 V cannot drive directly!)
    # Low-side NPN BC337 on 5.0 V external rail (beta_min = 100, Vce_sat = 0.2 V, Vbe_sat = 0.7 V)
    v_led = 4.0
    i_led_target = 0.010
    v_sup = 5.0
    v_ce_sat = 0.2
    v_be_sat = 0.7
    beta_min = 100.0
    r_c_exact = (v_sup - v_led - v_ce_sat) / i_led_target
    r_c_std = 82.0  # E24 closest >= 80 Ohm
    i_c_actual = (v_sup - v_led - v_ce_sat) / r_c_std
    i_b_min = i_c_actual / beta_min
    r_b_max_5x = (vdd - v_be_sat) / (5.0 * i_b_min)
    r_b_std = 2200.0  # Matching slide 04-631
    i_b_actual = (vdd - v_be_sat) / r_b_std
    assert abs(r_c_exact - 80.0) < 1e-6
    assert abs(i_c_actual * 1e3 - 9.756) < 0.01
    assert i_b_actual < 0.040
    assert (i_c_actual / i_b_actual) < beta_min / 5.0  # Deep forced saturation

    # 2. High-current load: 12 V, 2.0 A solenoid/motor switched by logic-level NMOS (Rds_on = 0.05 Ohm)
    i_load = 2.0
    r_ds_on = 0.05
    p_mos = (i_load ** 2) * r_ds_on
    assert abs(p_mos - 0.20) < 1e-6

    # 3. Kisi-kisi Bab 3: 10 V digital input -> ESP32 GPIO
    r1_10v, r2_10v = 22000.0, 10000.0
    v_pin_10v = 10.0 * r2_10v / (r1_10v + r2_10v)
    assert vih_min < v_pin_10v < vdd  # 3.125 V cleanly in [2.475, 3.30] V
    # Check slide 04-632 12 V divider (1k / 470 Ohm -> 3.84 V, safe for 5 V AVR, exceeds ESP32 3.6 V!)
    v_slide_12v = 12.0 * 470.0 / (1000.0 + 470.0)
    assert v_slide_12v > 3.6
    # Safe 12 V ESP32 divider (33k / 10k -> 2.791 V)
    v_esp_12v = 12.0 * 10000.0 / (33000.0 + 10000.0)
    assert vih_min < v_esp_12v < vdd

    print(f"  PASS M00 GPIO: LED4V(Rc={r_c_std:.0f} Ohm, Ic={i_c_actual*1e3:.2f} mA, "
          f"Ib={i_b_actual*1e3:.2f} mA), 10V_div={v_pin_10v:.3f} V, 12V_slide={v_slide_12v:.2f} V (>3.6V!), "
          f"12V_esp32={v_esp_12v:.2f} V")


def verify_m00_adc_dac_opamp_timer() -> None:
    """Verify ADC/DAC quantization, +/-10 V to 0-3.3 V Op-Amp conditioning, LPF, and Timers."""
    # ADC 12-bit ESP32 & 10-bit ATmega
    q_esp_33 = 3.3 / 4096.0
    q_esp_11 = 1.1 / 4096.0
    q_avr_50 = 5.0 / 1024.0
    assert abs(q_esp_33 * 1e3 - 0.80566) < 0.001
    assert abs(q_esp_11 * 1e3 - 0.26855) < 0.001
    assert abs(q_avr_50 * 1e3 - 4.8828) < 0.001

    # DAC 8-bit ESP32 (0..255)
    dac_step = 3.3 / 255.0
    v_dac_200 = 3.3 * 200.0 / 255.0
    assert abs(dac_step * 1e3 - 12.941) < 0.01
    assert abs(v_dac_200 - 2.5882) < 0.001

    # Op-Amp Signal Conditioning (05-702 3-stage): Vin in [-10 V, +10 V] -> Vout in [0.15 V, 3.15 V]
    r1 = 10000.0
    rf1 = 1500.0  # Gain = -0.15
    v_off = -1.65  # IC2 buffered negative offset from -12 V pot
    for vin, expected_vout in [(-10.0, 0.15), (0.0, 1.65), (10.0, 3.15)]:
        v1 = -(rf1 / r1) * vin
        vout = -(v1 + v_off)  # IC3 R2 = R3 = R4 = 10k
        assert abs(vout - expected_vout) < 1e-9
        assert 0.0 <= vout <= 3.3

    # Check inverse DAC reconstruction: V_dac in [0, 3.3 V] -> Vout in [-10 V, +10 V]
    # Using Vout = (20 / 3.3) * (V_dac - 1.65)
    gain_inv = 20.0 / 3.3
    assert abs(gain_inv - 6.0606) < 0.001
    assert abs(gain_inv * (0.0 - 1.65) - (-10.0)) < 1e-6
    assert abs(gain_inv * (3.3 - 1.65) - 10.0) < 1e-6

    # Anti-aliasing LPF: f_max = 10 kHz -> f_s >= 40 kHz (T_s = 25 us), f_c = 1/(2*pi*R*C)
    r_lpf, c_lpf = 1600.0, 10e-9
    fc_lpf = 1.0 / (2.0 * math.pi * r_lpf * c_lpf)
    assert abs(fc_lpf - 9947.2) < 1.0  # ~9.95 kHz

    # Hardware Timer ESP32 (80 MHz APB)
    f_apb = 80_000_000
    pre = 80
    f_cnt = f_apb / pre
    assert f_cnt == 1_000_000
    alarm_1hz = int(f_cnt * 1.0)
    alarm_40khz = int(f_cnt / 40_000)
    assert alarm_1hz == 1_000_000
    assert alarm_40khz == 25

    print(f"  PASS M00 ADC/DAC/OpAmp/Timer: Q_12b={q_esp_33*1e3:.4f} mV, DAC(200)={v_dac_200:.3f} V, "
          f"OpAmp([-10,10]->[0.15,3.15]V), fc_LPF={fc_lpf/1e3:.2f} kHz, Timer(40kHz alarm={alarm_40khz})")


def fspl_db(dist_m: float, freq_hz: float) -> float:
    """Compute Free-Space Path Loss (dB)."""
    c = 2.99792458e8
    return 20.0 * math.log10(4.0 * math.pi * dist_m * freq_hz / c)


def lora_toa_ms(sf: int, bw_hz: float, payload_bytes: int, cr: int = 1,
                preamble_sym: int = 8, crc: int = 1, ih: int = 0) -> float:
    """Exact Semtech SX1276/SX1278 LoRa Time-on-Air in milliseconds (AN1200.13)."""
    t_sym = (2 ** sf) / bw_hz
    t_preamble = (preamble_sym + 4.25) * t_sym
    de = 1 if (t_sym * 1000.0 > 16.0) else 0
    num = 8 * payload_bytes - 4 * sf + 28 + 16 * crc - 20 * ih
    den = 4 * (sf - 2 * de)
    n_payload = 8 + max(math.ceil(num / den) * (cr + 4), 0)
    return (t_preamble + n_payload * t_sym) * 1000.0


def verify_m02_wireless_and_iot() -> None:
    """Verify 1 km RF link budgets (Wi-Fi vs BLE vs LoRa), LoRa ToA, and battery life."""
    d_km = 1000.0
    fspl_wifi = fspl_db(d_km, 2.4e9)
    fspl_lora433 = fspl_db(d_km, 433e6)
    fspl_lora920 = fspl_db(d_km, 920e6)
    assert abs(fspl_wifi - 100.05) < 0.1
    assert abs(fspl_lora433 - 85.18) < 0.1
    assert abs(fspl_lora920 - 91.72) < 0.1

    # Link budgets with typical ESP32 (+19.5 dBm TX, -93 dBm 11b/g RX, 0 dBi PCB) vs LoRa (+20 dBm, 2 dBi each)
    rx_wifi = 19.5 + 0.0 + 0.0 - fspl_wifi
    margin_wifi = rx_wifi - (-93.0)  # ~12.4 dB (too thin for non-LOS / Fresnel over 1 km!)
    rx_lora920 = 20.0 + 2.0 + 2.0 - fspl_lora920
    margin_lora_sf7 = rx_lora920 - (-123.0)
    margin_lora_sf12 = rx_lora920 - (-137.0)
    assert 10.0 < margin_wifi < 15.0
    assert margin_lora_sf7 > 50.0
    assert margin_lora_sf12 > 65.0

    # BLE 1 km check (2.4 GHz, +4 dBm TX max typical, -97 dBm LE RX -> 101 dB budget -> 0.95 dB margin!)
    rx_ble = 4.0 - fspl_wifi
    margin_ble = rx_ble - (-97.0)
    assert margin_ble < 2.0

    # LoRa ToA for 12-byte sensor packet at BW = 125 kHz, CR = 4/5
    toa_sf7 = lora_toa_ms(sf=7, bw_hz=125e3, payload_bytes=12)
    toa_sf10 = lora_toa_ms(sf=10, bw_hz=125e3, payload_bytes=12)
    toa_sf12 = lora_toa_ms(sf=12, bw_hz=125e3, payload_bytes=12)
    assert abs(toa_sf7 - 41.216) < 0.05
    assert abs(toa_sf10 - 288.768) < 0.05
    assert abs(toa_sf12 - 1155.072) < 0.05

    # IoT Battery budget: 2000 mAh cell, sending 1 packet every 60 s
    # Wi-Fi HTTP POST: 3.0 s awake/assoc/TX @ 120 mA avg + 57.0 s deep-sleep @ 0.15 mA
    cap = 2000.0
    i_wifi = (3.0 * 120.0 + 57.0 * 0.15) / 60.0
    days_wifi = (cap / i_wifi) / 24.0
    # LoRa SF7: 0.10 s wake+ADC+SPI+TX @ 90 mA avg + 59.90 s deep-sleep @ 0.02 mA
    i_lora = (0.10 * 90.0 + 59.90 * 0.02) / 60.0
    days_lora = (cap / i_lora) / 24.0
    assert abs(i_wifi - 6.1425) < 0.01
    assert abs(days_wifi - 13.57) < 0.1
    assert abs(i_lora - 0.1700) < 0.01
    assert days_lora > 450.0

    print(f"  PASS M02 Wireless/IoT: FSPL_1km(WiFi={fspl_wifi:.2f} dB, margin={margin_wifi:.1f} dB; "
          f"LoRa920={fspl_lora920:.2f} dB, margin SF7={margin_lora_sf7:.1f} dB / SF12={margin_lora_sf12:.1f} dB); "
          f"ToA(12B,125kHz): SF7={toa_sf7:.2f}ms, SF10={toa_sf10:.2f}ms, SF12={toa_sf12:.2f}ms; "
          f"Battery(2Ah/60s): WiFi={days_wifi:.1f} hari, LoRa={days_lora:.1f} hari")


def main() -> None:
    print("[1] Memeriksa M00 Memori & Daya ESP32...")
    verify_m00_memory_and_power()
    print("[2] Memeriksa M00 Antarmuka GPIO Digital...")
    verify_m00_gpio_interfaces()
    print("[3] Memeriksa M00 ADC, DAC, Op-Amp, & Timer...")
    verify_m00_adc_dac_opamp_timer()
    print("[4] Memeriksa M02 Nirkabel, Link Budget 1 km, & IoT...")
    verify_m02_wireless_and_iot()
    print("\nALL M00 & M02 VERIFICATIONS PASSED.")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"VERIFICATION FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
