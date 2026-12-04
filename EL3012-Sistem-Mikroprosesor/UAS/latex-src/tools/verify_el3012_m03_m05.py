#!/usr/bin/env python3
"""Verifikasi matematis dan simulasi lengkap untuk EL3012 Modul 03, Modul 04, dan Modul 05.

Memeriksa seluruh penurunan rumus, simulasi penjadwalan RTOS/RMS, trace FSM dan dual-LED,
ketahanan memori NVS/Flash, anggaran waktu pulsa/ISR/PCNT, serta koefisien & respons filter
digital LTI (Bilinear Transform dan FIR circular buffer) sebelum dimasukkan ke dalam LaTeX.
"""
from fractions import Fraction
import math


def assert_close(a: float, b: float, tol: float = 1e-6, msg: str = "") -> None:
    err = abs(a - b)
    assert err <= tol, f"MISMATCH {msg}: {a} vs {b} (err={err})"


# ==============================================================================
# MODUL 03: FreeRTOS, Delay Jitter, Priority Inheritance, & Rate Monotonic (RMS)
# ==============================================================================
def liu_layland_bound(n: int) -> float:
    return n * (2.0 ** (1.0 / n) - 1.0)


def simulate_rm_schedule(tasks: list[tuple[str, float, float]], t_end: float, dt: float = 0.25):
    """Simulate preemptive Rate Monotonic scheduling over [0, t_end) with exact step dt.

    tasks: list of (name, period, exec_time). Implicit deadline d_i = p_i.
    Returns (timeline, missed_deadlines, cpu_idle_time).
    """
    # RM policy: shorter period -> higher priority (tie broken by original order)
    ordered = sorted(enumerate(tasks), key=lambda item: (item[1][1], item[0]))
    ordered_tasks = [item[1] for item in ordered]

    n_steps = int(round(t_end / dt))
    rem = [0.0] * len(ordered_tasks)
    next_release = [0.0] * len(ordered_tasks)
    cur_deadline = [ordered_tasks[i][1] for i in range(len(ordered_tasks))]
    missed = []
    timeline = []
    idle_time = 0.0

    for step in range(n_steps):
        t = step * dt
        # Check deadline misses & new job releases at time t
        for i, (name, p, c) in enumerate(ordered_tasks):
            if abs(t - cur_deadline[i]) < 1e-9 and t > 0:
                if rem[i] > 1e-9:
                    missed.append((name, t, rem[i]))
            if abs(t - next_release[i]) < 1e-9:
                rem[i] += c
                next_release[i] += p
                cur_deadline[i] = t + p

        # Pick highest-priority ready task
        chosen = None
        for i, (name, p, c) in enumerate(ordered_tasks):
            if rem[i] > 1e-9:
                chosen = i
                break

        if chosen is None:
            if timeline and timeline[-1][0] == "IDLE" and abs(timeline[-1][2] - t) < 1e-9:
                _, s_t, _ = timeline[-1]
                timeline[-1] = ("IDLE", s_t, t + dt)
            else:
                timeline.append(("IDLE", t, t + dt))
            idle_time += dt
        else:
            name = ordered_tasks[chosen][0]
            rem[chosen] -= dt
            if timeline and timeline[-1][0] == name and abs(timeline[-1][2] - t) < 1e-9:
                prev_name, s_t, _ = timeline[-1]
                timeline[-1] = (prev_name, s_t, t + dt)
            else:
                timeline.append((name, t, t + dt))

    # Final deadline check at t_end
    for i, (name, p, c) in enumerate(ordered_tasks):
        if abs(t_end - cur_deadline[i]) < 1e-9 and rem[i] > 1e-9:
            missed.append((name, t_end, rem[i]))

    return timeline, missed, idle_time


def rta_response_time(tasks: list[tuple[str, float, float]]) -> list[tuple[str, float, float, bool]]:
    """Exact Response Time Analysis (Joseph & Pandya) under Rate Monotonic priorities."""
    ordered = sorted(tasks, key=lambda item: item[1])
    results = []
    for i, (name, p_i, c_i) in enumerate(ordered):
        r = c_i
        while True:
            interference = sum(math.ceil(r / ordered[j][1]) * ordered[j][2] for j in range(i))
            r_next = c_i + interference
            if abs(r_next - r) < 1e-12:
                results.append((name, r, p_i, r <= p_i + 1e-12))
                break
            if r_next > p_i * 5:
                results.append((name, r_next, p_i, False))
                break
            r = r_next
    return results


def verify_modul_03() -> None:
    print("[M03] Memeriksa kalkulasi FreeRTOS, Jitter Delay, & Penjadwalan RMS...")

    # 1. vTaskDelay vs vTaskDelayUntil drift/jitter
    t2_ms = 20.0
    exec_times_ms = [5.0, 9.0, 5.0, 6.0, 8.0]
    t_delay_starts = [0.0]
    for t1 in exec_times_ms:
        t_delay_starts.append(t_delay_starts[-1] + t1 + t2_ms)
    # After 5 cycles, vTaskDelay drifts by sum(exec_times_ms) = 33 ms!
    assert_close(t_delay_starts[-1], 5 * t2_ms + sum(exec_times_ms), 1e-9, "vTaskDelay drift")
    assert_close(t_delay_starts[-1] - 5 * t2_ms, 33.0, 1e-9, "vTaskDelay cumulative jitter 33 ms")
    # vTaskDelayUntil keeps exact multiples of 20 ms because max(t1)=9 < 20
    assert max(exec_times_ms) < t2_ms
    t_until_starts = [k * t2_ms for k in range(len(exec_times_ms) + 1)]
    assert t_until_starts == [0.0, 20.0, 40.0, 60.0, 80.0, 100.0]

    # 2. Liu & Layland bounds
    expected_ll = {
        1: 1.000000,
        2: 0.828427,
        3: 0.779763,
        4: 0.756828,
        5: 0.743492,
        6: 0.734772,
    }
    for n, exp in expected_ll.items():
        assert_close(liu_layland_bound(n), exp, 1e-5, f"Liu-Layland n={n}")
    assert_close(math.log(2.0), 0.693147, 1e-5, "Liu-Layland limit ln(2)")

    # 3. Case A: Slide 11-03 #22 (T1(2, 0.5), T2(6, 2.0), T3(6, 1.75))
    case_a = [("T1", 2.0, 0.5), ("T2", 6.0, 2.0), ("T3", 6.0, 1.75)]
    mu_a = sum(Fraction(str(c)) / Fraction(str(p)) for _, p, c in case_a)
    assert mu_a == Fraction(7, 8)  # 0.875 > 0.7798
    assert float(mu_a) > liu_layland_bound(3)
    tl_a, missed_a, idle_a = simulate_rm_schedule(case_a, 6.0, dt=0.25)
    assert not missed_a, f"Case A unexpected miss: {missed_a}"
    assert_close(idle_a, 0.75, 1e-9, "Case A idle in H=6")
    assert tl_a == [
        ("T1", 0.0, 0.5),
        ("T2", 0.5, 2.0),
        ("T1", 2.0, 2.5),
        ("T2", 2.5, 3.0),
        ("T3", 3.0, 4.0),
        ("T1", 4.0, 4.5),
        ("T3", 4.5, 5.25),
        ("IDLE", 5.25, 6.0),
    ]

    # 4. Case B: Slide 11-03 #23 Failing RM (T1(5, 2), T2(7, 4))
    case_b = [("T1", 5.0, 2.0), ("T2", 7.0, 4.0)]
    mu_b = Fraction(2, 5) + Fraction(4, 7)
    assert mu_b == Fraction(34, 35)  # 0.9714
    tl_b, missed_b, _ = simulate_rm_schedule(case_b, 14.0, dt=1.0)
    assert missed_b and missed_b[0] == ("T2", 7.0, 1.0), f"Expected T2 miss at t=7: {missed_b}"
    rta_b = rta_response_time(case_b)
    assert rta_b[1][1] == 8.0 and not rta_b[1][3]  # R_2 = 8 > d_2 = 7

    # 5. Case C: UAS 2023 Q2 (Task 1: p=4, c=1; Task 2: p=3, c=2) -> t=0..20
    case_c = [("Task 1", 4.0, 1.0), ("Task 2", 3.0, 2.0)]
    mu_c = Fraction(1, 4) + Fraction(2, 3)
    assert mu_c == Fraction(11, 12)  # 0.9167 > 0.8284!
    assert float(mu_c) > liu_layland_bound(2)
    rta_c = rta_response_time(case_c)
    assert rta_c == [("Task 2", 2.0, 3.0, True), ("Task 1", 3.0, 4.0, True)]
    tl_c_h, missed_c_h, idle_c_h = simulate_rm_schedule(case_c, 12.0, dt=1.0)
    assert not missed_c_h, f"UAS 2023 unexpected miss in H=12: {missed_c_h}"
    assert_close(idle_c_h, 1.0, 1e-9, "UAS 2023 idle in H=12")
    tl_c_20, _, _ = simulate_rm_schedule(case_c, 20.0, dt=1.0)
    assert tl_c_20 == [
        ("Task 2", 0.0, 2.0),
        ("Task 1", 2.0, 3.0),
        ("Task 2", 3.0, 5.0),
        ("Task 1", 5.0, 6.0),
        ("Task 2", 6.0, 8.0),
        ("Task 1", 8.0, 9.0),
        ("Task 2", 9.0, 11.0),
        ("IDLE", 11.0, 12.0),
        ("Task 2", 12.0, 14.0),
        ("Task 1", 14.0, 15.0),
        ("Task 2", 15.0, 17.0),
        ("Task 1", 17.0, 18.0),
        ("Task 2", 18.0, 20.0),
    ]

    # 6. Case D: Guaranteed ESP32 Control Task Set (10ms/2ms, 20ms/5ms, 50ms/10ms)
    case_d = [("Control", 10.0, 2.0), ("Telemetry", 20.0, 5.0), ("Logger", 50.0, 10.0)]
    mu_d = Fraction(2, 10) + Fraction(5, 20) + Fraction(10, 50)
    assert mu_d == Fraction(13, 20)  # 0.65 <= 0.7798
    assert float(mu_d) <= liu_layland_bound(3)
    rta_d = rta_response_time(case_d)
    # R1=2, R2=7, R3: 10 + ceil(10/10)*2 + ceil(10/20)*5 = 17 -> 10 + 4 + 5 = 19 -> 10 + 4 + 5 = 19?
    # Check: r=10: 10 + 1*2 + 1*5 = 17; r=17: 10 + 2*2 + 1*5 = 19; r=19: 10 + 2*2 + 1*5 = 19!
    assert rta_d == [("Control", 2.0, 10.0, True), ("Telemetry", 7.0, 20.0, True), ("Logger", 19.0, 50.0, True)]

    print(
        f"  PASS M03: U_RM(2)={liu_layland_bound(2):.4f}, U_RM(3)={liu_layland_bound(3):.4f}, "
        f"UAS2023 mu={float(mu_c):.4f} (RTA={rta_c[1][1]:.0f}<=4, 0 misses), CaseA mu=0.875 (0 misses), CaseB mu=0.9714 (miss @t=7)"
    )


# ==============================================================================
# MODUL 04: Software Architectures, Dual-LED UAS 2025, FSM, & NVS Wear-Leveling
# ==============================================================================
def verify_modul_04() -> None:
    print("[M04] Memeriksa simulasi Dual-LED UAS 2025, Extended FSM, Toggle FSM, & NVS...")

    # 1. UAS 2025 Q2: LED1 (1s ON, 2s OFF -> T1=3s), LED2 (2s ON, 3s OFF -> T2=5s), t=0..20
    t1_on, t1_off = 1, 2
    t2_on, t2_off = 2, 3
    p1, p2 = t1_on + t1_off, t2_on + t2_off
    h_led = math.lcm(p1, p2)
    assert h_led == 15

    led1_seq = [1 if (t % p1) < t1_on else 0 for t in range(20)]
    led2_seq = [1 if (t % p2) < t2_on else 0 for t in range(20)]
    # Explicit verify for every second 0..19 (representing interval [t, t+1)):
    assert led1_seq == [1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]
    assert led2_seq == [1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0]
    # Note: both ON simultaneously at t in [0,1), [6,7), [15,16)
    both_on_t = [t for t in range(20) if led1_seq[t] == 1 and led2_seq[t] == 1]
    assert both_on_t == [0, 6, 15]
    # Notice periodicity repeats identically at t = 15 (15 mod 3 == 0, 15 mod 5 == 0)
    assert led1_seq[0:5] == led1_seq[15:20]
    assert led2_seq[0:5] == led2_seq[15:20]

    # 2. Extended FSM (10% duty cycle: 1 tick ON, 9 ticks OFF -> 2 states + count)
    state = "ON"
    count = 0
    efsm_out = []
    for _ in range(25):
        if state == "ON":
            efsm_out.append(1)
            state = "OFF"
            count = 0
        else:
            if count < 8:  # 1 tick at count=0..8 (total 9 OFF ticks: 0,1,2,3,4,5,6,7,8 -> 9 ticks!)
                efsm_out.append(0)
                count += 1
            else:
                efsm_out.append(0)
                state = "ON"
    # Wait: match exact Pak Waskita slide 13-300-FSM-intro p-6 Mealy action wording!
    # Slide p-6: from ON: true / out=0; count=0 -> OFF. From OFF: count < 9 / out=0; count++ -> OFF; count >= 9 / out=1 -> ON.
    # Let's trace Pak Waskita's exact Mealy FSM starting in state=ON (after init out=1):
    s = "ON"
    cnt = 0
    mealy_out = []
    for _ in range(20):
        if s == "ON":
            out = 0
            cnt = 0
            s = "OFF"
        else:
            if cnt < 9:
                out = 0
                cnt += 1
                s = "OFF"
            else:
                out = 1
                s = "ON"
        mealy_out.append(out)
    # Note: starting cnt=0 at ON->OFF with (cnt < 9) gives 1 (ON->OFF) + 9 (cnt=0..8) + 1 (cnt=9->ON) = 11 ticks!
    mealy_out_25 = []
    s = "ON"
    cnt = 0
    for _ in range(25):
        if s == "ON":
            out = 0
            cnt = 0
            s = "OFF"
        else:
            if cnt < 9:
                out = 0
                cnt += 1
                s = "OFF"
            else:
                out = 1
                s = "ON"
        mealy_out_25.append(out)
    assert mealy_out_25[10] == 1 and mealy_out_25[21] == 1  # period = 11 ticks if cnt=0 and cnt<9

    # Exact 10% duty cycle (10 ticks: 1 ON + 9 OFF) using Moore Extended FSM:
    # State=ON -> out=1, cnt=0, next=OFF; State=OFF -> out=0, if cnt<8: cnt++ else next=ON
    s_moore = "ON"
    cnt_m = 0
    moore_out = []
    for _ in range(30):
        if s_moore == "ON":
            moore_out.append(1)
            cnt_m = 0
            s_moore = "OFF"
        else:
            moore_out.append(0)
            if cnt_m < 8:
                cnt_m += 1
            else:
                s_moore = "ON"
    assert moore_out[:10] == [1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    assert sum(moore_out) == 3 and len(moore_out) == 30  # exact 10.0% duty (period = 10 ticks)

    # 3. 4-State Toggle FSM (Slide 13-300-FSM-simulasi): active-low button (IN=0 pressed, IN=1 released)
    # Sequence: idle(1,1), bounce(0,1,0,0), hold(0,0,0), release(1,1), second press(0,0,1)
    def run_toggle_fsm(inputs: list[int]):
        st = "STATE_OFF_A"
        outs = []
        states = []
        for inp in inputs:
            nxt = st
            if st == "STATE_OFF_A" and inp == 0:
                nxt = "STATE_OFF_B"
            elif st == "STATE_OFF_B" and inp == 1:
                nxt = "STATE_ON_A"
            elif st == "STATE_ON_A" and inp == 0:
                nxt = "STATE_ON_B"
            elif st == "STATE_ON_B" and inp == 1:
                nxt = "STATE_OFF_A"
            st = nxt
            out = 1 if st in ("STATE_ON_A", "STATE_ON_B") else 0
            outs.append(out)
            states.append(st)
        return outs, states

    # Clean debounced button waveform (sampled at 20 ms after RC/software debounce):
    # Press 1 held for 3 samples, released -> turns ON on release (OFF_B -> ON_A); Press 2 held -> turns OFF on release
    seq = [1, 1, 0, 0, 0, 1, 1, 0, 0, 1, 1]
    outs_t, states_t = run_toggle_fsm(seq)
    assert outs_t == [0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0]
    assert states_t[2] == "STATE_OFF_B" and states_t[5] == "STATE_ON_A" and states_t[9] == "STATE_OFF_A"

    # 4. NVS / EEPROM / Flash Wear-Leveling Math
    eeprom_endurance = 100_000  # ATmega328P typical cycles
    hours_at_1hz = eeprom_endurance / 3600.0
    assert_close(hours_at_1hz, 27.7778, 1e-3, "EEPROM burnout at 1 Hz write (hours)")

    # ESP32 NVS 4 KB page geometry (official Espressif NVS layout)
    page_bytes = 4096
    header_bytes = 32
    bitmap_bytes = 32
    entry_bytes = 32
    entries_per_page = (page_bytes - header_bytes - bitmap_bytes) // entry_bytes
    assert entries_per_page == 126
    # Suppose 20 KB NVS partition (5 pages = 4 active + 1 spare) storing 1 float parameter (1 entry per update)
    nvs_active_pages = 4
    effective_writes = nvs_active_pages * entries_per_page * eeprom_endurance
    assert effective_writes == 50_400_000
    years_at_1min_interval = effective_writes / (60.0 * 24.0 * 365.0)
    assert years_at_1min_interval > 95.0

    print(
        f"  PASS M04: Dual-LED H=15s both_on={both_on_t}, Moore 10% duty verified, "
        f"Toggle 4-state verified, EEPROM 1Hz={hours_at_1hz:.2f}h vs NVS={effective_writes:,} writes"
    )


# ==============================================================================
# MODUL 05: Pulse Counter, LTI Digital Filter (Bilinear + FIR), FSM, & IoT Node
# ==============================================================================
def verify_modul_05() -> None:
    print("[M05] Memeriksa kalkulasi Penghitung Pulsa, Filter Digital LTI, & IoT...")

    # 1. Pulse Counter Max Rate & CPU Load
    # Polling with T_loop = 5 ms -> max square wave < 1 / (2 * 5 ms) = 100 Hz
    t_loop_ms = 5.0
    f_max_poll = 1000.0 / (2.0 * t_loop_ms)
    assert_close(f_max_poll, 100.0, 1e-9, "Polling max freq at 5ms loop")

    # External Interrupt (ESP32 IRAM_ATTR ISR ~2.5 us)
    t_isr_us = 2.5
    f_sat_isr_khz = 1e3 / t_isr_us  # 400 kHz = 100% CPU
    f_20pct_isr_khz = 0.20 * f_sat_isr_khz  # 80 kHz @ 20% CPU
    assert_close(f_sat_isr_khz, 400.0, 1e-9, "ISR 100% saturation freq kHz")
    assert_close(f_20pct_isr_khz, 80.0, 1e-9, "ISR 20% CPU budget freq kHz")

    # Hardware PCNT on ESP32 (APB = 80 MHz)
    f_apb_hz = 80_000_000
    f_max_pcnt_hz = f_apb_hz // 2  # 40 MHz theoretical max pulse count rate
    assert f_max_pcnt_hz == 40_000_000
    max_filter_cycles = 1023
    t_glitch_max_us = (max_filter_cycles / f_apb_hz) * 1e6
    assert_close(t_glitch_max_us, 12.7875, 1e-4, "PCNT max glitch filter us")

    # 2. 4-Digit 7-Segment Common Anode Display Resistors (UAS 2022 Q4 style)
    vcc = 5.0
    vf_led = 2.0
    vce_sat = 0.2
    vbe_sat = 0.7
    i_seg = 0.015  # 15 mA per segment
    r_s_exact = (vcc - vce_sat - vf_led) / i_seg
    assert_close(r_s_exact, 186.6667, 1e-2, "7-seg Rs exact")
    # Choose standard E24 Rs = 220 Ohm -> I_seg = (5 - 0.2 - 2.0)/220 = 12.73 mA
    i_seg_220 = (vcc - vce_sat - vf_led) / 220.0
    assert_close(i_seg_220 * 1e3, 12.7273, 1e-3, "I_seg with 220 Ohm")
    i_digit_max = 8.0 * i_seg_220  # 8 segments (a..g + dp) ON simultaneously
    assert i_digit_max < 0.200  # < 200 mA PNP max collector current (101.8 mA)
    beta = 100.0
    overdrive = 3.0
    i_b_req = overdrive * (i_digit_max / beta)  # 3.055 mA
    r_b_max = (vcc - vbe_sat) / i_b_req
    assert_close(r_b_max, 1407.76, 0.5, "7-seg Rb with 3x overdrive")
    # Standard E24 Rb = 1.2 kOhm -> Ib = (5 - 0.7)/1200 = 3.58 mA < 40 mA GPIO limit

    # 3. Analog Front-End +-10V <-> 0..3.3V ESP32 (0..10 kHz, fs=40 kHz)
    f_max_sig = 10_000.0
    f_nyq_min = 2.0 * f_max_sig
    f_s = 40_000.0
    t_s_us = 1e6 / f_s
    assert f_s > f_nyq_min and t_s_us == 25.0
    # Op-amp scaling: [-10, +10] -> [0.15, 3.15] V (safe margin inside [0, 3.3] V)
    # V_out = G * V_in + V_off, G = 0.15, V_off = 1.65 V
    g_in = 0.15
    v_off_in = 1.65
    assert_close(g_in * (-10.0) + v_off_in, 0.15, 1e-9, "AFE min output V")
    assert_close(g_in * (+10.0) + v_off_in, 3.15, 1e-9, "AFE max output V")
    # 1st stage R1 = 10 kOhm, VR1 = 1.5 kOhm -> -0.15 * V_in; 2nd stage V_off = -1.65 V; 3rd summing stage -> +0.15*V_in + 1.65 V
    # Anti-aliasing filter attenuation at fold-back frequency f_alias = fs - fmax = 30 kHz (fc = 10 kHz)
    f_c = 10_000.0
    f_alias = f_s - f_max_sig  # 30 kHz
    atten_1st_db = -10.0 * math.log10(1.0 + (f_alias / f_c) ** 2)
    atten_4th_db = -10.0 * math.log10(1.0 + (f_alias / f_c) ** 8)
    assert_close(atten_1st_db, -10.0, 1e-9, "1st-order attenuation at 30 kHz (dB)")
    assert_close(atten_4th_db, -38.170, 0.01, "4th-order Butterworth attenuation at 30 kHz (dB)")
    # ZOH sinc droop at f = 10 kHz, fs = 40 kHz
    sinc_val = math.sin(math.pi * f_max_sig / f_s) / (math.pi * f_max_sig / f_s)
    sinc_db = 20.0 * math.log10(sinc_val)
    assert_close(sinc_db, -0.912, 0.01, "ZOH sinc droop at 10 kHz (dB)")

    # 4. Bilinear Transform LTI Filter (Slide 10-Filter-Digital-Bilinear-Transform)
    # H(s) = 10 / (s + 10), Ts = 0.01 s -> s = 200*(z-1)/(z+1)
    # H(z) = 10 / (200*(z-1)/(z+1) + 10) = (z+1)/(21z - 19) = (1/21 + (1/21)z^-1) / (1 - (19/21)z^-1)
    b0 = Fraction(1, 21)
    b1 = Fraction(1, 21)
    a1 = Fraction(19, 21)
    assert_close(float(b0), 0.047619, 1e-6, "Bilinear b0")
    assert_close(float(a1), 0.904762, 1e-6, "Bilinear a1")
    # Note slide rounds to 4 decimals: 0.0476 and 0.9048 (sum of steady-state gain = (0.0476*2)/(1-0.9048) = 1.0000!)
    assert_close((0.0476 + 0.0476) / (1.0 - 0.9048), 1.0, 1e-6, "Slide rounded DC gain = 1.0")

    # Simulate unit step response for n=0..15 (exact coefficients vs slide 4-dec coefficients)
    # Note: for step starting at n=0: x[n]=1 for n>=0, x[-1]=0, y[-1]=0
    y_exact = []
    y_slide = []
    x_prev_e = y_prev_e = 0.0
    x_prev_s = y_prev_s = 0.0
    for n in range(15):
        xn = 1.0
        ye = float(b0) * xn + float(b1) * x_prev_e + float(a1) * y_prev_e
        ys = 0.0476 * xn + 0.0476 * x_prev_s + 0.9048 * y_prev_s
        y_exact.append(ye)
        y_slide.append(ys)
        x_prev_e, y_prev_e = xn, ye
        x_prev_s, y_prev_s = xn, ys
    # At n=10 (t = 10*0.01 = 0.1 s = time constant tau), y should be close to 1 - exp(-1) = 0.6321
    # Note: at n=0 -> t=0, so t=0.1s is n=10 (or n=9 depending on 1-step start):
    # y_exact[9] = 0.6142, y_exact[10] = 0.6509 (brackets 0.6321!)
    assert 0.61 < y_exact[9] < 0.635 < y_exact[10] < 0.66
    # Frequency response at omega_c = 10 rad/s (analog cutoff) with pre-warping check
    ts = 0.01
    w = 10.0
    z_ejw = complex(math.cos(w * ts), math.sin(w * ts))
    h_ejw = (float(b0) + float(b1) / z_ejw) / (1.0 - float(a1) / z_ejw)
    assert_close(abs(h_ejw), 1.0 / math.sqrt(2.0), 1e-3, "Bilinear magnitude at wc=10 rad/s")
    assert_close(math.degrees(math.atan2(h_ejw.imag, h_ejw.real)), -45.0, 0.1, "Bilinear phase at wc")

    # 5. FIR 3-Tap Filter (UAS 2024 Q1) & Circular Buffer equivalence
    coeffs = [0.25, 0.50, 0.25]
    test_signal = [0.0, 1.0, 2.0, 4.0, 3.0, 1.0, 0.0, -2.0, -1.0, 0.0]

    # Method A: Shift-register variables (x0, x1, x2)
    x1_sr = x2_sr = 0.0
    out_sr = []
    for x0 in test_signal:
        y = coeffs[0] * x0 + coeffs[1] * x1_sr + coeffs[2] * x2_sr
        x2_sr = x1_sr
        x1_sr = x0
        out_sr.append(y)

    # Method B: Circular buffer (N=4 power-of-two ring buffer with mask & 3)
    buf_n = 4
    ring = [0.0] * buf_n
    head = 0
    out_cb = []
    for xn in test_signal:
        ring[head] = xn
        y = 0.0
        for k, ak in enumerate(coeffs):
            idx = (head - k) & (buf_n - 1)
            y += ak * ring[idx]
        head = (head + 1) & (buf_n - 1)
        out_cb.append(y)

    for a, b in zip(out_sr, out_cb):
        assert_close(a, b, 1e-12, "FIR shift-register vs circular buffer")

    # 6. Real-Time Execution Budget (ESP32 240 MHz @ fs = 40 kHz -> Ts = 25 us)
    # Typical worst-case budget inside Timer ISR:
    # Interrupt latency (~1.5 us) + ADC read via register/DMA (~2.0 us) + 16-tap FIR FPU (~0.5 us) + DAC write (~1.0 us) = 5.0 us
    t_exec_us = 1.5 + 2.0 + 0.5 + 1.0
    cpu_load_pct = (t_exec_us / t_s_us) * 100.0
    assert_close(t_exec_us, 5.0, 1e-9, "DSP ISR T_exec us")
    assert_close(cpu_load_pct, 20.0, 1e-9, "DSP ISR CPU load %")
    assert t_exec_us < t_s_us

    # 7. IoT Node Power & Latency Budget (M05 App 4)
    # Active Wi-Fi TX peak 240 mA + sensors/LED ~30 mA = 270 mA < 500 mA regulator rating (46% margin)
    i_peak_ma = 240.0 + 30.0
    assert i_peak_ma < 500.0

    print(
        f"  PASS M05: Polling={f_max_poll:.0f} Hz, ISR(20%)={f_20pct_isr_khz:.0f} kHz, PCNT={f_max_pcnt_hz/1e6:.0f} MHz | "
        f"Bilinear b0={float(b0):.4f}, a1={float(a1):.4f} (|H(j10)|={abs(h_ejw):.4f}) | "
        f"FIR circular buffer exact, T_exec={t_exec_us:.1f} us < Ts={t_s_us:.1f} us ({cpu_load_pct:.0f}%)"
    )


def verify_examples_and_exercises() -> None:
    print("[EX] Memeriksa angka seluruh Contoh & Latihan Mandiri M03--M05...")

    # M03 Ex 3.1: tick=1ms, t2=50ms, t1=4ms, 200 cycles
    assert_close(200 * (50.0 + 4.0) / 1000.0, 10.8, 1e-9, "Lat3.1 vTaskDelay total s")
    assert_close(200 * 50.0 / 1000.0, 10.0, 1e-9, "Lat3.1 vTaskDelayUntil total s")
    assert_close(200 * 4.0, 800.0, 1e-9, "Lat3.1 drift ms")

    # M03 Ex 3.2: 4 tasks x 2048 B stack + 4 * 368 B TCB
    ram_4_tasks = 4 * (2048 + 368)
    assert ram_4_tasks == 9664  # 9.44 KB << 520 KB ESP32, >> 2 KB ATmega328!

    # M03 Ex 3.3: Priority Inversion LP mutex 3ms, MP 8ms, HP 15ms -> wait 3+8=11ms vs 3ms
    assert 3 + 8 == 11

    # M03 Ex 3.4: 3 tasks (10, 3), (15, 4), (30, 6)
    ex34 = [("T1", 10.0, 3.0), ("T2", 15.0, 4.0), ("T3", 30.0, 6.0)]
    mu34 = Fraction(3, 10) + Fraction(4, 15) + Fraction(6, 30)
    assert mu34 == Fraction(23, 30)  # 0.7667 <= 0.7798
    assert float(mu34) <= liu_layland_bound(3)
    rta34 = rta_response_time(ex34)
    # T1: 3; T2: 4+3=7; T3: r=6 -> 6+3+4=13 -> 6+6+4=16 -> 6+6+8=20 -> 6+6+8=20!
    assert rta34 == [("T1", 3.0, 10.0, True), ("T2", 7.0, 15.0, True), ("T3", 20.0, 30.0, True)]

    # M03 Ex 3.5: (4, 2), (6, 3) -> mu = 1.0, yet T2 misses deadline at t=6!
    ex35 = [("T1", 4.0, 2.0), ("T2", 6.0, 3.0)]
    assert Fraction(2, 4) + Fraction(3, 6) == Fraction(1, 1)
    rta35 = rta_response_time(ex35)
    assert rta35[1] == ("T2", 7.0, 6.0, False)
    _, missed35, _ = simulate_rm_schedule(ex35, 12.0, dt=1.0)
    assert missed35 and missed35[0] == ("T2", 6.0, 1.0)

    # M04 Ex 4.1: Dual LED T1=4s (1s ON, 3s OFF), T2=6s (2s ON, 4s OFF) -> H=12s
    assert math.lcm(4, 6) == 12
    l1 = [1 if (t % 4) < 1 else 0 for t in range(12)]
    l2 = [1 if (t % 6) < 2 else 0 for t in range(12)]
    both41 = [t for t in range(12) if l1[t] == 1 and l2[t] == 1]
    assert both41 == [0]  # both ON only at [0,1) within H=12s

    # M04 Lat 4.1: T1=6s (2s ON, 4s OFF), T2=8s (3s ON, 5s OFF) -> H=24s
    assert math.lcm(6, 8) == 24
    la = [1 if (t % 6) < 2 else 0 for t in range(24)]
    lb = [1 if (t % 8) < 3 else 0 for t in range(24)]
    assert [t for t in range(24) if la[t] and lb[t]] == [0, 1, 18]

    # M04 Lat 4.2: Extended FSM 25% duty cycle with 12-tick period (3 ticks ON, 9 ticks OFF)
    assert 3 / 12 == 0.25

    # M04 Lat 4.4 / Ex 4.3: NVS wear-leveling: 3 params (96 B = 3 entries per commit),
    # 3 active pages (3*126 = 378 entries = 126 commits per erase cycle) * 100,000 erases = 12,600,000 commits
    commits_per_cycle = (3 * 126) // 3
    assert commits_per_cycle == 126
    total_commits = commits_per_cycle * 100_000
    assert total_commits == 12_600_000

    # M05 Ex 5.2: Max FIR taps N_max when T_s = 25 us, overhead T_ov = 4.5 us, 50 ns per tap MAC
    # 4.5 + 0.05 * N <= 25 -> N <= 410 taps; with 20% CPU budget (5.0 us total): 0.5 us -> 10 taps
    assert int((25.0 - 4.5) / 0.05) == 410
    assert int((5.0 - 4.5) / 0.05) == 10

    # M05 Lat 5.1: Pulse counter ISR 3.2 us, max 25% CPU -> f_max = 0.25 / 3.2 us = 78.125 kHz
    assert_close(0.25 / 3.2e-6 / 1e3, 78.125, 1e-6, "Lat5.1 max ISR freq kHz")

    # M05 Lat 5.2: Op-amp scaling [-5V, +5V] -> [0.3V, 3.0V] (G = 2.7/10 = 0.27, offset = 1.65V)
    assert_close(0.27 * (-5.0) + 1.65, 0.30, 1e-9, "Lat5.2 AFE min V")
    assert_close(0.27 * (+5.0) + 1.65, 3.00, 1e-9, "Lat5.2 AFE max V")

    # M05 Lat 5.3: Bilinear Transform H(s) = 20 / (s + 20) at Ts = 0.005 s (fs = 200 Hz)
    # s = 400*(z-1)/(z+1) -> H(z) = 20 / (400*(z-1)/(z+1) + 20) = (z+1) / (21z - 19)
    # Exact identical discrete coefficients b0 = b1 = 1/21 = 0.0476, a1 = 19/21 = 0.9048!
    assert_close(20.0 / (400.0 + 20.0), 1.0 / 21.0, 1e-12, "Lat5.3 b0")
    assert_close((400.0 - 20.0) / (400.0 + 20.0), 19.0 / 21.0, 1e-12, "Lat5.3 a1")

    # M05 Lat 5.4: 4-tap FIR y(k) = 0.1*x(k) + 0.4*x(k-1) + 0.4*x(k-2) + 0.1*x(k-3) for step input x=[1,1,1,1,1]
    h_fir = [0.1, 0.4, 0.4, 0.1]
    assert_close(sum(h_fir), 1.0, 1e-12, "Lat5.4 DC gain")
    step_y = [0.1, 0.5, 0.9, 1.0, 1.0]
    x_hist = [0.0] * 4
    for k in range(5):
        x_hist = [1.0] + x_hist[:3]
        yk = sum(c * v for c, v in zip(h_fir, x_hist))
        assert_close(yk, step_y[k], 1e-12, f"Lat5.4 step[{k}]")

    # M05 Lat 5.5: IoT node battery life 2000 mAh with deep-sleep 150 uA for 58 s + active Wi-Fi 180 mA avg for 2 s (per 60s)
    i_avg_ma = (180.0 * 2.0 + 0.150 * 58.0) / 60.0
    life_hours = 2000.0 / i_avg_ma
    life_days = life_hours / 24.0
    assert_close(i_avg_ma, 6.145, 1e-4, "Lat5.5 I_avg mA")
    assert_close(life_hours, 325.4679, 1e-2, "Lat5.5 battery hours")
    assert_close(life_days, 13.561, 1e-2, "Lat5.5 battery days")

    print("  PASS EX: Seluruh Contoh & Latihan M03--M05 terverifikasi eksak.")


def main() -> None:
    verify_modul_03()
    verify_modul_04()
    verify_modul_05()
    verify_examples_and_exercises()
    print("\nALL M03-M05 VERIFICATIONS PASSED.")


if __name__ == "__main__":
    main()
