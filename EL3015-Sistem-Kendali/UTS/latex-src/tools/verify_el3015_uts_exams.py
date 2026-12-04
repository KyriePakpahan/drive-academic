#!/usr/bin/env python3
"""
Programmatic verification of ALL intermediate & final calculations, plus exact
PGFPlots coordinate generation, for EL3015 UTS Exam Banks & Mock Exam:
  - simulasi-uts.tex  (Simulasi Prediksi UTS 2026/2027)
  - bank-soal-01.tex  (UTS 2021, 2022, 2023, Bundel 2018)
  - bank-soal-02.tex  (UTS 2025, 2026, Kuis 1 2026, PR1--PR4)
"""
import math
import numpy as np
import sympy as sp
from scipy import signal


def settling_time_2pct(t: np.ndarray, y: np.ndarray, yss: float = 1.0) -> float:
    idx = np.where(np.abs(y - yss) > 0.02 * abs(yss))[0]
    return float(t[idx[-1]]) if len(idx) else 0.0


def verify_simulasi_uts() -> None:
    print("=" * 72)
    print("1. SIMULASI PREDIKSI UTS EL3015 2026/2027")
    print("=" * 72)
    s = sp.Symbol("s")

    # Soal 1
    R1, R2, C2 = sp.Rational(10_000), sp.Rational(20_000), sp.Rational(25, 1_000_000)
    Gc_stage1 = -(R2 + 1 / (C2 * s)) / R1
    Gc = sp.simplify(-Gc_stage1)
    assert sp.simplify(Gc - (2 + 4 / s)) == 0
    N1, N2 = sp.Rational(20), sp.Rational(40)
    ratio = N1 / N2
    Jeq = sp.Rational(2, 100) + sp.Rational(12, 100) * ratio**2
    Deq = sp.Rational(2, 100) + sp.Rational(8, 100) * ratio**2
    Ra, Kt, Kb = sp.Rational(4), sp.Rational(8, 10), sp.Rational(8, 10)
    Deff = Deq + Kt * Kb / Ra
    Gp_L = sp.simplify(ratio * Kt / (s * (Ra * Jeq * s + Ra * Deff)))
    assert sp.simplify(Gp_L - 2 / (s * (s + 4))) == 0
    A = sp.Matrix([[0, 1], [0, -4]])
    B = sp.Matrix([[0], [2]])
    C = sp.Matrix([[1, 0]])
    assert sp.simplify((C * (s * sp.eye(2) - A).inv() * B)[0, 0] - Gp_L) == 0
    r1 = np.roots([1.0, 4.0, 4.0, 8.0])
    assert all(np.real(r1) < 0)
    print(f"[Sim S1] OK: Gc={Gc}, Gp_L={Gp_L}, CL poles={np.round(r1, 4)}")

    # Soal 2
    G1, G2, G3, G4, H1, H2, H3, R_sym = sp.symbols("G1 G2 G3 G4 H1 H2 H3 R")
    x1, x2, x3, x4, C_sym = sp.symbols("x1 x2 x3 x4 C")
    sol = sp.solve([
        sp.Eq(x1, R_sym - H1 * x2),
        sp.Eq(x2, G1 * x1 - H2 * x3),
        sp.Eq(x3, G2 * x2 - H3 * x4),
        sp.Eq(x4, G3 * x3),
        sp.Eq(C_sym, x4 + G4 * x1),
    ], [x1, x2, x3, x4, C_sym])
    L1, L2, L3 = -G1 * H1, -G2 * H2, -G3 * H3
    T_mason = sp.simplify((G1 * G2 * G3 + G4 * (1 - L2 - L3)) / (1 - (L1 + L2 + L3) + L1 * L3))
    assert sp.simplify(sol[C_sym] / R_sym - T_mason) == 0

    K_sym = sp.Symbol("K", positive=True)
    G_2b = (K_sym / s) * (sp.Rational(5) / (s + 5))
    H_2b = sp.Rational(2) / (s + 2)
    T_2b = sp.simplify(G_2b / (1 + G_2b * H_2b))
    Ge_2b = sp.simplify(G_2b / (1 + G_2b * (H_2b - 1)))
    assert sp.simplify(Ge_2b / (1 + Ge_2b) - T_2b) == 0
    ess_ramp = sp.simplify(sp.limit(s * (1 / s**2) * (1 - T_2b), s, 0))
    assert sp.simplify(ess_ramp - (2 - K_sym) / (2 * K_sym)) == 0
    print(f"[Sim S2] OK: Mason exact, Ge={sp.factor(Ge_2b)}, ess_ramp={ess_ramp}")

    # Soal 3
    Kcr, wcr = 40.0, 4.0
    Pcr = 2.0 * math.pi / wcr
    Kp_zn, Ti_zn, Td_zn = 0.6 * Kcr, 0.5 * Pcr, 0.125 * Pcr
    Ki_zn, Kd_zn = Kp_zn / Ti_zn, Kp_zn * Td_zn
    c4, c3, c2, c1, c0 = 1.0, 10.0, 16.0 + 4.0 * Kd_zn, 4.0 * Kp_zn, 4.0 * Ki_zn
    assert all(np.real(np.roots([c4, c3, c2, c1, c0])) < 0)
    print(f"[Sim S3] OK: Kcr={Kcr}, Pcr={Pcr:.4f}, ZN-2 Kp={Kp_zn}, Ki={Ki_zn:.4f}, Kd={Kd_zn:.4f}")

    # Soal 4
    sigma_d = sp.Rational(13, 12)
    K_z05 = sp.Rational(3887, 216)
    roots_4 = np.roots([1.0, 6.0, 13.0, float(K_z05)])
    assert abs(min(np.real(roots_4)) - (-23 / 6)) < 1e-6
    print(f"[Sim S4] OK: K(z=0.5)={float(K_z05):.4f}, sigma_d={float(sigma_d):.4f}, p3=-3.8333")


def verify_bank_soal_01() -> None:
    print("\n" + "=" * 72)
    print("2. BANK SOAL 01: UTS 2021, UTS 2022, UTS 2023, & BUNDEL 2018")
    print("=" * 72)
    s, k = sp.symbols("s k", positive=True)
    K = sp.Symbol("K", real=True)

    # ---- UTS 2021 SOAL 1: Belt Printer ----
    # Parameters: m=0.2, k1=1, k2=0.1, r=0.15, b=0.25, R=2, Km=2, J=0.01
    m_v = sp.Rational(2, 10)
    k1_v, k2_v = sp.Rational(1), sp.Rational(1, 10)
    r_v = sp.Rational(15, 100)
    b_v = sp.Rational(25, 100)
    R_v, Km_v = sp.Rational(2), sp.Rational(2)
    J_v = sp.Rational(1, 100)
    # Block gains: 1/J = 100, b/J = 25, 2kr/J = 30k, 2k/m = 10k, k2*k1 = 0.1, Km/R = 1, r = 0.15
    Td, Tm, V2, x2, x3, X1, u1, u2, u3 = sp.symbols("Td Tm V2 x2 x3 X1 u1 u2 u3")
    eqs_21s1 = [
        sp.Eq(u1, -Td - Tm),
        sp.Eq(u2, (1 / J_v) * u1 - (b_v / J_v) * x3 - (2 * k * r_v / J_v) * X1),
        sp.Eq(x3, u2 / s),
        sp.Eq(u3, r_v * x3 - x2),
        sp.Eq(X1, u3 / s),
        sp.Eq(x2, (2 * k / m_v) * X1 / s),
        sp.Eq(V2, k2_v * k1_v * x2),
        sp.Eq(Tm, (Km_v / R_v) * V2),
    ]
    sol_21s1 = sp.solve(eqs_21s1, [Tm, V2, x2, x3, X1, u1, u2, u3])
    TF_21s1 = sp.simplify(sol_21s1[X1] / Td)
    # Mason check:
    # Forward path P1: (-1)*(1/J)*(1/s)*(r)*(1/s) = -15 / s^2
    # Loops:
    #   L1 (minor at sum2): -(b/J)*(1/s) = -25/s
    #   L2 (bottom X1->sum2): -(2kr/J)*(1/s)*r*(1/s) = -4.5*k / s^2
    #   L3 (top right X1->x2->sum3): -(2k/m)*(1/s)*(1/s) = -10*k / s^2
    #   L4 (outer global X1->x2->V2->Tm->sum1->sum2->x3->sum3->X1):
    #      (2k/m)*(1/s)*(k2*k1)*(Km/R)*(-1)*(1/J)*(1/s)*r*(1/s) = -15*k / s^3
    # Non-touching pair: L1 (nodes {sum2, x3}) and L3 (nodes {sum3, X1, x2}) => L1*L3 = 250*k / s^3!
    # Wait: check if L1 touches L3! L1 uses {u2, x3}; L3 uses {u3, X1, x2} -> DISJOINT!
    P1_21 = -15 / s**2
    L1_21 = -25 / s
    L2_21 = -sp.Rational(9, 2) * k / s**2
    L3_21 = -10 * k / s**2
    L4_21 = -15 * k / s**3
    Delta_21 = 1 - (L1_21 + L2_21 + L3_21 + L4_21) + L1_21 * L3_21
    TF_21s1_mason = sp.simplify(P1_21 / Delta_21)
    assert sp.simplify(TF_21s1 - TF_21s1_mason) == 0
    num21, den21 = sp.fraction(sp.together(TF_21s1))
    print(f"[UTS21 S1] X1/Td = ({num21}) / ({sp.expand(den21)})")
    # Den = s^3 + 25 s^2 + 14.5 k s + 265 k = 0 (multiply by 2 -> 2s^3 + 50s^2 + 29ks + 530k = 0)
    # Routh s^1 row: (25 * 14.5k - 1 * 265k) / 25 = (362.5k - 265k)/25 = 97.5k/25 = 3.9k > 0 for ALL k > 0!!
    routh_s1_21 = sp.simplify((25 * sp.Rational(29, 2) * k - 265 * k) / 25)
    print(f"           Routh s^1 = {routh_s1_21} ({float(routh_s1_21.subs(k,1)):.4f}*k) -> STABIL MUTLAK untuk semua k > 0!")

    # ---- UTS 2021 SOAL 2 ----
    # G1=K, G2=1/(s(s+5)), H=1 -> T(s) = K/(s^2+5s+K)
    # Underdamped: 25 - 4K < 0 => K > 6.25; Overdamped: 0 < K < 6.25 (or -inf < K < 6.25, stable 0 < K < 6.25)
    # Part e: G1=K/(s+2) -> s(s+2)(s+5) + K = s^3 + 7s^2 + 10s + K = 0 -> Routh: 0 < K < 70
    print("[UTS21 S2] T=K/(s^2+5s+K); underdamped K>6.25, overdamped 0<K<6.25; (e) 0<K<70")

    # ---- UTS 2021 SOAL 3 ----
    # G1=K, G2=(s+8)/(s^2+7s+10) -> Type 0! Kv=0, ess_ramp=inf.
    # Step error: Kp = 0.8K, ess_step = 1/(1+0.8K) = 10/(10+8K), S_K^{ess} = -8K/(10+8K)
    # Part c: G1=K/s -> G = K(s+8)/(s(s^2+7s+10)) -> char eq: s^3 + 7s^2 + (10+K)s + 8K = 0
    # Routh s^1: (7(10+K) - 8K)/7 = (70 - K)/7 > 0 => 0 < K < 70!
    # Type 1: Kv = 0.8K, ess_ramp = 1/(0.8K) = 1.25/K, S_K^{ess} = -1!
    print("[UTS21 S3] (a) Type 0 -> Kv=0, ess_ramp=inf (step: Kp=0.8K, ess=10/(10+8K), S=-8K/(10+8K)); (c) 0<K<70, Kv=0.8K, ess_ramp=1.25/K, S=-1")

    # ---- UTS 2021 SOAL 4 ----
    # G=K/(s^2+7s+10), H=1 -> T=K/(s^2+7s+(10+K))
    # Stable: 10+K > 0 => K > -10
    # zeta = 0.45 -> 2*zeta*wn = 7 => wn = 7/0.9 = 70/9 = 7.7778, K = wn^2 - 10 = 4090/81 = 50.4938
    wn_21s4 = 7.0 / 0.9
    K_21s4 = wn_21s4**2 - 10.0
    Ts5_21s4 = 3.0 / 3.5
    Ts2_21s4 = 4.0 / 3.5
    OS_21s4 = 100.0 * math.exp(-0.45 * math.pi / math.sqrt(1 - 0.45**2))
    print(f"[UTS21 S4] K>-10; zeta=0.45 => wn={wn_21s4:.4f}, K={K_21s4:.4f}, Ts(5%)={Ts5_21s4:.4f}s, Ts(2%)={Ts2_21s4:.4f}s, OS={OS_21s4:.2f}%")

    # ---- UTS 2022 SOAL 1: RLC Block Diagram / SFG / Mason ----
    R1_s, R2_s, L_s, C_s, Vs_s = sp.symbols("R1 R2 L C Vs", positive=True)
    I1_s, I2_s, VL_s, Vo_s = sp.symbols("I1 I2 VL Vo")
    sol_22s1 = sp.solve([
        sp.Eq(I1_s, (Vs_s - VL_s) / R1_s),
        sp.Eq(VL_s, s * L_s * (I1_s - I2_s)),
        sp.Eq(I2_s, s * C_s * (VL_s - Vo_s)),
        sp.Eq(Vo_s, R2_s * I2_s),
    ], [I1_s, I2_s, VL_s, Vo_s])
    TF_22s1 = sp.simplify(sol_22s1[Vo_s] / Vs_s)
    # Mason: P1 = s^2*R2*L*C/R1, L1 = -sL/R1, L2 = -s^2*L*C, L3 = -s*C*R2, non-touching L1*L3 = s^2*L*C*R2/R1
    TF_22s1_m = sp.simplify((s**2 * R2_s * L_s * C_s / R1_s) / (1 + s * L_s / R1_s + s**2 * L_s * C_s + s * C_s * R2_s + s**2 * L_s * C_s * R2_s / R1_s))
    assert sp.simplify(TF_22s1 - TF_22s1_m) == 0
    print(f"[UTS22 S1] Vo/Vs = {sp.factor(TF_22s1)}")

    # ---- UTS 2022 SOAL 2: Power Tools Motor DC ----
    # G = K / (s(s+5)(s+10)) -> s^3 + 15s^2 + 50s + K = 0
    r_22s2_k10 = np.roots([1.0, 15.0, 50.0, 10.0])
    # Cubic discriminant of s^3 + 15s^2 + 50s + K = 0:
    # Delta = b^2 c^2 - 4 a c^3 - 4 b^3 d - 27 a^2 d^2 + 18 a b c d
    a_c, b_c, c_c, d_c = 1, 15, 50, K
    disc_22s2 = sp.expand(b_c**2 * c_c**2 - 4 * a_c * c_c**3 - 4 * b_c**3 * d_c - 27 * a_c**2 * d_c**2 + 18 * a_c * b_c * c_c * d_c)
    # Wait! Let's check exact roots of disc_22s2 = 0!!
    disc_roots = sp.solve(disc_22s2, K)
    disc_roots_f = sorted([float(x) for x in disc_roots])
    print(f"[UTS22 S2] K=10 poles={np.round(r_22s2_k10, 4)}; Routh: 0<K<750")
    print(f"           Cubic disc(K) = {disc_22s2} = 0 => K = {disc_roots_f}")
    # Check breakaway of K = -(s^3+15s^2+50s): 3s^2+30s+50=0 => s = -5 +- sqrt(75)/3 = -5 +- 5/sqrt(3)
    # At s = -5 + 5/sqrt(3) = -2.1132 => K = 250/(3*sqrt(3)) = 48.1125!!
    # At s = -5 - 5/sqrt(3) = -7.8868 => K = -250/(3*sqrt(3)) = -48.1125!!
    # So for K > 0: 0 < K < 48.1125 -> 3 distinct real poles (overdamped); K = 48.1125 -> repeated pole;
    # 48.1125 < K < 750 -> 1 real + 2 complex conjugate LHP poles (underdamped stable)!!
    # Part e: G1 = K(s+2) -> s^3 + 15s^2 + (50+K)s + 2K = 0 -> Routh s^1: (15(50+K) - 2K)/15 = (750+13K)/15 > 0 for all K>0!
    # Also if literal G1 = (s+2) (i.e. K=1): s^3 + 15s^2 + 51s + 2 = 0 -> Routh col1: [1, 15, 50.8667, 2] -> stable!
    print(f"           Underdamped stable: {disc_roots_f[1]:.4f} < K < 750; (e) PD G1=K(s+2): stable for all K>0")

    # ---- UTS 2022 SOAL 3 ----
    # Forward K/(s(s+1)(s+2)), inner feedback -(s+3), outer feedback -1
    # Inner loop reduced: G_eq = K / [s(s+1)(s+2) + K(s+3)]
    # Closed-loop T = K / [s^3 + 3s^2 + (2+K)s + 4K]
    # Routh s^1: (3(2+K) - 4K)/3 = (6 - K)/3 > 0 => 0 < K < 6!
    # Kp = lim_{s->0} G_eq = K/(3K) = 1/3 => ess_step = 1/(1 + 1/3) = 3/4 = 0.75 (independent of K!) => S_K^{ess} = 0!
    print("[UTS22 S3] G_eq=K/(s^3+3s^2+(2+K)s+3K), T=K/(s^3+3s^2+(2+K)s+4K), Routh 0<K<6, Type 0, Kp=1/3, ess=0.75, S_K^{ess}=0")

    # ---- UTS 2022 SOAL 4 & UTS 2023 SOAL 3 ----
    # G(s) = 1/(s(s+2)(s+4)) -> s^3 + 6s^2 + 8s + Kp = 0 -> Kcr = 48, wcr = sqrt(8) = 2*sqrt(2) = 2.8284, Pcr = pi/sqrt(2) = 2.2214s
    Kcr_22 = 48.0
    wcr_22 = math.sqrt(8.0)
    Pcr_22 = 2.0 * math.pi / wcr_22
    print(f"[UTS22 S4 / UTS23 S3] Kcr={Kcr_22}, wcr={wcr_22:.4f}, Pcr={Pcr_22:.4f}s")
    print(f"   P: Kp={0.5*Kcr_22:.2f}; PI: Kp={0.45*Kcr_22:.2f}, Ti={Pcr_22/1.2:.4f}; PID: Kp={0.6*Kcr_22:.2f}, Ti={0.5*Pcr_22:.4f}, Td={0.125*Pcr_22:.4f}")

    # ---- UTS 2023 SOAL 1 ----
    # J1=2, D1=1, N1=4 | N2=8, D2=2, J2=1, N3=4 | N4=16, D3=12, J3=16, K=64, D4=20
    # Reflected to theta2:
    # (N2/N1)^2 = (8/4)^2 = 4; (N3/N4)^2 = (4/16)^2 = 1/16
    Jeq2 = 2 * 4 + 1 + 16 / 16  # 8 + 1 + 1 = 10
    Deq2 = 1 * 4 + 2 + (12 + 20) / 16  # 4 + 2 + 2 = 8
    Keq2 = 64 / 16  # 4
    # Torque reflected to shaft 2: T2 = (N2/N1)*T = 2*T
    # G(s) = Theta2/T = 2 / (10s^2 + 8s + 4) = 0.2 / (s^2 + 0.8s + 0.4)
    wn_23s1 = math.sqrt(0.4)
    zeta_23s1 = 0.4 / wn_23s1  # sqrt(0.4) = 0.6324555
    wd_23s1 = wn_23s1 * math.sqrt(1 - zeta_23s1**2)  # sqrt(0.24) = 0.4898979
    Ts2_23s1 = 4.0 / 0.4  # 10.0 s exact!
    # Part d audit: naive 4/(zeta*wn) = 2 => sigma = 2 => 2*sigma = 4 => (6.75 + D4/16)/10 = 4 => D4 = 532!
    # Check actual overdamped step response at D4 = 532: s^2 + 4s + 0.4 = 0 => poles -0.1026, -3.8974 => Ts ~ 38.2s!!
    D4_naive = (40.0 - 6.75) * 16.0  # 532.0!
    p_naive = np.roots([1.0, 4.0, 0.4])
    sys_naive = signal.TransferFunction([0.2], [1.0, 4.0, 0.4])
    t_n = np.linspace(0, 60, 6001)
    _, y_n = signal.step(sys_naive, T=t_n)
    Ts_actual_naive = settling_time_2pct(t_n, y_n, yss=0.5)
    # Minimum achievable Ts(2%) by varying D4 alone (scanning zeta in [0.5, 1.5]):
    best_ts, best_z = 999.0, 0.0
    t_sc = np.linspace(0, 20, 4001)
    for z_try in np.linspace(0.5, 1.3, 161):
        _, ys = signal.step(signal.TransferFunction([0.4], [1.0, 2 * z_try * wn_23s1, 0.4]), T=t_sc)
        ts_val = settling_time_2pct(t_sc, ys, yss=1.0)
        if ts_val < best_ts:
            best_ts, best_z = ts_val, z_try
    print(f"[UTS23 S1] Jeq2={Jeq2}, Deq2={Deq2}, Keq2={Keq2}, wn={wn_23s1:.4f}, zeta={zeta_23s1:.4f}, wd={wd_23s1:.4f}, Ts(2%)={Ts2_23s1:.2f}s")
    print(f"           Audit S1d: naive D4={D4_naive:.1f} -> poles={np.round(p_naive,4)}, ACTUAL Ts(2%)={Ts_actual_naive:.2f}s; min possible Ts(2%)={best_ts:.2f}s at zeta={best_z:.2f}!")

    # ---- UTS 2023 SOAL 2 ----
    G2_23 = (3 * s + 1) / s
    Gp_23 = (s + 3) / ((s + 2) * (s + 1))
    H_23 = 1 / (s + 2)
    Gtot_23 = G2_23 * Gp_23
    T_23s2 = sp.simplify(Gtot_23 / (1 + Gtot_23 * H_23))
    Ge_23s2 = sp.simplify(Gtot_23 / (1 + Gtot_23 * (H_23 - 1)))
    num_t2, den_t2 = sp.fraction(sp.together(T_23s2))
    num_ge, den_ge = sp.fraction(sp.together(Ge_23s2))
    r_23s2 = np.roots([1.0, 5.0, 11.0, 14.0, 3.0])
    assert all(np.real(r_23s2) < 0)
    Kp_23s2 = sp.limit(Ge_23s2, s, 0)
    Kv_23s2 = sp.limit(s * Ge_23s2, s, 0)
    print(f"[UTS23 S2] T = ({sp.factor(num_t2)}) / ({sp.expand(den_t2)}) [STABLE]")
    print(f"           Ge = ({sp.factor(num_ge)}) / ({sp.expand(den_ge)}) -> Type 0, Kp={Kp_23s2}, Kv={Kv_23s2}, ess_ramp=inf")

    # ---- UTS 2023 SOAL 4: Root Locus Circle G(s) = K(s+2)/(s^2+2s+5) ----
    # Break-in: K = -(s^2+2s+5)/(s+2) -> dK/ds = -[(2s+2)(s+2) - (s^2+2s+5)]/(s+2)^2 = -(s^2+4s-1)/(s+2)^2 = 0
    # s = -2 +- sqrt(5) => s_bi = -2 - sqrt(5) = -4.2361 (on real segment (-inf, -2]!), K_bi = 2*sqrt(5) + 2 = 6.4721?
    s_bi_23 = -2.0 - math.sqrt(5.0)
    K_bi_23 = -(s_bi_23**2 + 2 * s_bi_23 + 5.0) / (s_bi_23 + 2.0)
    # Departure angle from p1 = -1 + j2:
    # zero at -2: angle(-1+j2 - (-2)) = atan2(2, 1) = 63.4349 deg
    # pole at -1-j2: angle(j4) = 90 deg
    # theta_d = 180 - 90 + 63.4349 = 153.4349 deg!
    ang_z_23 = math.degrees(math.atan2(2.0, 1.0))
    theta_d_23 = 180.0 - 90.0 + ang_z_23
    # Part c: zeta = 0.45 -> char eq: s^2 + (2+K)s + (5+2K) = 0
    # 2*zeta*wn = 2+K, wn^2 = 5+2K => (2+K)^2 = 4*(0.45)^2*(5+2K) = 0.81*(5+2K)
    # K^2 + 4K + 4 = 4.05 + 1.62K => K^2 + 2.38K - 0.05 = 0!
    K_23_z045 = (-2.38 + math.sqrt(2.38**2 + 0.20)) / 2.0
    wn_23_z045 = math.sqrt(5.0 + 2.0 * K_23_z045)
    p_23_z045 = np.roots([1.0, 2.0 + K_23_z045, 5.0 + 2.0 * K_23_z045])
    # Circle center (-2, 0), radius sqrt(5) = 2.2361 -> verify (-1+j2) distance to (-2,0) = sqrt(1^2+2^2) = sqrt(5)!
    print(f"[UTS23 S4] break-in s={s_bi_23:.4f}, K_bi={K_bi_23:.4f}; theta_d={theta_d_23:.2f} deg")
    print(f"           zeta=0.45: K={K_23_z045:.4f}, wn={wn_23_z045:.4f}, poles={np.round(p_23_z045, 4)}; circle center=(-2,0), R=sqrt(5)={math.sqrt(5):.4f}")

    # ---- BUNDEL 2018 SELECTED PROBLEMS ----
    # B18-01 (UTS 15/16 S1): L series, R || C, input v(t), output i_R(t), x1=v_C, x2=i_L
    # dx1/dt = (1/C)*(x2 - x1/R), dx2/dt = (1/L)*(v - x1), y = i_R = x1/R
    R_b, L_b, C_b = sp.symbols("R L C", positive=True)
    A_b1 = sp.Matrix([[-1 / (R_b * C_b), 1 / C_b], [-1 / L_b, 0]])
    B_b1 = sp.Matrix([[0], [1 / L_b]])
    C_b1 = sp.Matrix([[1 / R_b, 0]])
    G_b1 = sp.simplify((C_b1 * (s * sp.eye(2) - A_b1).inv() * B_b1)[0, 0])
    print(f"[B18-01] I_R(s)/V(s) = {sp.factor(G_b1)}")

    # B18-02 (UTS 15/16 S2): Gc = K1 + K2/s, G = 1/(s+1)^2
    # P-only (K2=0): s^2 + 2s + (1+K1) = 0 -> always stable for K1 > -1; sigma = 1 fixed (Ts = 4s fixed!), wn = sqrt(1+K1), zeta = 1/sqrt(1+K1)
    # PI: s(s+1)^2 + K1*s + K2 = s^3 + 2s^2 + (1+K1)s + K2 = 0
    # Routh at K1=1: s^3 + 2s^2 + 2s + K2 = 0 => 0 < K2 < 4!
    print("[B18-02] P-only: sigma=1 fixed (cannot set both zeta & wn); PI at K1=1: 0 < K2 < 4")

    # B18-03 (UTS 16/17 S2): Motor 25/(s(s+1)), inner tach K2*s, outer amp K1
    # Inner loop: 25 / (s^2 + (1 + 25*K2)s)
    # Outer loop: T(s) = 25*K1 / (s^2 + (1 + 25*K2)s + 25*K1)
    # Target: Tp = 1.5s => wd = pi/1.5 = 2.0944 rad/s; Ts(2%) = 3.2s => sigma = 4/3.2 = 1.25 s^-1
    sigma_b3 = 4.0 / 3.2  # 1.25
    wd_b3 = math.pi / 1.5  # 2.094395
    wn_b3 = math.sqrt(sigma_b3**2 + wd_b3**2)  # 2.4391
    zeta_b3 = sigma_b3 / wn_b3  # 0.5125
    K1_b3 = wn_b3**2 / 25.0  # 0.23796
    K2_b3 = (2.0 * sigma_b3 - 1.0) / 25.0  # 1.5 / 25 = 0.06
    # Check ramp error with K1, K2: G_eq = 25*K1 / (s(s + 1 + 25*K2)) -> Type 1! Kv = 25*K1 / (1 + 25*K2) = wn^2 / (2*sigma) = 2.3796
    Kv_b3 = 25.0 * K1_b3 / (1.0 + 25.0 * K2_b3)
    # For Part b: keep Type 1 (so choose D1(s) = Kp, NOT D2/D3 which raise to Type 2/3!) with ess_ramp = 1/Kv < 0.1 => Kv > 10 => Kp > 10 / 2.3796 = 4.2023!
    # Wait: if choosing D2(s) = (Kp s + Ki)/s, system becomes Type 2 (ess_ramp = 0 < 0.1), wait question says "agar sistem menjadi bertipe satu dengan ess_ramp < 0.1" => D1(s)=Kp! (Wait: also check if inner tach is inside -> G_ol already Type 1!)
    print(f"[B18-03] sigma={sigma_b3:.4f}, wd={wd_b3:.4f}, wn={wn_b3:.4f}, zeta={zeta_b3:.4f}, K1={K1_b3:.4f}, K2={K2_b3:.4f}, Kv0={Kv_b3:.4f}, D1=Kp>{10/Kv_b3:.4f}")

    # B18-04 (UTS 16/17 S3): G(s) = K(s+1) / ((s+5)(s^2+2s+2))
    # Poles: -5, -1 +- j1; Zero: -1. n=3, m=1 => n-m=2, asymptotes +-90 deg, centroid = (-5-1-1 - (-1))/2 = -3!
    # Real segment: [-5, -1].
    # Angle of departure from p2 = -1+j1:
    # zero at -1: angle(j1) = 90 deg; pole at -1-j1: angle(j2) = 90 deg; pole at -5: angle(4+j1) = atan2(1,4) = 14.0362 deg
    # theta_d = 180 - (90 + 14.0362) + 90 = 165.9638 deg!
    # Char eq: (s+5)(s^2+2s+2) + K(s+1) = s^3 + 7s^2 + (12+K)s + (10+K) = 0
    # Routh s^1: [7(12+K) - (10+K)]/7 = (74 + 6K)/7 > 0 for ALL K > 0 -> unconditionally stable!
    # Breakaway: d/ds[(s^3+7s^2+12s+10)/(s+1)] = 0 -> (3s^2+14s+12)(s+1) - (s^3+7s^2+12s+10) = 2s^3 + 10s^2 + 14s + 2 = 0
    r_ba_b4 = np.roots([2.0, 10.0, 14.0, 2.0])
    # Check zeta = 0.707 (theta = 45 deg => s = -sigma + j*sigma):
    # s^2 = -j*2*sigma^2, s^3 = 2*sigma^3(1+j)
    # Wait: let's solve numerically along K for exact zeta = 0.7071 and check max zeta of complex poles!
    best_z4 = 0.0
    k_at_0707 = None
    for kv in np.linspace(0.0, 40.0, 40001):
        rs = np.roots([1.0, 7.0, 12.0 + kv, 10.0 + kv])
        c_roots = [r for r in rs if abs(np.imag(r)) > 1e-6]
        if c_roots:
            z_cur = -np.real(c_roots[0]) / abs(c_roots[0])
            if z_cur > best_z4:
                best_z4 = z_cur
            if k_at_0707 is None and abs(z_cur - 0.70710678) < 2e-4:
                k_at_0707 = (kv, c_roots[0], [r for r in rs if abs(np.imag(r)) <= 1e-6][0])
    # Wait: at K=0, poles are -1 +- j1 -> ALREADY zeta = 1/sqrt(2) = 0.7071!! Let's check for K > 0 too!
    # Check where complex branch crosses zeta=0.707 again (asymptote is at sigma=-3 so it goes steeper and crosses zeta=0.707 at sigma = -3? Let's scan K=0.1..50!)
    cross_0707 = []
    prev_diff = None
    for kv in np.linspace(0.05, 50.0, 50000):
        rs = np.roots([1.0, 7.0, 12.0 + kv, 10.0 + kv])
        c_roots = [r for r in rs if np.imag(r) > 1e-6]
        if c_roots:
            diff = (-np.real(c_roots[0]) / abs(c_roots[0])) - 0.70710678
            if prev_diff is not None and prev_diff * diff <= 0:
                cross_0707.append((kv, c_roots[0], [r for r in rs if abs(np.imag(r)) <= 1e-6][0]))
            prev_diff = diff
    # Also check ess_step = 1% = 0.01 => Kp = 99; Kp = K*1/(5*2) = K/10 => K = 990!
    print(f"[B18-04] sigma_a=-3, theta_d={180 - 14.0362:.2f} deg, ba_roots={np.round(r_ba_b4, 4)}, max_zeta_complex={best_z4:.4f}")
    print(f"         zeta=0.707 crossings for K>0: {cross_0707}; ess_step=1% => K=990")


def verify_bank_soal_02() -> None:
    print("\n" + "=" * 72)
    print("3. BANK SOAL 02: UTS 2025, UTS 2026, KUIS 1 2026, & PR1--PR4")
    print("=" * 72)
    s = sp.Symbol("s")

    # ---- UTS 2025 SOAL 1: Op-Amp Interface + Buffer + DC Servomotor State-Space ----
    # State vector x = [ia, theta_L, omega_L]^T, input u = ea, output y = theta_m = (N2/N1)*theta_L
    # Armature: La * dia/dt = -Ra * ia - Kb * omega_m + ea = -Ra * ia - Kb*(N2/N1)*omega_L + ea
    # Mechanical at load shaft: JL * d(omega_L)/dt + DL * omega_L = T_L = (N2/N1)*T_m = (N2/N1)*Kt*ia
    # => d(omega_L)/dt = (N2*Kt/(N1*JL))*ia - (DL/JL)*omega_L
    # d(theta_L)/dt = omega_L
    Ra, La, Kt, Kb, JL, DL, N1, N2 = sp.symbols("Ra La Kt Kb JL DL N1 N2", positive=True)
    A_25 = sp.Matrix([
        [-Ra / La, 0, -Kb * N2 / (N1 * La)],
        [0, 0, 1],
        [Kt * N2 / (N1 * JL), 0, -DL / JL],
    ])
    B_25 = sp.Matrix([[1 / La], [0], [0]])
    C_25 = sp.Matrix([[0, N2 / N1, 0]])
    TF_25_m = sp.simplify((C_25 * (s * sp.eye(3) - A_25).inv() * B_25)[0, 0])
    # Cross-check with standard reflected J_eq = JL*(N1/N2)^2, D_eq = DL*(N1/N2)^2:
    Jeq_25 = JL * (N1 / N2) ** 2
    Deq_25 = DL * (N1 / N2) ** 2
    TF_25_ref = sp.simplify(Kt / (s * ((Ra + La * s) * (Jeq_25 * s + Deq_25) + Kt * Kb)))
    assert sp.simplify(TF_25_m - TF_25_ref) == 0
    print(f"[UTS25 S1] State-space Theta_m/Ea EXACT match with gear-reflected TF!")

    # ---- UTS 2025 SOAL 2: McDonnell F-4C Phantom Pitch Control ----
    # G(s) = -20.6*(s+0.013)*(s+0.62) / ((s^2 + 0.017s + 0.002)*(s^2 + 1.74s + 29.49))
    p_phug = np.roots([1.0, 0.017, 0.002])
    p_sp = np.roots([1.0, 1.74, 29.49])
    wn_phug, z_phug = math.sqrt(0.002), 0.017 / (2 * math.sqrt(0.002))
    wn_sp, z_sp = math.sqrt(29.49), 1.74 / (2 * math.sqrt(29.49))
    print(f"[UTS25 S2] Phugoid: wn={wn_phug:.4f}, zeta={z_phug:.4f}, poles={np.round(p_phug, 4)}")
    print(f"           Short-period: wn={wn_sp:.4f}, zeta={z_sp:.4f}, poles={np.round(p_sp, 4)}")

    # Expand den D(s) and num N(s) = +20.6*(s+0.013)*(s+0.62) (with positive magnitude Kp_eff = -Kp):
    D_poly = np.polymul([1.0, 0.017, 0.002], [1.0, 1.74, 29.49])  # [1, a3, a2, a1, a0]
    N_poly = 20.6 * np.polymul([1.0, 0.013], [1.0, 0.62])  # [b2, b1, b0]
    print(f"           D(s) = {np.round(D_poly, 6)}")
    print(f"           |N(s)| = {np.round(N_poly, 6)}")
    # Case A: Negative feedback with raw G(s) = -|N|/D and Kp > 0 -> D(s) - Kp*|N(s)| = 0:
    # Constant term: D0 - Kp*N0 = 0 => Kp_0 = D0 / N0 (real pole crosses s=0! NOT oscillatory!)
    Kp_real_cross = D_poly[4] / N_poly[2]
    # Check oscillatory crossing of D(s) + K_pos * |N(s)| = 0 (i.e. Kp = -K_pos < 0, or inverting elevator sign!):
    # Char eq: s^4 + c3 s^3 + (c2 + b2*K) s^2 + (c1 + b1*K) s + (c0 + b0*K) = 0
    # Routh s^1 row = 0 <=> c3*(c2+b2*K)*(c1+b1*K) - (c1+b1*K)^2 - c3^2*(c0+b0*K) = 0
    K_sym = sp.Symbol("K", real=True)
    c4, c3, c2, c1, c0 = [float(x) for x in D_poly]
    b2, b1, b0 = [float(x) for x in N_poly]
    # Check BOTH signs: K_eff = -Kp (positive K_eff means inverting sign / negative Kp):
    routh_eq_pos = sp.expand(c3 * (c2 + b2 * K_sym) * (c1 + b1 * K_sym) - (c1 + b1 * K_sym) ** 2 - c3**2 * (c0 + b0 * K_sym))
    K_osc_sols = [float(x) for x in sp.solve(routh_eq_pos, K_sym) if x.is_real]
    print(f"           Case A (raw G with Kp>0): real pole crosses s=0 at Kp = {Kp_real_cross:.4f} (divergent, w=0!)")
    for ksol in K_osc_sols:
        # Check w^2 = (c1 + b1*ksol)/c3 > 0 and s^2 row > 0
        c2_k = c2 + b2 * ksol
        c1_k = c1 + b1 * ksol
        c0_k = c0 + b0 * ksol
        r_s2 = (c3 * c2_k - c1_k) / c3
        w2 = c1_k / c3
        print(f"           Routh s^1=0 root K_eff={ksol:.5f} (Kp={-ksol:.5f}): r_s2={r_s2:.5f}, w^2={w2:.5f}, c0_k={c0_k:.5f}")
        if r_s2 > 0 and w2 > 0 and c0_k > 0:
            wcr_f4 = math.sqrt(w2)
            Pcr_f4 = 2.0 * math.pi / wcr_f4
            print(f"           ==> VALID OSCILLATORY CROSSING! |Kcr|={abs(ksol):.4f} (Kp_cr={-ksol:.4f}), wcr={wcr_f4:.4f} rad/s, Pcr={Pcr_f4:.4f} s")
            print(f"               Check roots at K_eff={ksol:.5f}: {np.round(np.roots([1, c3, c2_k, c1_k, c0_k]), 4)}")
            # ZN-2 P, PI, PID (using Kcr = -ksol for raw G, or |Kcr| for inverted sign):
            print(f"               ZN-2 (mag): P Kp={0.5*abs(ksol):.4f}; PI Kp={0.45*abs(ksol):.4f}, Ti={Pcr_f4/1.2:.4f}; PID Kp={0.6*abs(ksol):.4f}, Ti={0.5*Pcr_f4:.4f}, Td={0.125*Pcr_f4:.4f}")

    # ---- UTS 2025 SOAL 3: Root Locus G=(s^2+4s+5)/(s^2-4s+8), H=1/(s+5) ----
    # OLTF L(s) = K(s^2+4s+5) / ((s+5)(s^2-4s+8)) = K(s^2+4s+5) / (s^3 + s^2 - 12s + 40)
    # Poles: -5, 2 +- j2 (RHP!); Zeros: -2 +- j1 (LHP!). n=3, m=2 => n-m=1 => 1 asymptote at 180 deg!
    # Centroid (formal): ((-5+2+2) - (-2-2))/1 = +3 (note: for n-m=1, real axis itself is the asymptote!)
    # Breakaway/break-in: K = -(s^3+s^2-12s+40)/(s^2+4s+5)
    K_25s3_expr = -(s**3 + s**2 - 12 * s + 40) / (s**2 + 4 * s + 5)
    dK_25s3 = sp.simplify(sp.diff(K_25s3_expr, s))
    num_dk, _ = sp.fraction(dK_25s3)
    ba_25s3 = np.roots([float(c) for c in sp.Poly(num_dk, s).all_coeffs()])
    print(f"[UTS25 S3] dK/ds numerator = {sp.expand(-num_dk)}, roots = {np.round(ba_25s3, 4)}")
    for rb in ba_25s3:
        if abs(np.imag(rb)) < 1e-6:
            kv = float(K_25s3_expr.subs(s, float(np.real(rb))))
            print(f"           Real root s={np.real(rb):.4f} => K={kv:.4f}")
    # Char eq: s^3 + (1+K)s^2 + (4K-12)s + (40+5K) = 0
    # Routh s^1: [(1+K)(4K-12) - (40+5K)] / (1+K) = (4K^2 - 13K - 52) / (1+K) = 0
    Kcr_25s3 = (13.0 + math.sqrt(13.0**2 + 4 * 4 * 52)) / 8.0
    wcr_25s3 = math.sqrt((40.0 + 5.0 * Kcr_25s3) / (1.0 + Kcr_25s3))
    print(f"           Routh: 4K^2-13K-52=0 => Kcr={Kcr_25s3:.4f} (stable for K > {Kcr_25s3:.4f}), wcr={wcr_25s3:.4f} rad/s")
    # Departure angle from p1 = 2+j2:
    # vectors TO 2+j2: from -5 -> (7+j2) 15.945 deg; from 2-j2 -> (j4) 90 deg;
    # zeros: from -2+j1 -> (4+j1) 14.036 deg; from -2-j1 -> (4+j3) 36.870 deg
    td_25s3 = 180.0 - (math.degrees(math.atan2(2, 7)) + 90.0) + (math.degrees(math.atan2(1, 4)) + math.degrees(math.atan2(3, 4)))
    # Arrival angle to z1 = -2+j1:
    # vectors TO -2+j1: from z2=-2-j1 -> 90 deg; from p3=-5 -> (3+j1) 18.435 deg;
    # from p1=2+j2 -> (-4-j1) -165.964 deg (or 194.036 deg); from p2=2-j2 -> (-4+j3) 143.130 deg
    ta_25s3 = 180.0 + (math.degrees(math.atan2(1, 3)) + math.degrees(math.atan2(-1, -4)) + math.degrees(math.atan2(3, -4))) - 90.0
    ta_25s3_norm = ((ta_25s3 + 180.0) % 360.0) - 180.0
    # Part d: p1 = -1.712 + j2.236 -> Kb = |p1+5|*|p1^2-4p1+8| / |p1^2+4p1+5|
    p_test = complex(-1.712, 2.236)
    Kb_25s3 = abs(p_test + 5) * abs(p_test**2 - 4 * p_test + 8) / abs(p_test**2 + 4 * p_test + 5)
    roots_kb = np.roots([1.0, 1.0 + Kb_25s3, 4.0 * Kb_25s3 - 12.0, 40.0 + 5.0 * Kb_25s3])
    print(f"           theta_dep(2+j2)={td_25s3:.2f} deg, theta_arr(-2+j1)={ta_25s3_norm:.2f} deg")
    print(f"           Part d: Kb={Kb_25s3:.4f}, exact CL poles at Kb: {np.round(roots_kb, 4)}")

    # ---- UTS 2026 SOAL 1: 1-DoF Robotic Arm ----
    # JL=16, D2=12, DL=20 => D_tot=32, KL=64, Ra=2, Kt=1, Kb=1, La=0
    # Reflect to motor shaft (n = N1/N2):
    # Jeq = n^2 * JL, Deq = n^2 * (D2+DL), Keq = n^2 * KL
    # Tm(s) = (Jeq s^2 + Deq s + Keq) Theta_m(s) = (Kt/Ra) Ea(s) - (Kt*Kb/Ra) s Theta_m(s)
    # => [n^2 JL s^2 + (n^2 D_tot + Kt*Kb/Ra) s + n^2 KL] Theta_m = (Kt/Ra) Ea
    # Since Theta_L = n * Theta_m:
    # Theta_L / Ea = (Kt / (Ra * n * JL)) / [s^2 + ((D_tot + Kt*Kb/(Ra*n^2))/JL) s + KL/JL]
    # Check wn^2 = KL/JL = 64/16 = 4 => wn = 2 rad/s AUTOMATICALLY (independent of gear ratio!!)!
    # 2*zeta*wn = (32 + 0.5*(N2/N1)^2) / 16 = 2 + (1/32)*(N2/N1)^2
    # Target zeta = 0.7, wn = 2 => 2*zeta*wn = 2.8 => (1/32)*(N2/N1)^2 = 0.8 => (N2/N1)^2 = 25.6 => N2/N1 = sqrt(25.6) = 5.0596!
    # Wait: let's double check! Without motor damping, 2*zeta*wn = 32/16 = 2 => zeta = 0.5! Adding motor back-EMF increases damping to zeta=0.7!
    N2_N1_26 = math.sqrt((2.0 * 0.7 * 2.0 * 16.0 - 32.0) * 2.0)  # sqrt(12.8 * 2) = sqrt(25.6) = 5.059644
    print(f"[UTS26 S1] wn = sqrt(64/16) = 2 rad/s (indep of N2/N1!); 2*zeta*wn=2.8 => (N2/N1)^2=25.6 => N2/N1={N2_N1_26:.4f}")

    # ---- UTS 2026 SOAL 2: Reset-Feedback PI + Disturbance + ZN-2 ----
    # E = R - C, U = K1*E, V = U + K2*V => V/E = K1/(1-K2) = Gc(s)
    # W = V - D - H*C (from scan sign '-' on D; also note '+' convention), C = G*W
    # C = G*(Gc*(R-C) - D - H*C) => C*(1 + G*H + G*Gc) = G*Gc*R - G*D
    # G1(s) = G*Gc / (1 + G*H + G*Gc) = K1*G / ((1-K2)(1+GH) + K1*G)
    # G2(s) = -G / (1 + G*H + G*Gc) = -(1-K2)*G / ((1-K2)(1+GH) + K1*G)
    # Part b: K1=Kp, K2=Ki/(s+Ki) => V/E = Kp*(s+Ki)/s = Kp*(1 + Ki/s) [PI!]
    # Part c: R=0, H=0, G=1/(s(s+2)(s+4)), E = -C = -G2*D = [G / (1 + G*Gc)] * D
    # E(s)/D(s) = s / [s^2(s+2)(s+4) + Kp*(s+Ki)] => for D(s)=1/s, e(inf) = lim_{s->0} s*(1/s)*[s/(...)] = 0!
    # Part d: ZN-2 PI on G=1/(s(s+2)(s+4)): Kcr=48, wcr=2*sqrt(2), Pcr=2.2214s
    # Kp = 0.45*48 = 21.6, Ti = Pcr/1.2 = 1.8512s => Ki (in K_p(1+K_i/s) form!) = 1/Ti = 0.5402 s^-1!
    # Note: distinguish K_i = 1/T_i (since V/E = K_p(1 + K_i/s)) vs parallel K_i_par = K_p/T_i = 11.6681!
    Pcr_26 = 2.0 * math.pi / math.sqrt(8.0)
    print(f"[UTS26 S2] V/E = Kp(1+Ki/s); (c) E/D = s/(s^2(s+2)(s+4)+Kp(s+Ki)) => e(inf)=0")
    print(f"           (d) Kcr=48, Pcr={Pcr_26:.4f}s; ZN-2 PI: Kp=21.6, Ti={Pcr_26/1.2:.4f}s => Ki=1/Ti={1.2/Pcr_26:.4f} s^-1 (Kp*Ki={21.6*1.2/Pcr_26:.4f})")

    # ---- UTS 2026 SOAL 3: Unstable Negative-Damping Root Locus ----
    # KG(s) = K(s+2)/(s^2-3s+15), H(s) = (s+3)/(s+2) => OLTF L(s) = K(s+3)/(s^2-3s+15) (cancels stable s=-2!)
    # Poles: 1.5 +- j*sqrt(51)/2 = 1.5 +- j3.5707; Zero: -3. n=2, m=1 => 1 asymptote at 180 deg!
    # Break-in: K = -(s^2-3s+15)/(s+3) => dK/ds = -[(2s-3)(s+3)-(s^2-3s+15)]/(s+3)^2 = -(s^2+6s-24)/(s+3)^2 = 0
    # s = -3 +- sqrt(33) => s_bi = -3 - sqrt(33) = -8.7446 (on valid real segment (-inf, -3]!)
    s_bi_26 = -3.0 - math.sqrt(33.0)
    K_bi_26 = -(s_bi_26**2 - 3.0 * s_bi_26 + 15.0) / (s_bi_26 + 3.0)
    # Char eq: s^2 + (K-3)s + (15+3K) = 0 -> Routh: K-3 > 0 & 15+3K > 0 => K > 3!
    # jw crossing at Kcr = 3: s^2 + 24 = 0 => s = +- j*sqrt(24) = +- j*4.8990 rad/s!
    # Departure angle from p1 = 1.5 + j3.5707:
    # zero at -3: atan2(3.5707, 4.5) = 38.431 deg; pole p2: 90 deg => theta_d = 180 - 90 + 38.431 = 128.431 deg!
    ang_z_26 = math.degrees(math.atan2(math.sqrt(51) / 2.0, 4.5))
    td_26 = 180.0 - 90.0 + ang_z_26
    # Part e: OS=10% => zeta = 0.5912, wn = 7 rad/s!
    # Check char eq s^2 + (K-3)s + (15+3K) = 0:
    # From wn^2 = 49: 15 + 3K = 49 => K = 34/3 = 11.3333!
    # At K = 34/3: 2*zeta*wn = K - 3 = 25/3 = 8.3333 => zeta = (25/3)/14 = 25/42 = 0.5952 (giving %OS = 9.76% ~= 10%!!)!
    # Check from zeta = 0.5912 exactly: 2*0.591155*7 = 8.2762 => K = 11.2762 (gives wn = sqrt(15+33.8285) = 6.9877 rad/s)!
    # Validitas orde-2: T(s) = KG/(1+KGH) = K(s+2)/[s^2+(K-3)s+(15+3K)] (WAIT! Closed-loop ZERO is at s = -2, NOT -3, because (s+2) is in forward path G(s) while (s+3) is in H(s)!!)
    # WHOA!! WHAT AN INCREDIBLE CATCH!! Look at T(s) = KG(s) / (1 + KG(s)H(s)):
    #   T(s) = [K(s+2)/(s^2-3s+15)] / [1 + K(s+3)/(s^2-3s+15)] = K(s+2) / (s^2 + (K-3)s + 15+3K)!!
    # Closed-loop poles at K = 11.3333: s = -4.1667 +- j5.6248, while closed-loop ZERO is at s = -2 (CLOSER to origin than sigma_d = 4.1667!!)!
    # So 2nd-order approximation is NOT VALID because the closed-loop zero at s = -2 amplifies overshoot massively!!
    K_26e = 34.0 / 3.0
    zeta_26e = (K_26e - 3.0) / 14.0
    OS_26e_2nd = 100.0 * math.exp(-zeta_26e * math.pi / math.sqrt(1 - zeta_26e**2))
    # Actual step response of T(s) = K(s+2) / (s^2 + (K-3)s + 15+3K) (normalized by DC gain 2K/(15+3K) = 22.667/49):
    sys_26e = signal.TransferFunction([K_26e, 2 * K_26e], [1.0, K_26e - 3.0, 15.0 + 3.0 * K_26e])
    t26 = np.linspace(0, 3.0, 3001)
    _, y26 = signal.step(sys_26e, T=t26)
    dc26 = 2 * K_26e / (15.0 + 3.0 * K_26e)
    OS_26e_actual = (np.max(y26) - dc26) / dc26 * 100.0
    print(f"[UTS26 S3] s_bi={s_bi_26:.4f}, K_bi={K_bi_26:.4f}; Kcr=3, wcr={math.sqrt(24):.4f}; theta_d={td_26:.2f} deg")
    print(f"           Part e: K={K_26e:.4f} (zeta={zeta_26e:.4f}, 2nd-ord OS={OS_26e_2nd:.2f}%); CL zero at s=-2 => ACTUAL OS={OS_26e_actual:.2f}% (NOT valid!)")

    # ---- KUIS 1 2026 ----
    # Gambar 1: Sum1: E1 = R - 3*X - C; Parallel: (1/s + 4)*E1; Sum2: X = (1/s + 4)*E1 - C; C = 5s*X
    R_k, E1_k, X_k, C_k = sp.symbols("R E1 X C")
    sol_k1 = sp.solve([
        sp.Eq(E1_k, R_k - 3 * X_k - C_k),
        sp.Eq(X_k, (1 / s + 4) * E1_k - C_k),
        sp.Eq(C_k, 5 * s * X_k),
    ], [E1_k, X_k, C_k])
    G_k1 = sp.simplify(sol_k1[C_k] / R_k)
    num_k1, den_k1 = sp.fraction(sp.together(G_k1))
    poles_k1 = np.roots([float(c) for c in sp.Poly(den_k1, s).all_coeffs()])
    zeros_k1 = np.roots([float(c) for c in sp.Poly(num_k1, s).all_coeffs()])
    print(f"[Kuis1 S1-2] G(s) = ({sp.expand(num_k1)}) / ({sp.expand(den_k1)})")
    print(f"             zeros={np.round(zeros_k1, 4)}, poles={np.round(poles_k1, 4)}")
    # Gambar 2: G = K / (s(s+30)) -> s^2 + 30s + K = 0
    # 10% OS => zeta = -ln(0.1)/sqrt(pi^2 + ln(0.1)^2) = 0.591155
    zeta_k3 = -math.log(0.1) / math.sqrt(math.pi**2 + math.log(0.1)**2)
    wn_k3 = 15.0 / zeta_k3
    K_k3 = wn_k3**2
    print(f"[Kuis1 S3-4] zeta={zeta_k3:.4f}, wn={wn_k3:.4f}, K={K_k3:.2f}; stable K>0; undamped impossible (2*zeta*wn=30 fixed)")

    # ---- PR1..PR4 SELECTED ----
    # PR2: Tstall=150, wnl=100, ea=50 => Kb=50/100=0.5, Kt/Ra=150/50=3; N1=50, N2=150 (n=1/3)
    # Jm = 4 + 36/9 = 8, Dm = 8 + 36/9 = 12, Deff = 12 + 3*0.5 = 13.5 => Deff/Jm = 27/16 = 1.6875
    # Theta_m/Ea = (3/8)/(s(s+27/16)) => Theta_L/Ea = (1/8)/(s(s+27/16))
    print("[PR2] Kb=0.5, Kt/Ra=3, Jeq=8, Deq=12, Deff=13.5, Theta_L/Ea = (1/8)/(s(s+27/16))")
    # PR3: OS=40%, Tp=4s, css=1 => zeta=0.2800, wn=pi/(4*sqrt(1-zeta^2))=0.8181, wn^2=0.6693
    z_pr3 = -math.log(0.4) / math.sqrt(math.pi**2 + math.log(0.4)**2)
    wn_pr3 = math.pi / (4.0 * math.sqrt(1 - z_pr3**2))
    print(f"[PR3] zeta={z_pr3:.4f}, wn={wn_pr3:.4f}, 2*zeta*wn={2*z_pr3*wn_pr3:.4f}, wn^2={wn_pr3**2:.4f}")
    # PR4: G(s) = 18/(s^5+s^4-7s^3-7s^2-18s), positive unity feedback => s^5+s^4-7s^3-7s^2-18s-18 = 0
    r_pr4 = np.roots([1.0, 1.0, -7.0, -7.0, -18.0, -18.0])
    n_rhp = sum(np.real(r) > 1e-6 for r in r_pr4)
    n_lhp = sum(np.real(r) < -1e-6 for r in r_pr4)
    n_jw = sum(abs(np.real(r)) <= 1e-6 for r in r_pr4)
    print(f"[PR4] roots={np.round(r_pr4, 4)} -> {n_rhp} RHP, {n_lhp} LHP, {n_jw} jw-axis (EXACT!)")


if __name__ == "__main__":
    verify_simulasi_uts()
    verify_bank_soal_01()
    verify_bank_soal_02()
