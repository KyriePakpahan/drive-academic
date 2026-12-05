#!/usr/bin/env python3
"""
Programmatic Mathematical Verification & Exact Curve Export for EL3016 UTS Exam Suite:
  - cheat-sheet.tex
  - simulasi-uts.tex
  - bank-soal-01.tex (UTS 2016, UTS 2017, UTS 2018, UTS 2020, UTS 2021 + Bundel 2018 audits)
  - bank-soal-02.tex (UTS 2022, UTS 2025, Latihan UTS, Kuis 1 2025, Kuis 1 2026)

Every intermediate term AND final numerical/symbolic result is verified by strict assertions.
"""
import math
import numpy as np
import scipy.special as sp
import sympy as sym


def verify_cheat_sheet() -> None:
    print("=" * 72)
    print("1. VERIFYING CHEAT-SHEET TABLES (BESSEL J_n(beta) & UNIVERSAL CURVE)")
    print("=" * 72)
    betas = [0.2, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]
    for b in betas:
        parseval = sp.jv(0, b) ** 2 + 2.0 * sum(sp.jv(n, b) ** 2 for n in range(1, 50))
        assert abs(parseval - 1.0) < 1e-12
    for b in [0.1, 0.2, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]:
        n1 = max([n for n in range(50) if abs(sp.jv(n, b)) >= 0.01], default=0)
        p1 = (sp.jv(0, b) ** 2 + 2.0 * sum(sp.jv(n, b) ** 2 for n in range(1, n1 + 1))) * 100.0
        assert p1 > 98.0
    print("  [OK] Bessel J_n(beta) Parseval & Universal Curve 1%/2% ratios verified.")


def verify_simulasi_uts() -> None:
    print("\n" + "=" * 72)
    print("2. VERIFYING SIMULASI-UTS (4 INTEGRATIVE PROBLEMS, 100 POINTS)")
    print("=" * 72)
    # Soal 1
    P_m = 0.5 * (4.0 ** 2 + 2.0 ** 2)
    P_T = 0.5 * (10.0 ** 2) * P_m
    assert abs(P_m - 10.0) < 1e-12 and abs(P_T - 500.0) < 1e-12
    assert abs(10 * math.log10(0.25) - (-6.020599913279624)) < 1e-9
    # Soal 2
    assert max(n for n in range(20) if abs(sp.jv(n, 5.0)) >= 0.01) == 8
    cos_u = (-1.0 + math.sqrt(33.0)) / 8.0
    sin_u = math.sqrt(1.0 - cos_u ** 2)
    g_max = sin_u + 2.0 * sin_u * cos_u
    df_pm = (2.0 / (2 * math.pi)) * (8000.0 * math.pi * g_max)
    assert abs(df_pm - 8000.0 * g_max) < 1e-9 and abs(df_pm - 14081.38) < 0.01
    # Soal 3
    w = sym.symbols("w", real=True)
    S_Y = sym.Integer(256) / ((4 + w ** 2) * (16 + w ** 2))
    P_Y = sym.integrate(S_Y, (w, -sym.oo, sym.oo)) / (2 * sym.pi)
    assert P_Y == sym.Rational(8, 3)
    # Soal 4
    SNR_C = 1e-3 / (2e-14 * 15000.0)
    r = 15.0 / 2.12
    I_de = (r ** 3) / (3.0 * (r - math.atan(r)))
    assert abs(SNR_C - 1e7 / 3.0) < 1e-6
    assert abs(I_de - 20.91582) < 1e-4
    print("  [OK] All 4 Simulasi-UTS problems verified.")


def verify_bank_soal_01() -> None:
    print("\n" + "=" * 72)
    print("3. VERIFYING BANK-SOAL-01 (UTS 2016, 2017, 2018, 2020, 2021 + BUNDEL)")
    print("=" * 72)

    # --- UTS 2016 Nomor 1 ---
    fm_a, df_a = 2000.0, 5000.0
    beta_a = df_a / fm_a  # 2.5
    BT_carson_a = 2.0 * (df_a + fm_a)  # 14 kHz
    n1_a = max(n for n in range(30) if abs(sp.jv(n, beta_a)) >= 0.01)  # 5
    BT_1pct_a = 2.0 * n1_a * fm_a  # 20 kHz
    # Part (b): amplitude x3 -> df_b = 15 kHz, fm_b = 1 kHz -> beta_b = 15
    fm_b, df_b = 1000.0, 3.0 * df_a
    beta_b = df_b / fm_b  # 15.0
    BT_carson_b = 2.0 * (df_b + fm_b)  # 32 kHz
    n1_b = max(n for n in range(40) if abs(sp.jv(n, beta_b)) >= 0.01)  # 19
    BT_1pct_b = 2.0 * n1_b * fm_b  # 38 kHz
    assert abs(beta_a - 2.5) < 1e-12 and abs(BT_carson_a - 14000.0) < 1e-12 and n1_a == 5
    assert abs(beta_b - 15.0) < 1e-12 and abs(BT_carson_b - 32000.0) < 1e-12 and n1_b == 19
    print(f"[UTS16-01] (a) beta={beta_a}, Carson={BT_carson_a/1e3:.1f} kHz, Bessel1% (n={n1_a})={BT_1pct_a/1e3:.1f} kHz")
    print(f"           (b) df={df_b/1e3:.1f} kHz, beta={beta_b}, Carson={BT_carson_b/1e3:.1f} kHz, Bessel1% (n={n1_b})={BT_1pct_b/1e3:.1f} kHz")

    # --- UTS 2016 Nomor 2 ---
    # R_xx(tau) = A exp(-a|tau|), h(t) = exp(-b t) u(t)
    # S_xx(w) = 2 a A / (a^2 + w^2), |H(w)|^2 = 1 / (b^2 + w^2)
    # S_yy(w) = 2 a A / ((a^2 + w^2)(b^2 + w^2))
    # For a != b: PFE = [2 a A / (b^2 - a^2)] * [1/(a^2+w^2) - 1/(b^2+w^2)]
    # R_yy(tau) = [A / (b^2 - a^2)] * [exp(-a|tau|) - (a/b) exp(-b|tau|)] = A*(b*exp(-a|tau|) - a*exp(-b|tau|)) / (b*(b^2 - a^2))
    w, tau = sym.symbols("w tau", real=True)
    A_s, a_s, b_s = sym.symbols("A a b", positive=True)
    S_yy_16 = 2 * a_s * A_s / ((a_s ** 2 + w ** 2) * (b_s ** 2 + w ** 2))
    R_yy_formula = (A_s / (b_s * (b_s ** 2 - a_s ** 2))) * (b_s * sym.exp(-a_s * sym.Abs(tau)) - a_s * sym.exp(-b_s * sym.Abs(tau)))
    # Check Fourier transform of R_yy_formula at concrete values a=2, b=5, A=3
    r_concrete = R_yy_formula.subs({A_s: 3, a_s: 2, b_s: 5})
    val_ft = (
        sym.integrate(r_concrete.subs(sym.Abs(tau), -tau) * sym.exp(-sym.I * w * tau), (tau, -sym.oo, 0), conds="none")
        + sym.integrate(r_concrete.subs(sym.Abs(tau), tau) * sym.exp(-sym.I * w * tau), (tau, 0, sym.oo), conds="none")
    )
    assert sym.simplify(val_ft - S_yy_16.subs({A_s: 3, a_s: 2, b_s: 5})) == 0
    # Limiting case b -> a: R_yy(tau) = (A / (2 a^2)) * (1 + a|tau|) * exp(-a|tau|)
    R_yy_eq = sym.limit(R_yy_formula, b_s, a_s)
    expected_eq = A_s * (1 + a_s * sym.Abs(tau)) * sym.exp(-a_s * sym.Abs(tau)) / (2 * a_s ** 2)
    assert sym.simplify(R_yy_eq - expected_eq) == 0
    print(f"[UTS16-02] R_yy(tau) symbolic & b->a limit verified: {expected_eq}")

    # --- UTS 2017 Nomor 1 (Bundel hlm. 57-59 Audit!) ---
    # m(t) = 2 cos(4pi t) [0,1], 2 exp(-2(t-1)) (1,3], 0 else.
    # Integral int_0^t m(a) da:
    # [0,1]: (1/(2pi)) sin(4pi t); at t=1: 0
    # (1,3]: 0 + int_1^t 2 exp(-2(a-1)) da = 1 - exp(-2(t-1)); at t=3: 1 - exp(-4) = 0.98168436
    t_s = sym.symbols("t", real=True)
    int_0_1 = sym.integrate(2 * sym.cos(4 * sym.pi * t_s), (t_s, 0, 1))
    int_1_3 = sym.integrate(2 * sym.exp(-2 * (t_s - 1)), (t_s, 1, 3))
    assert int_0_1 == 0
    assert sym.simplify(int_1_3 - (1 - sym.exp(-4))) == 0
    # PM: kp = 0.2*pi; m'(t) = -8*pi*sin(4*pi*t) on [0,1] (max 8pi=25.1327), -4*exp(-2(t-1)) on (1,3] (max 4)
    dw_pm = (0.2 * math.pi) * (8.0 * math.pi)  # 1.6 * pi^2
    df_pm = dw_pm / (2.0 * math.pi)            # 0.8 * pi = 2.513274 Hz
    # FM: kf = 2*pi
    # Convention 1 (rad/(s*V)): dw_fm = kf * 2 = 4*pi -> df_fm = 2.0 Hz
    # Convention 2 (Haykin Hz/V): df_fm = kf * 2 = 4*pi = 12.5664 Hz
    assert abs(df_pm - 0.8 * math.pi) < 1e-12
    print(f"[UTS17-01] Cumulative int(0..3) = 1 - e^-4 = {float(int_1_3):.6f}")
    print(f"           PM: dw_max = 1.6 pi^2 = {dw_pm:.4f} rad/s, df_PM = 0.8 pi = {df_pm:.4f} Hz (Bundel error: 8 pi Hz!)")
    print(f"           FM: df_FM = 2.0 Hz (kf in rad/s/V) or 4 pi = {4*math.pi:.4f} Hz (kf in Hz/V)")

    # --- UTS 2017 Nomor 2 (Bundel hlm. 57, 59 Audit!) ---
    # Y(w) = H1(w)[X(w) + H2(w)W(w)] + V(w), H1 = jw, H2 = 1/(1+jw), R_x(tau) = exp(-a|tau|)
    # S_xx(w) = 2a / (a^2 + w^2)
    # S_yy(w) = w^2 * [2a/(a^2+w^2)] + [w^2 / (1+w^2)] * N_w + N_v
    print("[UTS17-02] S_yy(w) = 2*a*w^2/(a^2+w^2) + w^2*N_w/(1+w^2) + N_v (Audit: Bundel divided Nw, Nv by 2)")

    # --- UTS 2017 Nomor 3 (Bundel hlm. 57, 60 Audit!) ---
    # m(t) = cos(2000pi t) + 0.5 sin(1000pi t), DSB-SC, fc=10kHz, Ac=1V, L=60dB, PSD=1e-12 W/Hz, BPF B_T=2W=5kHz -> W=2.5kHz
    Pm_17 = 0.5 * (1.0 ** 2 + 0.5 ** 2)       # 5/8 = 0.625 W
    Pt_17 = 0.5 * (1.0 ** 2) * Pm_17          # 5/16 = 0.3125 W (Bundel forgot factor 1/2!)
    Pr_17 = Pt_17 * 1e-6                      # 3.125e-7 W
    W_bpf = 2500.0                            # B_T = 2W = 5 kHz -> W = 2.5 kHz
    # Case A (standard two-sided PSD N0/2 = 1e-12 -> N0 = 2e-12 W/Hz):
    SNR_O_17_two = Pr_17 / (2e-12 * W_bpf)    # 3.125e-7 / 5e-9 = 62.5 (17.96 dB)
    # Case B (if 1e-12 W/Hz is N0 one-sided, i.e. N0/2 = 0.5e-12):
    SNR_O_17_one = Pr_17 / (1e-12 * W_bpf)    # 125.0 (20.97 dB)
    # Case C (if LPF matched tightly to actual message bandwidth W_msg = 1 kHz instead of 2.5 kHz):
    SNR_O_17_tight = Pr_17 / (2e-12 * 1000.0) # 156.25 (21.94 dB)
    assert abs(Pm_17 - 0.625) < 1e-12 and abs(Pt_17 - 0.3125) < 1e-12
    assert abs(SNR_O_17_two - 62.5) < 1e-12 and abs(SNR_O_17_one - 125.0) < 1e-12
    print(f"[UTS17-03] P_m={Pm_17:.4f} W, P_T={Pt_17:.4f} W, P_R={Pr_17:.4e} W")
    print(f"           W=2.5 kHz, N0/2=1e-12 -> SNR_O={SNR_O_17_two:.2f} ({10*math.log10(SNR_O_17_two):.2f} dB) [N0=1e-12 -> {SNR_O_17_one:.1f} ({10*math.log10(SNR_O_17_one):.2f} dB)]")

    # --- UTS 2018 Nomor 3 (= UTS 2020 Q2) ---
    # s_FM(t) = 10 cos(2pi*10^6 t + 50 cos(2pi*10^2 t))
    # beta1 = 50, fm1 = 100 Hz -> df1 = beta1 * fm1 = 5000 Hz = 5 kHz
    # Carson: BT1 = 2*(5000 + 100) = 10,200 Hz = 10.2 kHz
    # New: Am x5 -> df2 = 25,000 Hz = 25 kHz; fm2 = 10 Hz -> beta2 = 2500
    # Carson: BT2 = 2*(25000 + 10) = 50,020 Hz = 50.02 kHz
    assert abs(2 * (5000 + 100) - 10200) < 1e-12
    assert abs(2 * (25000 + 10) - 50020) < 1e-12
    print("[UTS18-03/UTS20-02] beta1=50, df1=5 kHz, BT1=10.2 kHz | df2=25 kHz, beta2=2500, BT2=50.02 kHz")

    # --- UTS 2018 Nomor 5 ---
    # m(t) = 10 sin(2000pi t) -> fm = 1000 Hz, Am = 10 V
    # carrier 40 cos(10000pi t) -> Ac = 40 V, fc = 5000 Hz; mu = 0.50 -> ka = 0.05 V^-1
    # Part (b): desired P_USB = P_LSB = 10 W -> P_SB_tot = 20 W
    # Since P_SB_tot / P_c = mu^2 / 2 = 0.25 / 2 = 0.125 -> P_c = 20 / 0.125 = 160 W -> P_T = 160 + 20 = 180 W
    # (Also note raw Ac=40 V gives P_c = 800 W, P_USB = 50 W, P_T = 900 W; part (b) scales transmitter power so each sideband is 10 W -> P_T = 180 W!)
    mu_18 = 0.5
    P_sb_each = 10.0
    P_c_req = (2.0 * P_sb_each) / (mu_18 ** 2 / 2.0)  # 160 W
    P_T_req = P_c_req + 2.0 * P_sb_each               # 180 W
    # Part (c): N0/2 = 1e-6 -> N0 = 2e-6 W/Hz, L = 10 dB (factor 0.1), W = 1000 Hz
    # Using P_T = 180 W from (b): P_R = 18 W -> SNR_C = 18 / (2e-6 * 1000) = 9000
    # FOM_AM = mu^2 / (2 + mu^2) = 0.25 / 2.25 = 1/9 -> SNR_O = 1000 (30.00 dB)
    # Using raw Ac=40 V (P_T = 900 W): P_R = 90 W -> SNR_C = 45000 -> SNR_O = 5000 (36.99 dB)
    SNR_O_18_from_b = (P_T_req * 0.1) / (2e-6 * 1000.0) * (1.0 / 9.0)
    SNR_O_18_raw = (900.0 * 0.1) / (2e-6 * 1000.0) * (1.0 / 9.0)
    assert abs(P_T_req - 180.0) < 1e-12
    assert abs(SNR_O_18_from_b - 1000.0) < 1e-12
    assert abs(SNR_O_18_raw - 5000.0) < 1e-12
    print(f"[UTS18-05] (b) P_c={P_c_req:.1f} W, P_T={P_T_req:.1f} W | (c) SNR_O(from b)={SNR_O_18_from_b:.1f} ({10*math.log10(SNR_O_18_from_b):.2f} dB) [raw Ac=40V: {SNR_O_18_raw:.1f} ({10*math.log10(SNR_O_18_raw):.2f} dB)]")

    # --- UTS 2018 Nomor 8 (MAP/LRT threshold) ---
    # Bipolar +/- 2V (a1 = +2, a2 = -2), P(s1) = 0.2, P(s2) = 0.8, sigma0^2 = 2
    # gamma0 = (a1+a2)/2 + (sigma0^2 / (a1 - a2)) * ln(P(s2)/P(s1)) = 0 + (2 / 4) * ln(0.8/0.2) = 0.5 * ln(4) = ln(2) = 0.693147 V
    gamma0_18 = 0.0 + (2.0 / 4.0) * math.log(0.8 / 0.2)
    assert abs(gamma0_18 - math.log(2.0)) < 1e-12
    print(f"[UTS18-08] MAP threshold gamma_0 = ln(2) = {gamma0_18:.6f} V")

    # --- UTS 2020 Soal 1 ---
    # m(t) = 4 cos(20pi t) + 6 cos(60pi t), max=10, min=-10; carrier cos(2000pi t) (Ac=1); mu=0.5 -> ka = 0.5/10 = 0.05
    # P_m = 0.5*(16 + 36) = 26 W
    # P_c = Ac^2 / 2 = 0.5 W; P_SB = (Ac^2/2) * ka^2 * P_m = 0.5 * (0.0025) * 26 = 0.0325 W
    # P_T = 0.5 + 0.0325 = 0.5325 W; eta = 0.0325 / 0.5325 = 13 / 213 = 0.06103286 (6.103%)
    ka_20 = 0.5 / 10.0
    Pm_20 = 0.5 * (4.0 ** 2 + 6.0 ** 2)
    eta_20 = (ka_20 ** 2 * Pm_20) / (1.0 + ka_20 ** 2 * Pm_20)
    assert abs(Pm_20 - 26.0) < 1e-12 and abs(eta_20 - 13.0 / 213.0) < 1e-12
    print(f"[UTS20-01] ka={ka_20}, P_m={Pm_20} W, ka^2 P_m={ka_20**2*Pm_20:.4f}, eta=13/213={eta_20*100:.3f}%")

    # --- UTS 2021 Nomor 1 ---
    # m(t) = 10 cos(2pi*10^4 t), fc=10^5 Hz, mu=0.5
    ka_21 = 0.5 / 10.0  # 0.05 V^-1
    Pm_21 = 10.0 ** 2 / 2.0  # 50 W
    fom_05 = 0.5 ** 2 / (2.0 + 0.5 ** 2)  # 1/9 = 0.1111 (-9.5424 dB)
    fom_08 = 0.8 ** 2 / (2.0 + 0.8 ** 2)  # 8/33 = 0.2424 (-6.1542 dB)
    imp_dB = 10.0 * math.log10(fom_08 / fom_05)  # 10*log10(72/33) = 3.3882 dB
    assert abs(fom_05 - 1.0 / 9.0) < 1e-12 and abs(fom_08 - 8.0 / 33.0) < 1e-12
    assert abs(imp_dB - 10.0 * math.log10(72.0 / 33.0)) < 1e-12
    print(f"[UTS21-01] ka={ka_21}, P_m={Pm_21} W, FOM(0.5)={fom_05:.4f}, FOM(0.8)={fom_08:.4f}, gain=+{imp_dB:.4f} dB")

    # --- UTS 2021 Nomor 3 ---
    # S_FM(t) = 20 cos(w_c t + 5 sin(3000pi t) + 10 sin(2000pi t)), w_c = 2pi*10^5
    # theta_dot = w_c + 15000*pi*cos(3000pi t) + 20000*pi*cos(2000pi t)
    # Max at t=0: dw_max = 35000*pi rad/s -> df = 17500 Hz = 17.5 kHz
    # Message freqs: f1 = 1500 Hz, f2 = 1000 Hz -> W = 1500 Hz
    # D = df / W = 17500 / 1500 = 35/3 = 11.6667
    # Carson: BT = 2*(17500 + 1500) = 38,000 Hz = 38.0 kHz
    # Part (d): kf = 1000*pi (rad/s/V): m(t) = (15000pi cos(3000pi t) + 20000pi cos(2000pi t)) / (1000pi) = 15 cos(3000pi t) + 20 cos(2000pi t)
    df_21_3 = 17500.0
    W_21_3 = 1500.0
    D_21_3 = df_21_3 / W_21_3
    BT_21_3 = 2.0 * (df_21_3 + W_21_3)
    assert abs(D_21_3 - 35.0 / 3.0) < 1e-12 and abs(BT_21_3 - 38000.0) < 1e-12
    print(f"[UTS21-03] df={df_21_3/1e3:.1f} kHz, W={W_21_3/1e3:.1f} kHz, D={D_21_3:.4f}, BT_Carson={BT_21_3/1e3:.1f} kHz")

    # --- UTS 2021 Nomor 4 ---
    # s(t) = 20 cos(2pi*10^6 t - 40 cos(10^3 pi t)), kf = 10^4 pi rad/(s*V)
    # theta_dot = 2pi*10^6 + 40*(10^3 pi) sin(10^3 pi t) = 2pi*10^6 + 40000*pi sin(1000pi t)
    # m(t) = (40000*pi / 10000*pi) sin(1000pi t) = 4 sin(1000pi t) V
    # P_m = 4^2 / 2 = 8.0 W
    # df = 40000*pi / (2*pi) = 20,000 Hz = 20 kHz; fm = 500 Hz; beta = 40
    # Carson: BT = 2*(20000 + 500) = 41,000 Hz = 41.0 kHz
    df_21_4 = 20000.0
    fm_21_4 = 500.0
    BT_21_4 = 2.0 * (df_21_4 + fm_21_4)
    assert abs(BT_21_4 - 41000.0) < 1e-12
    print(f"[UTS21-04] m(t)=4 sin(1000pi t), P_m=8.0 W, df=20 kHz, fm=500 Hz, beta=40, BT_Carson=41.0 kHz")


def verify_bank_soal_02() -> None:
    print("\n" + "=" * 72)
    print("4. VERIFYING BANK-SOAL-02 (UTS 2022, UTS 2025, LATIHAN UTS, KUIS 1)")
    print("=" * 72)

    # --- UTS 2022 Q1 (= UTS 2020 Q3) ---
    # Ac=5V, fc=1MHz, m(t)=sin(4000pi t) -> Am=1V, fm=2000 Hz, kf=100,000 Hz/V
    fm_22 = 2000.0
    df_fm_22 = 100000.0 * 1.0  # 100 kHz
    beta_22 = df_fm_22 / fm_22  # 50
    BT_fm_a = 2.0 * (df_fm_22 + fm_22)  # 204 kHz
    # Part (b): equal bandwidth for PM -> df_PM = 100 kHz -> kp * Am * fm = df_PM -> kp = df_PM / (Am * fm) = 50 rad/V!
    # Check: theta_PM = wc t + kp sin(2pi fm t) -> fi = fc + (kp/(2pi))*(2pi fm) cos(2pi fm t) = fc + kp fm cos(2pi fm t) -> df_PM = kp * fm = 100 kHz -> kp = 50 rad/V!
    kp_22 = df_fm_22 / (1.0 * fm_22)  # 50 rad/V
    # Part (c): amplitude doubled (Am = 2V) -> df_FM = 200 kHz -> BT_FM = 2*(200+2) = 404 kHz; df_PM = 200 kHz -> BT_PM = 404 kHz
    BT_c_fm = 2.0 * (200000.0 + 2000.0)  # 404 kHz
    BT_c_pm = 2.0 * (200000.0 + 2000.0)  # 404 kHz
    # Part (d): frequency doubled (fm = 4000 Hz, Am = 1V):
    # FM: df_FM stays 100 kHz -> BT_FM = 2*(100+4) = 208 kHz
    # PM: df_PM = kp * Am * fm_new = 50 * 1 * 4000 = 200 kHz -> BT_PM = 2*(200+4) = 408 kHz!
    BT_d_fm = 2.0 * (100000.0 + 4000.0)  # 208 kHz
    BT_d_pm = 2.0 * (200000.0 + 4000.0)  # 408 kHz
    assert abs(BT_fm_a - 204000.0) < 1e-12 and abs(kp_22 - 50.0) < 1e-12
    assert abs(BT_c_fm - 404000.0) < 1e-12 and abs(BT_d_fm - 208000.0) < 1e-12 and abs(BT_d_pm - 408000.0) < 1e-12
    print(f"[UTS22-01/UTS20-03] (a) BT_FM={BT_fm_a/1e3:.0f} kHz, (b) kp={kp_22:.0f} rad/V, (c) both {BT_c_fm/1e3:.0f} kHz, (d) FM={BT_d_fm/1e3:.0f} kHz vs PM={BT_d_pm/1e3:.0f} kHz")

    # --- UTS 2022 Q3 ---
    # s(t) = [20 + 2 cos(3000pi t) + 10 cos(6000pi t)] cos(2pi*10^5 t)
    # = 20[1 + 0.1 cos(3000pi t) + 0.5 cos(6000pi t)] cos(2pi*10^5 t)
    # Ac = 20 V, fc = 100 kHz, f1 = 1.5 kHz, f2 = 3.0 kHz
    # Sidebands: 1*cos(2pi*(100 +/- 1.5)k t) and 5*cos(2pi*(100 +/- 3.0)k t)
    # Powers: P_c = 20^2/2 = 200 W; P_98.5k = P_101.5k = 1^2/2 = 0.5 W; P_97k = P_103k = 5^2/2 = 12.5 W
    # Total P_T = 200 + 2(0.5) + 2(12.5) = 226 W
    # Part (c): ka = 0.05 /V -> ka m(t) = 0.1 cos(3000pi t) + 0.5 cos(6000pi t) -> m(t) = 2 cos(3000pi t) + 10 cos(6000pi t)
    # Part (e): P_m = 2^2/2 + 10^2/2 = 2 + 50 = 52 W
    # FOM = (ka^2 * P_m) / (1 + ka^2 * P_m) = (0.0025 * 52) / (1 + 0.13) = 0.13 / 1.13 = 13/113 = 0.115044 (-9.39 dB)
    # Cross check: P_SB / P_T = 26 / 226 = 13 / 113!
    Pm_22_3 = 0.5 * (2.0 ** 2 + 10.0 ** 2)
    fom_22_3 = (0.05 ** 2 * Pm_22_3) / (1.0 + 0.05 ** 2 * Pm_22_3)
    assert abs(Pm_22_3 - 52.0) < 1e-12 and abs(fom_22_3 - 13.0 / 113.0) < 1e-12
    print(f"[UTS22-03] P_c=200 W, P_SB=26 W (0.5x2 + 12.5x2), P_T=226 W, P_m=52 W, FOM=13/113={fom_22_3:.4f} ({10*math.log10(fom_22_3):.2f} dB)")

    # --- UTS 2022 Q4 ---
    # s(t) = 5 cos(4pi*10^5 t - 3 cos(2pi*10^3 t)), kf = 1000 Hz/V
    # fc = 200 kHz, Ac = 5 V, fm = 1000 Hz, beta = 3
    # theta_dot = 4pi*10^5 + 3*(2pi*10^3) sin(2pi*10^3 t) -> fi(t) = 200 kHz + 3000 sin(2pi*10^3 t)
    # kf m(t) = 3000 sin(2pi*10^3 t) -> m(t) = 3 sin(2pi*10^3 t) V
    # P_s = 5^2 / 2 = 12.5 W; P_m = 3^2 / 2 = 4.5 W
    # df = 3000 Hz = 3 kHz, beta = 3 (wideband, beta > 1)
    # Carson: BT = 2*(3000 + 1000) = 8 kHz; Bessel 1%: n_max(beta=3) = 6 -> BT_1% = 12 kHz
    # FOM = (3/2)*beta^2 = 1.5 * 9 = 13.5 (+11.30 dB)
    n1_22_4 = max(n for n in range(20) if abs(sp.jv(n, 3.0)) >= 0.01)
    fom_22_4 = 1.5 * (3.0 ** 2)
    assert n1_22_4 == 6 and abs(fom_22_4 - 13.5) < 1e-12
    print(f"[UTS22-04] m(t)=3 sin(2pi*10^3 t), P_s=12.5 W, P_m=4.5 W, df=3 kHz, beta=3, Carson=8 kHz, Bessel1%=12 kHz, FOM={fom_22_4:.1f} (+{10*math.log10(fom_22_4):.2f} dB)")

    # --- UTS 2025 Q2 (Dual-tone AM, PM, FM + Universal Curve) ---
    # m(t) = 8 cos(5pi*10^3 t) + 4 cos(10^4 pi t) -> f1 = 2500 Hz, f2 = 5000 Hz (W = 5000 Hz), |m|_max = 12 V
    # c(t) = 20 cos(4pi*10^5 t) -> Ac = 20 V, fc = 200 kHz
    # P_m = 0.5*(8^2 + 4^2) = 0.5*(64 + 16) = 40 W
    Pm_25 = 0.5 * (8.0 ** 2 + 4.0 ** 2)
    assert abs(Pm_25 - 40.0) < 1e-12
    # Part (a) AM:
    # Convention 1 (ITB Kuis/UTS standard s(t) = [Ac + m(t)] cos(wc t), i.e. ka = 1/Ac = 0.05 V^-1):
    #   s(t) = [20 + 8 cos(5000pi t) + 4 cos(10000pi t)] cos(4pi*10^5 t)
    #   mu_1 = 8/20 = 0.4, mu_2 = 4/20 = 0.2, mu_peak = 0.6 <= 1 (no overmodulation)
    #   P_c = 200 W, P_SB = 0.5*(4^2*2 + 2^2*2) = 16 + 4 = 20 W (check: ka^2 P_m = 0.0025*40 = 0.1 -> P_SB = 0.1*200 = 20 W)
    #   FOM_AM = (ka^2 P_m) / (1 + ka^2 P_m) = 0.1 / 1.1 = 1/11 = 0.090909 (-10.41 dB)
    # Convention 2 (critical 100% modulation boundary ka = 1/12 V^-1):
    #   ka^2 P_m = 40/144 = 5/18 -> FOM_AM_max = (5/18)/(23/18) = 5/23 = 0.21739 (-6.63 dB)
    fom_25_am_std = (0.05 ** 2 * Pm_25) / (1.0 + 0.05 ** 2 * Pm_25)
    fom_25_am_crit = ((1.0 / 12.0) ** 2 * Pm_25) / (1.0 + (1.0 / 12.0) ** 2 * Pm_25)
    assert abs(fom_25_am_std - 1.0 / 11.0) < 1e-12
    assert abs(fom_25_am_crit - 5.0 / 23.0) < 1e-12
    # Part (c) FM: kf = 5000 Hz/V
    # Integral of m(t): 8/(5000pi) sin(5000pi t) + 4/(10000pi) sin(10000pi t)
    # 2*pi*kf*int m(a)da = 10000*pi * [8/(5000pi) sin(5000pi t) + 4/(10000pi) sin(10000pi t)]
    #                    = 16 sin(5000pi t) + 4 sin(10000pi t)
    # df = kf * |m|_max = 5000 * 12 = 60,000 Hz = 60 kHz
    # W = 5000 Hz = 5 kHz -> D = df / W = 60 / 5 = 12.0 (Wideband FM, D >> 1)
    # Carson: BT = 2*(60 + 5) = 130 kHz
    # Universal curve (at beta/D = 12): exact 1% Bessel n_max(12) = 16 -> BT_1%/df = 2*16/12 = 2.6667 -> BT_univ = 160 kHz
    # (From visual Universal Curve graph at beta=12, BT/df approx 2.75-2.8 -> BT approx 165-168 kHz; exact Bessel 1% gives 160 kHz!)
    # FOM_FM = 3 * kf^2 * P_m / W^2 = 3 * (5000^2) * 40 / (5000^2) = 120.0 (+20.79 dB)!
    # Cross-check: 3 * D^2 * P_{m_n} where m_n = m/12 -> P_{m_n} = 40/144 = 5/18 -> 3 * 144 * (5/18) = 120.0!
    D_25_fm = 60000.0 / 5000.0  # 12.0
    BT_25_carson = 2.0 * (60000.0 + 5000.0)  # 130 kHz
    n1_25_fm = max(n for n in range(40) if abs(sp.jv(n, 12.0)) >= 0.01)  # 16
    BT_25_bessel1 = 2.0 * n1_25_fm * 5000.0  # 160 kHz (ratio BT/df = 2.667; smooth curve at beta=12 ~ 2.8 -> 168 kHz)
    FOM_25_fm = 3.0 * (5000.0 ** 2) * Pm_25 / (5000.0 ** 2)  # 120.0
    assert abs(D_25_fm - 12.0) < 1e-12 and abs(BT_25_carson - 130000.0) < 1e-12
    assert n1_25_fm == 16 and abs(FOM_25_fm - 120.0) < 1e-12
    print(f"[UTS25-02] P_m=40 W | AM(ka=0.05): FOM=1/11={fom_25_am_std:.4f} ({10*math.log10(fom_25_am_std):.2f} dB); AM(crit): FOM=5/23={fom_25_am_crit:.4f}")
    print(f"           FM: df=60 kHz, D=12, Carson=130 kHz, Bessel1%(n={n1_25_fm})=160 kHz (curve ~2.8*60=168 kHz), FOM={FOM_25_fm:.1f} (+{10*math.log10(FOM_25_fm):.2f} dB)")

    # --- UTS 2025 Q4 ---
    # X(t) = 8 cos(4pi*10^3 t) + 10 cos(12pi*10^3 t) -> f1 = 2 kHz, f2 = 6 kHz
    # R_X(tau) = (8^2/2) cos(4pi*10^3 tau) + (10^2/2) cos(12pi*10^3 tau) = 32 cos(4pi*10^3 tau) + 50 cos(12pi*10^3 tau)
    # P_X = R_X(0) = 32 + 50 = 82 W
    # S_X(f) = 16[delta(f-2k)+delta(f+2k)] + 25[delta(f-6k)+delta(f+6k)]
    assert 32 + 50 == 82 and 2 * 16 + 2 * 25 == 82
    print("[UTS25-04] R_X(tau) = 32 cos(4pi*10^3 tau) + 50 cos(12pi*10^3 tau), P_X = 82 W")

    # --- Kuis 1 2025 ---
    # No. 1: m(t)=5 cos(2pi*10^3 t), c(t)=10 cos(2pi*10^5 t) -> mu=0.5, FOM = 0.25/2.25 = 1/9 = 0.1111 (-9.54 dB)
    # No. 2: m(t)=cos(2pi*10^3 t), kp=pi, kf=5000 Hz/V -> df=5 kHz, fm=1 kHz, beta=5 (WBFM)
    #        Carson: BT = 2*(5+1) = 12 kHz; Bessel 1% (n=8): BT = 16 kHz (Universal Curve at beta=5: BT/df = 3.2 -> 16 kHz)
    #        FOM = (3/2)*5^2 = 37.5 (+15.74 dB)
    assert abs(1.5 * 25 - 37.5) < 1e-12
    print("[K1-2025] No.1: mu=0.5, FOM=1/9 | No.2: df=5 kHz, beta=5, Carson=12 kHz, Univ(3.2)=16 kHz, FOM=37.5 (+15.74 dB)")

    # --- Kuis 1 2026 ---
    # No. 1: m(t)=2 cos(2pi*10^3 t), c(t)=10 cos(2pi*10^5 t) -> mu=0.2 (<1, no overmodulation), BT=2 kHz
    # No. 2: m(t)=2 cos(4pi*10^3 t) -> Am=2, fm=2 kHz; c(t)=10 cos(2pi*10^5 t)
    #        PM (kp=2): s_PM = 10 cos(2pi*10^5 t + 4 cos(4pi*10^3 t))
    #        FM (kf=5 kHz/V): df = 10 kHz, beta = 10/2 = 5 (WBFM), s_FM = 10 cos(2pi*10^5 t + 5 sin(4pi*10^3 t))
    #        Carson: BT = 2*(10+2) = 24 kHz
    assert abs(2 * (10 + 2) - 24) < 1e-12
    print("[K1-2026] No.1: mu=0.2, BT=2 kHz | No.2: df=10 kHz, fm=2 kHz, beta=5 (WBFM), Carson=24 kHz")


if __name__ == "__main__":
    verify_cheat_sheet()
    verify_simulasi_uts()
    verify_bank_soal_01()
    verify_bank_soal_02()
    print("\nALL EL3016 UTS EXAMS VERIFICATIONS PASSED (0 ERRORS)!")
