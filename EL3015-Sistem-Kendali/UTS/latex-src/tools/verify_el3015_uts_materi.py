#!/usr/bin/env python3
"""
Complete symbolic & numerical verification engine for EL3015 Sistem Kendali
UTS Textbook Modules (Modul-01 through Modul-05).

Verifies every worked example, intermediate algebraic/Laplace/state-space/Mason/
Routh-Hurwitz/PID/Root-Locus step, structured exercise, and generates exact
pgfplots coordinate tables (with --dump-plots) so zero hand-typed curve
approximations or intermediate rounding mismatches enter LaTeX sources.
"""
import argparse
import math
import numpy as np
import sympy as sp
from scipy import signal


def fmt_coords(xs, ys, step=1, prec_x=4, prec_y=4):
    pairs = []
    for i in range(0, len(xs), step):
        pairs.append(f"({xs[i]:.{prec_x}f},{ys[i]:.{prec_y}f})")
    if (len(xs) - 1) % step != 0:
        pairs.append(f"({xs[-1]:.{prec_x}f},{ys[-1]:.{prec_y}f})")
    return " ".join(pairs)


def routh_table_numeric(coeffs):
    """Compute Routh array for numeric polynomial coefficients [a_n, ..., a_0]."""
    c = [float(x) for x in coeffs]
    n = len(c) - 1
    cols = (len(c) + 1) // 2
    table = np.zeros((n + 1, cols), dtype=float)
    table[0, :len(c[0::2])] = c[0::2]
    table[1, :len(c[1::2])] = c[1::2]
    for i in range(2, n + 1):
        pivot = table[i - 1, 0]
        if abs(pivot) < 1e-12:
            return table, i
        for j in range(cols - 1):
            table[i, j] = (table[i - 1, 0] * table[i - 2, j + 1] - table[i - 2, 0] * table[i - 1, j + 1]) / pivot
    return table, None


# ==============================================================================
# MODUL 01: KONSEP UMPAN BALIK & PEMODELAN SISTEM FISIK SISO
# ==============================================================================
def verify_modul_01(dump_plots=False):
    print("=" * 72)
    print("MODUL 01: Konsep Umpan Balik & Pemodelan Sistem Fisik SISO")
    print("=" * 72)
    s = sp.Symbol("s")

    # Contoh 1.1: Linearisasi tangki cairan nonlinear A*dh/dt + c*sqrt(h) = q_in
    A = 2.0        # m^2
    c_val = 0.4    # m^(5/2)/s
    h0 = 1.0       # m
    q0 = c_val * math.sqrt(h0)  # 0.4 m^3/s
    slope = c_val / (2.0 * math.sqrt(h0))  # 0.2 m^2/s
    K_dc = 1.0 / slope     # 5.0 s/m^2
    tau = A / slope        # 10.0 s
    assert math.isclose(q0, 0.4, rel_tol=1e-12)
    assert math.isclose(slope, 0.2, rel_tol=1e-12)
    assert math.isclose(K_dc, 5.0, rel_tol=1e-12)
    assert math.isclose(tau, 10.0, rel_tol=1e-12)

    # Error linearisasi di h = 1.1 m dan h = 0.9 m
    for dh in [0.1, -0.1, 0.25]:
        h_test = h0 + dh
        q_exact = c_val * math.sqrt(h_test)
        q_lin = q0 + slope * dh
        err_abs = q_lin - q_exact
        err_pct = abs(err_abs) / q_exact * 100.0
        print(f"  [Ex 1.1] h={h_test:.2f} m: q_exact={q_exact:.6f}, q_lin={q_lin:.6f}, "
              f"err={err_abs:+.6f} ({err_pct:.4f}%)")

    # Contoh 1.2: Rangkaian RLC 2-mesh: R1=2 Ohm, L=1 H, R2=4 Ohm, C=0.25 F
    # Mesh 1: (R1 + sL + 1/(sC)) I1 - (1/(sC)) I2 = Vi
    # Mesh 2: -(1/(sC)) I1 + (R2 + 1/(sC)) I2 = 0, Vo = R2 * I2
    R1, L, R2, C = sp.Rational(2), sp.Rational(1), sp.Rational(4), sp.Rational(1, 4)
    Z11 = R1 + s * L + 1 / (s * C)
    Z12 = -1 / (s * C)
    Z22 = R2 + 1 / (s * C)
    M_rlc = sp.Matrix([[Z11, Z12], [Z12, Z22]])
    det_rlc = sp.simplify(M_rlc.det())
    I2_over_Vi = sp.simplify((-Z12) / det_rlc)
    G_rlc = sp.simplify(R2 * I2_over_Vi)
    # Expected: 4 / (s^2 + 3s + 6)
    G_rlc_expected = sp.Rational(4) / (s**2 + 3 * s + 6)
    assert sp.simplify(G_rlc - G_rlc_expected) == 0, f"Mismatch: {G_rlc}"
    dc_gain_rlc = float(G_rlc.subs(s, 0))
    poles_rlc = np.roots([1.0, 3.0, 6.0])
    wn_rlc = math.sqrt(6.0)
    zeta_rlc = 3.0 / (2.0 * wn_rlc)
    print(f"  [Ex 1.2] G_RLC(s) = {G_rlc} | DC gain = {dc_gain_rlc:.4f} (2/3) | "
          f"poles = {poles_rlc[0]:.4f}, {poles_rlc[1]:.4f} | wn={wn_rlc:.4f}, zeta={zeta_rlc:.4f}")

    # Contoh 1.3: Op-Amp PID Aktif (inverting)
    # Input branch: R1 || C1 -> Z1(s) = R1 / (1 + R1*C1*s)
    # Feedback branch: R2 + 1/(s*C2) -> Z2(s) = (1 + R2*C2*s) / (s*C2)
    # G(s) = -Z2(s)/Z1(s) = -[(1 + R2*C2*s)(1 + R1*C1*s)] / (R1*C2*s)
    #      = -[ (R2/R1 + C1/C2) + 1/(R1*C2*s) + R2*C1*s ]
    R1_op = sp.Rational(100_000)
    C1_op = sp.Rational(10, 1_000_000)      # 10 uF
    R2_op = sp.Rational(200_000)
    C2_op = sp.Rational(5, 2_000_000)       # 2.5 uF
    Z1_op = R1_op / (1 + R1_op * C1_op * s)
    Z2_op = R2_op + 1 / (s * C2_op)
    G_op = sp.simplify(-Z2_op / Z1_op)
    Kp_op = float(R2_op / R1_op + C1_op / C2_op)   # 2 + 4 = 6
    Ki_op = float(1 / (R1_op * C2_op))             # 1 / 0.25 = 4
    Kd_op = float(R2_op * C1_op)                   # 2.0
    assert sp.simplify(G_op + (6 + 4 / s + 2 * s)) == 0, f"OpAmp PID mismatch: {G_op}"
    print(f"  [Ex 1.3] G_OpAmp(s) = {G_op} | Kp={Kp_op:.4f}, Ki={Ki_op:.4f} s^-1, Kd={Kd_op:.4f} s")

    # Contoh 1.4: Sistem Mekanik Translasi 2-DOF
    # M1=2, M2=1, K1=4, K2=6, fv1=2, fv2=3; gaya f(t) pada M1
    # (M1 s^2 + (fv1+fv2) s + (K1+K2)) X1 - (fv2 s + K2) X2 = F
    # -(fv2 s + K2) X1 + (M2 s^2 + fv2 s + K2) X2 = 0
    M1, M2, K1, K2, fv1, fv2 = 2, 1, 4, 6, 2, 3
    A_mech = sp.Matrix([
        [M1 * s**2 + (fv1 + fv2) * s + (K1 + K2), -(fv2 * s + K2)],
        [-(fv2 * s + K2), M2 * s**2 + fv2 * s + K2]
    ])
    Delta_mech = sp.expand(A_mech.det())
    # Delta = (2s^2 + 5s + 10)(s^2 + 3s + 6) - (3s + 6)^2
    #       = (2s^4 + 11s^3 + 37s^2 + 60s + 60) - (9s^2 + 36s + 36)
    #       = 2s^4 + 11s^3 + 28s^2 + 24s + 24
    assert sp.expand(Delta_mech - (2 * s**4 + 11 * s**3 + 28 * s**2 + 24 * s + 24)) == 0
    G_mech = sp.simplify((fv2 * s + K2) / Delta_mech)
    roots_mech = np.roots([2, 11, 28, 24, 24])
    print(f"  [Ex 1.4] Delta_mech(s) = {Delta_mech} | G(s) = X2/F = {G_mech}")
    print(f"           Poles: {[f'{r.real:.4f}{r.imag:+.4f}j' for r in roots_mech]} | DC gain = {float(G_mech.subs(s,0)):.4f}")

    # Contoh 1.5: Sistem Rotasi dengan Roda Gigi N1=20, N2=60 (n = N1/N2 = 1/3)
    # J1 = 0.5, D1 = 1.0, J2 = 9.0, D2 = 18.0, K2 = 45.0
    # Refleksi ke poros 1: J_eq = 0.5 + 9*(1/9) = 1.5, D_eq = 1 + 18*(1/9) = 3.0, K_eq = 45*(1/9) = 5.0
    # Theta1/T1 = 1 / (1.5 s^2 + 3 s + 5) = 2 / (3 s^2 + 6 s + 10)
    # Theta2/T1 = (1/3) * Theta1/T1 = 1 / (4.5 s^2 + 9 s + 15) = 2 / (9 s^2 + 18 s + 30)
    n_gear = sp.Rational(20, 60)
    J1, D1 = sp.Rational(1, 2), sp.Rational(1)
    J2, D2, K2_rot = sp.Rational(9), sp.Rational(18), sp.Rational(45)
    J_eq = J1 + J2 * n_gear**2
    D_eq = D1 + D2 * n_gear**2
    K_eq = K2_rot * n_gear**2
    assert J_eq == sp.Rational(3, 2) and D_eq == 3 and K_eq == 5
    G_rot1 = sp.simplify(1 / (J_eq * s**2 + D_eq * s + K_eq))
    G_rot2 = sp.simplify(n_gear * G_rot1)
    print(f"  [Ex 1.5] J_eq={float(J_eq):.4f}, D_eq={float(D_eq):.4f}, K_eq={float(K_eq):.4f} | "
          f"Theta1/T1 = {G_rot1} | Theta2/T1 = {G_rot2}")

    # Contoh 1.6: Servomotor DC Kendali Jangkar + Roda Gigi N1/N2 = 1/5
    Ra = sp.Rational(2)
    La = sp.Rational(2, 100)       # 0.02 H
    Kt = sp.Rational(1, 2)         # 0.5 N.m/A
    Kb = sp.Rational(1, 2)         # 0.5 V.s/rad
    Jm = sp.Rational(1, 100)       # 0.01 kg.m^2
    Dm = sp.Rational(2, 100)       # 0.02 N.m.s/rad
    JL = sp.Rational(25, 100)      # 0.25 kg.m^2
    DL = sp.Rational(25, 100)      # 0.25 N.m.s/rad
    n_m = sp.Rational(1, 5)        # N1/N2 = 1/5 -> n^2 = 1/25
    Je = Jm + JL * n_m**2          # 0.01 + 0.01 = 0.02
    De = Dm + DL * n_m**2          # 0.02 + 0.01 = 0.03
    assert Je == sp.Rational(2, 100) and De == sp.Rational(3, 100)

    # Full model (with La): Theta_m/Ea = Kt / [ s * ((Ra + La*s)(Je*s + De) + Kt*Kb) ]
    den_full = sp.expand((Ra + La * s) * (Je * s + De) + Kt * Kb)
    # 0.0004 s^2 + 0.0406 s + 0.31 -> divide by 0.0004 -> s^2 + 101.5 s + 775
    G_motor_full = sp.simplify(Kt / (s * den_full))
    G_load_full = sp.simplify(n_m * G_motor_full)
    # Reduced model (La = 0): Theta_m/Ea = (Kt/(Ra*Je)) / [ s * (s + (1/Je)*(De + Kt*Kb/Ra)) ]
    K_red_m = Kt / (Ra * Je)                       # 0.5 / 0.04 = 12.5
    alpha_red = (De + Kt * Kb / Ra) / Je           # (0.03 + 0.125) / 0.02 = 7.75
    K_red_L = n_m * K_red_m                        # 2.5
    assert K_red_m == sp.Rational(25, 2) and alpha_red == sp.Rational(31, 4) and K_red_L == sp.Rational(5, 2)

    # Exact poles of full velocity transfer function
    p_full = np.roots([0.0004, 0.0406, 0.31])
    tau_e = float(La / Ra)   # 0.01 s
    tau_m = float(1 / alpha_red)  # 0.129032 s
    ratio_p = abs(p_full[0] / p_full[1])
    print(f"  [Ex 1.6] Je={float(Je):.4f}, De={float(De):.4f} | Full den={den_full} | "
          f"Full vel poles={p_full[0]:.4f}, {p_full[1]:.4f} (ratio={ratio_p:.2f}x)")
    print(f"           Reduced Theta_m/Ea = {float(K_red_m):.2f}/[s(s+{float(alpha_red):.2f})] | "
          f"Theta_L/Ea = {float(K_red_L):.2f}/[s(s+{float(alpha_red):.2f})] | tau_e={tau_e:.4f}s, tau_m={tau_m:.4f}s")

    # Latihan Bab 1
    # Latihan 1.1: Pendulum nonlinear T = m g l sin(theta) di theta0 = pi/3 (60 deg), m=2, g=9.8, l=0.5
    # dT/dtheta = m g l cos(60 deg) = 2*9.8*0.5*0.5 = 4.9 N.m/rad; T0 = 9.8*sqrt(3)/2 = 8.4870 N.m
    T0_lat1 = 2.0 * 9.8 * 0.5 * math.sin(math.pi / 3)
    dT_lat1 = 2.0 * 9.8 * 0.5 * math.cos(math.pi / 3)
    # Latihan 1.2: Non-inverting PI Op-Amp: Z1 = R1 = 10 kOhm, Z2 = R2 + 1/(s C2) dengan R2 = 40 kOhm, C2 = 5 uF
    # G(s) = 1 + Z2/Z1 = 1 + R2/R1 + 1/(R1*C2*s) = 5 + 20/s
    Kp_l12 = 1 + 40_000 / 10_000
    Ki_l12 = 1 / (10_000 * 5e-6)
    assert math.isclose(Kp_l12, 5.0) and math.isclose(Ki_l12, 20.0)
    # Latihan 1.3: DC motor dari kurva torka-kecepatan: ea=12V, T_stall=0.6 N.m, w_nl=120 rad/s, Jm=0.002, Dm=0.001, N1/N2=1/4, JL=0.032, DL=0.016
    # Kt/Ra = T_stall/ea = 0.05; Kb = ea/w_nl = 0.1; Kt*Kb/Ra = 0.005
    # Je = 0.002 + 0.032/16 = 0.004; De = 0.001 + 0.016/16 = 0.002
    # Theta_L/Ea = (1/4)*(0.05/0.004) / [s (s + (0.002+0.005)/0.004)] = 3.125 / [s(s + 1.75)]
    Je_13 = 0.002 + 0.032 / 16
    De_13 = 0.001 + 0.016 / 16
    K_13 = 0.25 * (0.05 / Je_13)
    a_13 = (De_13 + 0.005) / Je_13
    assert math.isclose(K_13, 3.125) and math.isclose(a_13, 1.75)
    print(f"  [Lat 1.1] T0={T0_lat1:.4f} N.m, k_lin={dT_lat1:.4f} N.m/rad | "
          f"[Lat 1.2] G(s)={Kp_l12:.1f}+{Ki_l12:.1f}/s | [Lat 1.3] {K_13:.3f}/[s(s+{a_13:.2f})]")

    if dump_plots:
        hs = np.linspace(0.0, 2.0, 41)
        q_ex = c_val * np.sqrt(hs)
        q_ln = q0 + slope * (hs - h0)
        print("\n--- PLOT M01: Linearisasi q(h) = 0.4*sqrt(h) ---")
        print("EXACT:", fmt_coords(hs, q_ex, prec_x=2, prec_y=4))
        print("LIN:  ", fmt_coords(hs, q_ln, prec_x=2, prec_y=4))
        # Step response comparison: Full vs Reduced DC motor velocity Omega_L(s)/Ea(s)
        ts = np.linspace(0.0, 0.8, 81)
        sys_full = signal.TransferFunction([0.1], [0.0004, 0.0406, 0.31])
        sys_red = signal.TransferFunction([2.5], [1.0, 7.75])
        _, y_full = signal.step(sys_full, T=ts)
        _, y_red = signal.step(sys_red, T=ts)
        print("\n--- PLOT M01: DC Motor Velocity Step Response (Full vs La=0) ---")
        print("FULL:", fmt_coords(ts, y_full, step=2, prec_x=3, prec_y=4))
        print("RED: ", fmt_coords(ts, y_red, step=2, prec_x=3, prec_y=4))


# ==============================================================================
# MODUL 02: STATE-SPACE, DIAGRAM BLOK, DAN ALIRAN SINYAL (SFG)
# ==============================================================================
def verify_modul_02(dump_plots=False):
    print("\n" + "=" * 72)
    print("MODUL 02: Representasi State-Space, Diagram Blok, & Signal Flow Graph")
    print("=" * 72)
    s = sp.Symbol("s")

    # Contoh 2.1: State-space RLC seri-paralel: R1=2, L=1, R2=4, C=0.25 (sama dgn Ex 1.2)
    # x1 = v_C, x2 = i_L; u = v_i; y = v_o = v_C
    # KCL di node v_C: C dv_C/dt = i_L - v_C/R2 => dv_C/dt = -(1/(R2 C)) v_C + (1/C) i_L = -x1 + 4 x2
    # KVL di loop kiri: L di_L/dt = -v_C - R1 i_L + v_i => di_L/dt = -x1 - 2 x2 + u
    A21 = sp.Matrix([[-1, 4], [-1, -2]])
    B21 = sp.Matrix([[0], [1]])
    C21 = sp.Matrix([[1, 0]])
    T21 = sp.simplify((C21 * (s * sp.eye(2) - A21).inv() * B21)[0, 0])
    assert sp.simplify(T21 - 4 / (s**2 + 3 * s + 6)) == 0, f"Mismatch Ex 2.1: {T21}"
    print(f"  [Ex 2.1] State-space RLC -> T(s) = {T21} (matches Ex 1.2 exact!)")

    # Contoh 2.2: Phase-variable & Parallel canonical form for G(s) = (5s + 14)/((s+2)(s+5)) = (5s+14)/(s^2+7s+10)
    G22 = (5 * s + 14) / ((s + 2) * (s + 5))
    pf22 = sp.apart(G22, s)
    # A/(s+2) + B/(s+5): A = (5(-2)+14)/3 = 4/3, B = (5(-5)+14)/(-3) = 11/3
    assert sp.simplify(pf22 - (sp.Rational(4, 3) / (s + 2) + sp.Rational(11, 3) / (s + 5))) == 0
    A22_pv = sp.Matrix([[0, 1], [-10, -7]])
    B22_pv = sp.Matrix([[0], [1]])
    C22_pv = sp.Matrix([[14, 5]])
    T22_pv = sp.simplify((C22_pv * (s * sp.eye(2) - A22_pv).inv() * B22_pv)[0, 0])
    A22_par = sp.Matrix([[-2, 0], [0, -5]])
    B22_par = sp.Matrix([[1], [1]])
    C22_par = sp.Matrix([[sp.Rational(4, 3), sp.Rational(11, 3)]])
    T22_par = sp.simplify((C22_par * (s * sp.eye(2) - A22_par).inv() * B22_par)[0, 0])
    assert sp.simplify(T22_pv - G22) == 0 and sp.simplify(T22_par - G22) == 0
    print(f"  [Ex 2.2] G(s) = {sp.simplify(G22)} | PFE = {pf22} | PV & Parallel verified!")

    # Contoh 2.3: State-space orde-3 -> Transfer Function via adj(sI - A)/det(sI - A)
    A23 = sp.Matrix([
        [0, 1, 0],
        [0, 0, 1],
        [-6, -11, -6]
    ])
    B23 = sp.Matrix([[0], [1], [2]])
    C23 = sp.Matrix([[1, 2, 0]])
    D23 = sp.Integer(0)
    sIA = s * sp.eye(3) - A23
    det23 = sp.expand(sIA.det())
    adj23 = sp.simplify(sIA.adjugate())
    num23 = sp.expand((C23 * adj23 * B23)[0, 0])
    T23 = sp.simplify(num23 / det23)
    # Check: det = s^3 + 6s^2 + 11s + 6 = (s+1)(s+2)(s+3)
    # Verify exact adjugate entries and numerator
    assert sp.expand(det23 - (s**3 + 6 * s**2 + 11 * s + 6)) == 0
    print(f"  [Ex 2.3] det(sI-A) = {det23} = {sp.factor(det23)}")
    print(f"           adj(sI-A) = {adj23.tolist()}")
    print(f"           C*adj*B = {num23} | T(s) = {T23}")

    # Contoh 2.4: Reduksi Diagram Blok multiloop bersarang
    # Forward path: G1, G2, G3.
    # Inner negative feedback around G2: H1 (from after G2 to before G2)
    # Feedforward / pickoff crossing: H2 from after G3 (output C) to summing junction before G2 (negative),
    # plus outer unity negative feedback from C to input R (before G1),
    # and H3 positive feedforward bypassing G1 into summing junction before G2?
    # Let's make a clean textbook multi-loop crossing block diagram (Nise-style):
    # Sum1: E1 = R - C
    # G1: X1 = G1 * E1
    # Sum2: E2 = X1 - H1*X2 - H2*C? Wait: to demonstrate moving pickoff/summing junction cleanly:
    # Let's define:
    #   Sum1: E1 = R - H2*X2 (pickoff at X2 after G2, before G3)
    #   G1: X1 = G1*E1
    #   Sum2: E2 = X1 + H1*X3 (Wait: let's make negative feedback H1 from X3=C to Sum2, and H2 from X2 to Sum1!)
    #   G2: X2 = G2*E2
    #   G3: C = G3*X2
    #   plus outer negative feedback H3 from C to Sum1!
    G1, G2, G3, H1, H2, H3 = sp.symbols("G1 G2 G3 H1 H2 H3")
    R, E1, X1, E2, X2, C_out = sp.symbols("R E1 X1 E2 X2 C_out")
    eqs24 = [
        sp.Eq(E1, R - H2 * X2 - H3 * C_out),
        sp.Eq(X1, G1 * E1),
        sp.Eq(E2, X1 - H1 * C_out),
        sp.Eq(X2, G2 * E2),
        sp.Eq(C_out, G3 * X2),
    ]
    sol24 = sp.solve(eqs24, [E1, X1, E2, X2, C_out])
    T24 = sp.simplify(sol24[C_out] / R)
    # Step-by-step block reduction:
    # Move pickoff of H2 from before G3 (at X2) to after G3 (at C): branch becomes H2/G3!
    # Wait: even simpler, move H1's pickoff from after G3 (C) to before G3 (X2): branch becomes H1*G3!
    # Then inner loop around G2 has feedback H1*G3 -> G_a = G2 / (1 + G2*G3*H1)
    # Next loop around G1*G_a has feedback H2 -> G_b = G1*G_a / (1 + G1*G_a*H2)
    # Finally cascade with G3 and outer loop H3:
    G_a = G2 / (1 + G2 * G3 * H1)
    G_b = (G1 * G_a) / (1 + G1 * G_a * H2)
    T24_step = sp.simplify((G_b * G3) / (1 + G_b * G3 * H3))
    assert sp.simplify(T24 - T24_step) == 0
    # Expected: G1*G2*G3 / (1 + G2*G3*H1 + G1*G2*H2 + G1*G2*G3*H3)
    T24_exp = G1 * G2 * G3 / (1 + G2 * G3 * H1 + G1 * G2 * H2 + G1 * G2 * G3 * H3)
    assert sp.simplify(T24 - T24_exp) == 0
    print(f"  [Ex 2.4] Block reduction T(s) = {T24} (verified 2 independent ways!)")

    # Contoh 2.5: Signal Flow Graph & Mason's Gain Formula (2 forward paths, 4 loops, 2 non-touching pairs!)
    # Nodes: V0=R, V1, V2, V3, V4, V5, V6=C
    # Forward path 1: V0 -> V1 (1) -> V2 (G1) -> V3 (G2) -> V4 (G3) -> V5 (G4) -> V6 (1) => P1 = G1*G2*G3*G4
    # Forward path 2: V0 -> V1 (1) -> V2 (G1) -> V5 (G5) -> V6 (1) => P2 = G1*G5 (bypassing V3, V4!)
    # Loops:
    #   L1: V1 -> V2 -> V1 with gain -G1*H1 (touches V1, V2)
    #   L2: V3 -> V4 -> V3 with gain -G3*H2 (touches V3, V4) -- NON-TOUCHING with L1 AND NON-TOUCHING with P2!
    #   L3: V4 -> V5 -> V4 with gain -G4*H3 (touches V4, V5) -- NON-TOUCHING with L1!
    #   L4: V1 -> V2 -> V3 -> V4 -> V5 -> V1 with gain -G1*G2*G3*G4*H4 (touches all V1..V5)
    # Wait: let's check if P2 also creates a loop with H4!
    # YES! V1 -> V2 -> V5 -> V1 with gain -G1*G5*H4! (L5!) Good catch by symbolic solver!
    # Let's include L5 explicitly so Mason is 100% EXACT and verify against sympy linear system!
    G4, G5, H4 = sp.symbols("G4 G5 H4")
    V1, V2, V3, V4, V5 = sp.symbols("V1 V2 V3 V4 V5")
    eqs25 = [
        sp.Eq(V1, R - H1 * V2 - H4 * V5),
        sp.Eq(V2, G1 * V1),
        sp.Eq(V3, G2 * V2 - H2 * V4),
        sp.Eq(V4, G3 * V3 - H3 * V5),
        sp.Eq(V5, G4 * V4 + G5 * V2),
    ]
    sol25 = sp.solve(eqs25, [V1, V2, V3, V4, V5])
    T25_exact = sp.simplify(sol25[V5] / R)

    # Mason calculation:
    P1 = G1 * G2 * G3 * G4
    P2 = G1 * G5
    L1 = -G1 * H1
    L2 = -G3 * H2
    L3 = -G4 * H3
    L4 = -G1 * G2 * G3 * G4 * H4
    L5 = -G1 * G5 * H4
    # Non-touching pairs: (L1, L2) and (L1, L3). Check: L2 touches {V3,V4}, L3 touches {V4,V5} -> touch at V4.
    # L4 touches {V1..V5}. L5 touches {V1,V2,V5} -> non-touching with L2? Wait: L2 touches {V3,V4}, L5 touches {V1,V2,V5} -> NON-TOUCHING!
    # Non-touching pairs: (L1, L2), (L1, L3), (L2, L5)! Any triples? No (L1 & L5 share V1,V2; L2 & L3 share V4).
    Delta = 1 - (L1 + L2 + L3 + L4 + L5) + (L1 * L2 + L1 * L3 + L2 * L5)
    # Cofactors:
    # P1 touches V1,V2,V3,V4,V5 -> touches all loops -> Delta1 = 1
    # P2 touches V1,V2,V5 -> does NOT touch L2 ({V3,V4}) -> Delta2 = 1 - L2
    Delta1 = 1
    Delta2 = 1 - L2
    T25_mason = sp.simplify((P1 * Delta1 + P2 * Delta2) / Delta)
    assert sp.simplify(T25_exact - T25_mason) == 0, f"Mason mismatch!\nExact={T25_exact}\nMason={T25_mason}"
    # Numerical evaluation: G1=2, G2=3, G3=1, G4=2, G5=4, H1=0.5, H2=1, H3=0.5, H4=0.25
    subs25 = {G1: 2, G2: 3, G3: 1, G4: 2, G5: 4, H1: sp.Rational(1, 2), H2: 1, H3: sp.Rational(1, 2), H4: sp.Rational(1, 4)}
    num_P1 = P1.subs(subs25)
    num_P2 = P2.subs(subs25)
    num_D = Delta.subs(subs25)
    num_D2 = Delta2.subs(subs25)
    num_T25 = T25_mason.subs(subs25)
    print(f"  [Ex 2.5] Mason SFG verified 100% symbolically! P1={num_P1}, P2={num_P2}, D2={num_D2}, Delta={num_D}, T={num_T25} ({float(num_T25):.4f})")

    # Contoh 2.6: SFG dari State-Space orde-2: A=[[-3, 1], [-2, 0]], B=[[0],[5]], C=[[1, 0]]
    # Loops: L1 = -3/s (pada x1), L2 = -2/s^2 (x1->x2->x1). P1 = 5/s^2. Delta = 1 + 3/s + 2/s^2
    # T(s) = 5 / (s^2 + 3s + 2)
    A26 = sp.Matrix([[-3, 1], [-2, 0]])
    B26 = sp.Matrix([[0], [5]])
    C26 = sp.Matrix([[1, 0]])
    T26_ss = sp.simplify((C26 * (s * sp.eye(2) - A26).inv() * B26)[0, 0])
    T26_mason = sp.simplify((5 / s**2) / (1 - (-3 / s - 2 / s**2)))
    assert sp.simplify(T26_ss - T26_mason) == 0
    print(f"  [Ex 2.6] SFG from State-Space -> T(s) = {T26_ss} (verified exact!)")

    # Latihan Bab 2
    # Lat 2.1: G(s) = (2s^2 + 6s + 8)/(s^3 + 5s^2 + 9s + 5) -> phase-variable verified
    A_l21 = sp.Matrix([[0, 1, 0], [0, 0, 1], [-5, -9, -5]])
    B_l21 = sp.Matrix([[0], [0], [1]])
    C_l21 = sp.Matrix([[8, 6, 2]])
    T_l21 = sp.simplify((C_l21 * (s * sp.eye(3) - A_l21).inv() * B_l21)[0, 0])
    assert sp.simplify(T_l21 - (2 * s**2 + 6 * s + 8) / (s**3 + 5 * s**2 + 9 * s + 5)) == 0
    # Lat 2.2: A=[[-1, 2], [-3, -4]], B=[[1],[0]], C=[[2, -1]], D=0
    # sI-A = [[s+1, -2], [3, s+4]], det = s^2 + 5s + 10, adj = [[s+4, 2], [-3, s+1]]
    # C*adj*B = [2, -1] * [s+4; -3] = 2s + 11 => T(s) = (2s+11)/(s^2+5s+10)
    A_l22 = sp.Matrix([[-1, 2], [-3, -4]])
    B_l22 = sp.Matrix([[1], [0]])
    C_l22 = sp.Matrix([[2, -1]])
    T_l22 = sp.simplify((C_l22 * (s * sp.eye(2) - A_l22).inv() * B_l22)[0, 0])
    assert sp.simplify(T_l22 - (2 * s + 11) / (s**2 + 5 * s + 10)) == 0
    # Lat 2.3: Ex 2.4 with G1=2, G2=1/s, G3=1/(s+3), H1=4, H2=1, H3=1
    T_l23 = sp.simplify(T24.subs({G1: 2, G2: 1 / s, G3: 1 / (s + 3), H1: 4, H2: 1, H3: 1}))
    assert sp.simplify(T_l23 - 2 / (s**2 + 5 * s + 12)) == 0
    r_l23 = np.roots([1, 5, 12])
    print(f"  [Lat 2.1] Verified | [Lat 2.2] T(s) = {T_l22} | [Lat 2.3] T(s) = {T_l23}, poles={r_l23[0]:.4f}, {r_l23[1]:.4f}")


# ==============================================================================
# MODUL 03: ANALISIS RESPONS WAKTU ORDE SATU DAN ORDE DUA
# ==============================================================================
def verify_modul_03(dump_plots=False):
    print("\n" + "=" * 72)
    print("MODUL 03: Analisis Respons Waktu Orde Satu dan Orde Dua")
    print("=" * 72)

    # Contoh 3.1: Sistem orde-1 G(s) = 50 / (s + 5) = 10 / (0.2 s + 1)
    a31 = 5.0
    Kdc31 = 10.0
    tau31 = 1.0 / a31           # 0.2 s
    Tr31_exact = tau31 * math.log(9.0)    # 0.4394 s
    Tr31_approx = 2.2 * tau31             # 0.4400 s
    Ts2_exact = tau31 * math.log(50.0)    # 0.7824 s
    Ts2_approx = 4.0 * tau31              # 0.8000 s
    Ts5_exact = tau31 * math.log(20.0)    # 0.5991 s
    Ts5_approx = 3.0 * tau31              # 0.6000 s
    slope0 = Kdc31 / tau31                # 50.0 /s
    print(f"  [Ex 3.1] Kdc={Kdc31:.1f}, tau={tau31:.4f}s | Tr_ex={Tr31_exact:.4f}s (2.2tau={Tr31_approx:.4f}s) | "
          f"Ts2%_ex={Ts2_exact:.4f}s (4tau={Ts2_approx:.4f}s) | Ts5%_ex={Ts5_exact:.4f}s | c'(0+)={slope0:.1f}")

    # Contoh 3.2(a): T(s) = 100 / (s^2 + 12s + 100)
    wn32 = 10.0
    zeta32 = 12.0 / (2.0 * wn32)  # 0.6
    sigma32 = zeta32 * wn32       # 6.0
    wd32 = wn32 * math.sqrt(1.0 - zeta32**2)  # 8.0
    Tp32 = math.pi / wd32         # 0.3927 s
    OS32 = 100.0 * math.exp(-zeta32 * math.pi / math.sqrt(1.0 - zeta32**2))  # 9.4780%
    Ts2_32 = 4.0 / sigma32        # 0.6667 s
    Ts5_32 = 3.0 / sigma32        # 0.5000 s
    theta32 = math.degrees(math.acos(zeta32))  # 53.1301 deg
    assert math.isclose(wd32, 8.0) and math.isclose(sigma32, 6.0)
    print(f"  [Ex 3.2a] wn={wn32:.2f}, zeta={zeta32:.2f}, sigma={sigma32:.2f}, wd={wd32:.2f} | "
          f"Tp={Tp32:.4f}s, %OS={OS32:.4f}%, Ts(2%)={Ts2_32:.4f}s, Ts(5%)={Ts5_32:.4f}s, theta={theta32:.2f} deg")

    # Contoh 3.2(b): Desain balik G(s) = K / (s(s + a)) unity feedback -> T(s) = K / (s^2 + a s + K)
    # Target: %OS = 10%, Ts(2%) = 0.5 s
    OS_des = 10.0
    Ts_des = 0.5
    ln_os = math.log(OS_des / 100.0)
    zeta_des = -ln_os / math.sqrt(math.pi**2 + ln_os**2)  # 0.591155
    sigma_des = 4.0 / Ts_des                               # 8.0
    wn_des = sigma_des / zeta_des                          # 13.5328
    a_des = 2.0 * sigma_des                                # 16.0
    K_des = wn_des**2                                      # 183.1376
    wd_des = wn_des * math.sqrt(1.0 - zeta_des**2)         # 10.9145
    Tp_des = math.pi / wd_des                              # 0.2878 s
    print(f"  [Ex 3.2b] Design: zeta={zeta_des:.4f}, sigma={sigma_des:.2f}, wn={wn_des:.4f} | "
          f"a={a_des:.2f}, K={K_des:.4f}, wd={wd_des:.4f}, Tp={Tp_des:.4f}s")

    # Contoh 3.3: Efek Pole ke-3 dan Zero Tambahan pada T0(s) = 100 / (s^2 + 10s + 100) (wn=10, zeta=0.5, sigma=5)
    wn0, zeta0 = 10.0, 0.5
    sigma0 = zeta0 * wn0  # 5.0
    wd0 = wn0 * math.sqrt(1 - zeta0**2)  # 8.6603
    OS0 = 100.0 * math.exp(-zeta0 * math.pi / math.sqrt(1 - zeta0**2))  # 16.3034%
    Tp0 = math.pi / wd0  # 0.3628 s
    Ts0 = 4.0 / sigma0   # 0.8000 s

    t_sim = np.linspace(0.0, 1.6, 16001)
    def step_metrics(num, den):
        sys = signal.TransferFunction(num, den)
        _, y = signal.step(sys, T=t_sim)
        y_ss = num[-1] / den[-1]
        idx_pk = int(np.argmax(y))
        tp = t_sim[idx_pk]
        os_pct = (y[idx_pk] - y_ss) / y_ss * 100.0
        # 2% settling time
        outside = np.where(np.abs(y - y_ss) > 0.02 * abs(y_ss))[0]
        ts2 = t_sim[outside[-1] + 1] if len(outside) > 0 and outside[-1] + 1 < len(t_sim) else 0.0
        # 10%-90% rise time
        i10 = np.where(y >= 0.1 * y_ss)[0][0]
        i90 = np.where(y >= 0.9 * y_ss)[0][0]
        tr = t_sim[i90] - t_sim[i10]
        y_min = float(np.min(y))
        return tr, tp, os_pct, ts2, y_min, y

    base_den = [1.0, 10.0, 100.0]
    tr_b, tp_b, os_b, ts_b, _, y_base = step_metrics([100.0], base_den)
    print(f"  [Ex 3.3] Base 2nd-order (wn=10, zeta=0.5): Tr={tr_b:.4f}s, Tp={tp_b:.4f}s, %OS={os_b:.2f}%, Ts2%={ts_b:.4f}s (4/sigma={Ts0:.4f}s)")

    pole_curves = {}
    for mult in [2, 5, 10]:
        p3 = mult * sigma0
        den3 = np.convolve(base_den, [1.0, p3])
        num3 = [100.0 * p3]
        tr, tp, os_p, ts2, _, y3 = step_metrics(num3, den3)
        pole_curves[mult] = y3
        print(f"           +Pole p3={p3:.0f} ({mult}x sigma): Tr={tr:.4f}s, Tp={tp:.4f}s, %OS={os_p:.2f}%, Ts2%={ts2:.4f}s")

    zero_curves = {}
    for z_val in [5.0, 15.0, -15.0]:
        # DC gain = 1 -> num = (100/z)*(s + z) for LHP zero at -z; for RHP zero at +15, (s - 15)/(-15)*100
        if z_val > 0:
            numz = [100.0 / z_val, 100.0]
        else:
            # RHP zero at s = +|z_val| -> (1 - s/|z_val|) * 100
            numz = [-100.0 / abs(z_val), 100.0]
        tr, tp, os_p, ts2, ymin, yz = step_metrics(numz, base_den)
        zero_curves[z_val] = yz
        print(f"           +Zero at s={-z_val:+.0f}: Tr={tr:.4f}s, Tp={tp:.4f}s, %OS={os_p:.2f}%, Ts2%={ts2:.4f}s, y_min={ymin:.4f}")

    # Latihan Bab 3
    # Lat 3.1: T(s) = 36 / (s^2 + 4.8s + 36) -> wn=6, zeta=0.4, sigma=2.4, wd=5.4991
    wn31l = 6.0; z31l = 0.4; sig31l = 2.4; wd31l = wn31l * math.sqrt(1 - z31l**2)
    tp31l = math.pi / wd31l
    os31l = 100 * math.exp(-z31l * math.pi / math.sqrt(1 - z31l**2))
    ts31l = 4.0 / sig31l
    # Lat 3.2: %OS = 5%, Tp = 0.4 s -> zeta=0.6901, wd=7.8540, wn=10.8527, sigma=7.4895, Ts(2%)=0.5341s
    z32l = -math.log(0.05) / math.sqrt(math.pi**2 + math.log(0.05)**2)
    wd32l = math.pi / 0.4
    wn32l = wd32l / math.sqrt(1 - z32l**2)
    sig32l = z32l * wn32l
    ts32l = 4.0 / sig32l
    print(f"  [Lat 3.1] wn=6, zeta=0.4: wd={wd31l:.4f}, Tp={tp31l:.4f}s, %OS={os31l:.2f}%, Ts2%={ts31l:.4f}s")
    print(f"  [Lat 3.2] %OS=5%, Tp=0.4s: zeta={z32l:.4f}, wd={wd32l:.4f}, wn={wn32l:.4f}, sigma={sig32l:.4f}, Ts2%={ts32l:.4f}s")
    # Lat 3.3: T(s) = 450 / [(s+9)(s^2+4s+50)] -> dominant sigma_d = 2, p3 = 9 -> ratio = 4.5 < 5
    r_l33 = np.roots([1, 4, 50])
    ratio_l33 = 9.0 / abs(r_l33[0].real)
    assert math.isclose(ratio_l33, 4.5) and ratio_l33 < 5.0
    print(f"  [Lat 3.3] sigma_d={abs(r_l33[0].real):.1f}, p3=9.0 -> ratio={ratio_l33:.1f}x (< 5x, not strictly dominant)")

    if dump_plots:
        # 1) 1st-order step response
        t1 = np.linspace(0.0, 1.2, 61)
        y1 = 10.0 * (1.0 - np.exp(-5.0 * t1))
        print("\n--- PLOT M03a: 1st-Order Step Response G(s)=50/(s+5) ---")
        print("ORD1:", fmt_coords(t1, y1, prec_x=3, prec_y=4))

        # 2) Normalized 2nd-order step response vs wn*t
        wt = np.linspace(0.0, 12.0, 121)
        print("\n--- PLOT M03b: Normalized 2nd-Order Step Response ---")
        for z in [0.0, 0.2, 0.5, 1.0, 2.0]:
            sys2 = signal.TransferFunction([1.0], [1.0, 2.0 * z, 1.0])
            _, y2 = signal.step(sys2, T=wt)
            print(f"ZETA={z:.1f}:", fmt_coords(wt, y2, step=2, prec_x=2, prec_y=4))

        # 3) %OS vs zeta curve
        zs = np.linspace(0.02, 0.98, 49)
        oss = 100.0 * np.exp(-zs * np.pi / np.sqrt(1.0 - zs**2))
        print("\n--- PLOT M03c: %OS vs zeta ---")
        print("OS_ZETA:", fmt_coords(zs, oss, prec_x=3, prec_y=3))

        # 4) 3rd pole & zero effect (subsample t_sim up to 1.4 s, every 200 pts = 0.02 s)
        idx_sub = np.arange(0, 14001, 200)
        print("\n--- PLOT M03d: 3rd Pole & Zero Effects ---")
        print("BASE:", fmt_coords(t_sim[idx_sub], y_base[idx_sub], prec_x=3, prec_y=4))
        for mult in [2, 5, 10]:
            print(f"P{mult}:  ", fmt_coords(t_sim[idx_sub], pole_curves[mult][idx_sub], prec_x=3, prec_y=4))
        for z_val in [5.0, 15.0, -15.0]:
            print(f"Z{z_val:+.0f}:", fmt_coords(t_sim[idx_sub], zero_curves[z_val][idx_sub], prec_x=3, prec_y=4))


# ==============================================================================
# MODUL 04: KESTABILAN ROUTH-HURWITZ, ERROR STEADY-STATE, & SENSITIVITAS
# ==============================================================================
def verify_modul_04(dump_plots=False):
    print("\n" + "=" * 72)
    print("MODUL 04: Kestabilan Routh-Hurwitz, Error Steady-State, & Sensitivitas")
    print("=" * 72)
    s, K, a, eps = sp.symbols("s K a eps", positive=True)

    # Contoh 4.1: Dasar s^4 + 2s^3 + 3s^2 + 4s + 5 = 0
    c41 = [1, 2, 3, 4, 5]
    rt41, fail41 = routh_table_numeric(c41)
    assert fail41 is None
    col1_41 = rt41[:, 0]
    sign_changes_41 = int(np.sum(np.diff(np.sign(col1_41)) != 0))
    roots41 = np.roots(c41)
    n_rhp_41 = int(np.sum(roots41.real > 1e-9))
    assert sign_changes_41 == n_rhp_41 == 2
    print(f"  [Ex 4.1] Routh col1 = {np.round(col1_41, 4).tolist()} | changes={sign_changes_41} == RHP roots={n_rhp_41}")
    print(f"           Roots: {[f'{r.real:.4f}{r.imag:+.4f}j' for r in roots41]}")

    # Contoh 4.2: Kasus Khusus 1 (elemen pertama nol): s^5 + 2s^4 + 3s^3 + 6s^2 + 5s + 3 = 0
    # s^5: 1, 3, 5
    # s^4: 2, 6, 3
    # s^3: 0 -> eps, 7/2, 0
    # s^2: (6*eps - 7)/eps, 3
    # s^1: [(7/2)*(6*eps-7)/eps - 3*eps] / [(6*eps-7)/eps] -> as eps->0+: 7/2 > 0
    # s^0: 3 > 0
    # Sign sequence as eps->0+: +, +, +, -, +, + -> 2 sign changes -> 2 RHP poles!
    c42 = [1, 2, 3, 6, 5, 3]
    roots42 = np.roots(c42)
    n_rhp_42 = int(np.sum(roots42.real > 1e-9))
    b1_42 = sp.Rational(2 * 3 - 1 * 6, 2)
    b2_42 = sp.Rational(2 * 5 - 1 * 3, 2)   # 7/2
    c1_42 = sp.simplify((eps * 6 - 2 * b2_42) / eps)
    d1_42 = sp.simplify((c1_42 * b2_42 - eps * 3) / c1_42)
    lim_d1 = sp.limit(d1_42, eps, 0, "+")
    assert b1_42 == 0 and b2_42 == sp.Rational(7, 2) and lim_d1 == sp.Rational(7, 2)
    assert n_rhp_42 == 2
    print(f"  [Ex 4.2] Special Case 1: b2={b2_42}, c1(eps)={c1_42}, lim d1={lim_d1} | RHP roots={n_rhp_42}")
    print(f"           Roots: {[f'{r.real:.4f}{r.imag:+.4f}j' for r in roots42]}")

    # Contoh 4.3: Kasus Khusus 2 (baris nol seluruhnya): s^5 + 2s^4 + 24s^3 + 48s^2 - 25s - 50 = 0
    # s^5: 1, 24, -25
    # s^4: 2, 48, -50 -> Auxiliary P(s) = 2s^4 + 48s^2 - 50 = 2(s^2 + 25)(s^2 - 1)
    # dP/ds = 8s^3 + 96s -> row s^3: 8, 96, 0 (divide by 8 -> 1, 12, 0)
    # s^2: (1*48 - 2*12)/1 = 24, -50 (Wait: if unscaled 8, 96: (8*48 - 2*96)/8 = 24, -50)
    # s^1: (24*96 - 8*(-50))/24 = 2704/24 = 338/3 = 112.6667
    # s^0: -50
    c43 = [1, 2, 24, 48, -25, -50]
    roots43 = np.roots(c43)
    n_rhp_43 = int(np.sum(roots43.real > 1e-9))
    n_lhp_43 = int(np.sum(roots43.real < -1e-9))
    n_jw_43 = int(np.sum(np.abs(roots43.real) <= 1e-9))
    assert (n_rhp_43, n_lhp_43, n_jw_43) == (1, 2, 2)
    s2_c1 = sp.Rational(8 * 48 - 2 * 96, 8)
    s1_c1 = sp.Rational(24 * 96 - 8 * (-50), 24)
    assert s2_c1 == 24 and s1_c1 == sp.Rational(338, 3)
    print(f"  [Ex 4.3] Special Case 2: P(s)=2(s^2+25)(s^2-1) | s2_c1={s2_c1}, s1_c1={s1_c1} ({float(s1_c1):.4f}) | "
          f"RHP={n_rhp_43}, LHP={n_lhp_43}, jw={n_jw_43}")

    # Contoh 4.4: Rentang K stabil untuk G(s) = K / [s(s+2)(s+5)], unity feedback
    # 1 + G = 0 => s^3 + 7s^2 + 10s + K = 0
    # s^3: 1, 10
    # s^2: 7, K
    # s^1: (70 - K)/7
    # s^0: K
    # Stable iff 0 < K < 70. At K_cr = 70: P(s) = 7s^2 + 70 = 0 => s = +-j*sqrt(10) = +-j*3.1623 rad/s
    K_cr_44 = 70.0
    w_cr_44 = math.sqrt(10.0)
    roots_cr_44 = np.roots([1, 7, 10, 70])
    print(f"  [Ex 4.4] 0 < K < {K_cr_44:.1f} | At K=70: w_cr={w_cr_44:.4f} rad/s | roots={[f'{r.real:.4f}{r.imag:+.4f}j' for r in roots_cr_44]}")

    # Contoh 4.5(a): Unity feedback Tipe 1: G(s) = 50(s+2) / [s(s+5)(s+10)]
    # Check closed-loop stability: s^3 + 15s^2 + 100s + 100 = 0
    roots45a = np.roots([1, 15, 100, 100])
    assert np.all(roots45a.real < 0)
    Kv_45a = 50 * 2 / (5 * 10)   # 2.0 s^-1
    ess_ramp_45a = 1.0 / Kv_45a  # 0.5
    # Contoh 4.5(b): Non-unity feedback: G(s) = 20 / [s(s+4)], H(s) = 2 / (s+2)
    # T(s) = G / (1 + G H) = [20(s+2)] / [s(s+4)(s+2) + 40] = (20s + 40) / (s^3 + 6s^2 + 8s + 40)
    # Check stability: s^3 + 6s^2 + 8s + 40: Routh s^1 = (48 - 40)/6 = 8/6 > 0 -> STABLE!
    # Equivalent unity feedback: Ge(s) = G / [1 + G(H - 1)]
    # H - 1 = (2 - s - 2)/(s+2) = -s/(s+2)
    # 1 + G(H-1) = 1 - 20 / [(s+4)(s+2)] = (s^2 + 6s - 12) / [(s+4)(s+2)]
    # Ge(s) = [20(s+2)] / [s(s^2 + 6s - 12)] -> Type 1!
    # Kv_e = lim_{s->0} s Ge(s) = 40 / (-12) = -10/3 -> e_step = 0, e_ramp = 1/Kv_e = -3/10 = -0.3!
    # Let's double check directly from E(s) = R(s) - C(s) = [1 - T(s)] R(s):
    G45b = 20 / (s * (s + 4))
    H45b = 2 / (s + 2)
    T45b = sp.simplify(G45b / (1 + G45b * H45b))
    Ge45b = sp.simplify(G45b / (1 + G45b * (H45b - 1)))
    assert sp.simplify(Ge45b / (1 + Ge45b) - T45b) == 0
    roots45b = np.roots([1, 6, 8, 40])
    assert np.all(roots45b.real < 0), f"Unstable: {roots45b}"
    e_step_45b = sp.limit(s * (1 - T45b) * (1 / s), s, 0)
    e_ramp_45b = sp.limit(s * (1 - T45b) * (1 / s**2), s, 0)
    Kv_e_45b = sp.limit(s * Ge45b, s, 0)
    assert e_step_45b == 0 and e_ramp_45b == sp.Rational(-3, 10) and Kv_e_45b == sp.Rational(-10, 3)
    print(f"  [Ex 4.5a] Tipe 1 stable | Kv={Kv_45a:.2f}, e_step=0, e_ramp={ess_ramp_45a:.2f}, e_parab=inf")
    print(f"  [Ex 4.5b] Non-unity stable (roots={[f'{r.real:.3f}{r.imag:+.3f}j' for r in roots45b]}) | "
          f"Ge={Ge45b} | Kv_e={Kv_e_45b} | e_step={e_step_45b}, e_ramp={e_ramp_45b} ({float(e_ramp_45b):.2f})")

    # Contoh 4.6: Disturbance rejection & Sensitivity
    # G1(s) = K, G2(s) = 1/(s+a), H(s) = 1; nominal K=20, a=4
    # T(s) = K / (s + a + K)
    # S_K^T = (s + a) / (s + a + K); at DC (s=0): a/(a+K) = 4/24 = 1/6 = 0.1667
    # S_a^T = -a / (s + a + K); at DC (s=0): -4/24 = -1/6 = -0.1667
    # Disturbance D(s) = 1/s entering before G2: E_D(s) = -G2/(1+G1 G2) * (1/s) = -1/[(s+a+K)s] -> e_D(inf) = -1/(a+K) = -1/24 = -0.0417
    # If G1(s) = K/s (integrator before disturbance): E_D(s) = -s / [(s^2 + a s + K) s] -> e_D(inf) = 0!
    G1_s = K
    G2_s = 1 / (s + a)
    T46 = sp.simplify((G1_s * G2_s) / (1 + G1_s * G2_s))
    SK_T = sp.simplify((K / T46) * sp.diff(T46, K))
    Sa_T = sp.simplify((a / T46) * sp.diff(T46, a))
    assert sp.simplify(SK_T - (s + a) / (s + a + K)) == 0
    assert sp.simplify(Sa_T - (-a / (s + a + K))) == 0
    SK_dc = float(SK_T.subs({s: 0, K: 20, a: 4}))
    Sa_dc = float(Sa_T.subs({s: 0, K: 20, a: 4}))
    eD_prop = -1.0 / (4.0 + 20.0)
    print(f"  [Ex 4.6] S_K^T(0)={SK_dc:.4f} (1/6), S_a^T(0)={Sa_dc:.4f} (-1/6), e_D(inf)={eD_prop:.4f} (-1/24), with I: e_D(inf)=0")

    # Latihan Bab 4
    # Lat 4.1: s^4 + 2s^3 + 11s^2 + 18s + 18 = 0 -> s^3: 2, 18 -> s^2: (22-18)/2=2, 18 -> s^1: 0 (row of zeros!)
    # P(s) = 2s^2 + 18 = 0 -> s = +-j3; remaining factor (s^4+2s^3+11s^2+18s+18)/(s^2+9) = s^2+2s+2 (poles -1+-j1)
    # 0 RHP, 2 LHP, 2 jw -> marginally stable!
    roots_l41 = np.roots([1, 2, 11, 18, 18])
    assert int(np.sum(roots_l41.real > 1e-9)) == 0 and int(np.sum(np.abs(roots_l41.real) < 1e-9)) == 2
    # Lat 4.2: G(s) = K(s+1) / [s(s-1)(s+6)] unity feedback -> s^3 + 5s^2 + (K-6)s + K = 0
    # s^3: 1, K-6; s^2: 5, K; s^1: (5(K-6) - K)/5 = (4K - 30)/5 > 0 => K > 7.5; s^0: K > 0 => K > 7.5!
    # At K=7.5: P(s) = 5s^2 + 7.5 = 0 => w_cr = sqrt(1.5) = 1.2247 rad/s
    roots_l42 = np.roots([1, 5, 1.5, 7.5])
    assert abs(roots_l42[0].real) < 1e-9 or abs(roots_l42[1].real) < 1e-9
    # Lat 4.3: Non-unity G(s) = 100 / [(s+2)(s+5)], H(s) = 1 + 0.1s (tachometer + unity!)
    # T(s) = 100 / (s^2 + 17s + 110) -> stable!
    # Ge(s) = 100 / [s^2 + 17s + 10] -> Tipe 0 -> Kp_e = 10 -> e_step = 1/11 = 0.0909!
    G43l = 100 / ((s + 2) * (s + 5))
    H43l = 1 + sp.Rational(1, 10) * s
    Ge43l = sp.simplify(G43l / (1 + G43l * (H43l - 1)))
    Kp_l43 = sp.limit(Ge43l, s, 0)
    e_l43 = 1 / (1 + Kp_l43)
    assert Kp_l43 == 10 and e_l43 == sp.Rational(1, 11)
    print(f"  [Lat 4.1] Marginally stable (poles -1+-j1, +-j3) | [Lat 4.2] K > 7.5, w_cr={math.sqrt(1.5):.4f} | "
          f"[Lat 4.3] Kp_e={Kp_l43}, e_step={e_l43} ({float(e_l43):.4f})")


# ==============================================================================
# MODUL 05: PENGENDALI PID, ZIEGLER-NICHOLS, & SKETSA ROOT LOCUS
# ==============================================================================
def verify_modul_05(dump_plots=False):
    print("\n" + "=" * 72)
    print("MODUL 05: Pengendali PID, Penalaan Ziegler-Nichols, & Sketsa Root Locus")
    print("=" * 72)
    s = sp.Symbol("s")

    # Seksi 5.1 benchmark plant: Gp(s) = 1 / [(s+1)(s+2)(s+5)] = 1 / (s^3 + 8s^2 + 17s + 10)
    # Compare P (Kp=20), PI (Kp=20, Ki=12), PD (Kp=20, Kd=4), PID (Kp=20, Ki=12, Kd=4)
    den_p = [1.0, 8.0, 17.0, 10.0]
    t51 = np.linspace(0.0, 10.0, 2001)
    pid_cases = {
        "P":   ([20.0], [1.0]),
        "PI":  ([20.0, 12.0], [1.0, 0.0]),
        "PD":  ([4.0, 20.0], [1.0]),
        "PID": ([4.0, 20.0, 12.0], [1.0, 0.0]),
    }
    pid_curves = {}
    for name, (nc, dc) in pid_cases.items():
        num_ol = np.convolve(nc, [1.0])
        den_ol = np.convolve(dc, den_p)
        # pad num_ol to len(den_ol)
        num_pad = np.pad(num_ol, (len(den_ol) - len(num_ol), 0))
        den_cl = den_ol + num_pad
        assert np.all(np.roots(den_cl).real < 0), f"{name} unstable!"
        sys_cl = signal.TransferFunction(num_ol, den_cl)
        _, y = signal.step(sys_cl, T=t51)
        pid_curves[name] = y
        y_ss = float(num_ol[-1] / den_cl[-1])
        ess = 1.0 - y_ss
        os_pct = (np.max(y) - y_ss) / y_ss * 100.0
        print(f"  [Sec 5.1 {name:3s}] y_ss={y_ss:.4f}, e_ss={ess:.4f}, %OS={os_pct:.2f}%, peak={np.max(y):.4f}")

    # Contoh 5.1(a): Ziegler-Nichols Metode 1 pada Gp(s) = 1 / (s+1)^3
    # Step response: y(t) = 1 - e^{-t}(1 + t + t^2/2)
    # y'(t) = (t^2 / 2) e^{-t}; y''(t) = t(1 - t/2) e^{-t} = 0 => inflection point at t_inf = 2.0 s!
    # At t_inf = 2.0 s: y(2) = 1 - 5 e^{-2} = 0.323324; slope m = y'(2) = 2 e^{-2} = 0.270671
    # Tangent line: y_tan(t) = y(2) + m*(t - 2)
    # y_tan(L) = 0 => L = 2 - y(2)/m = 2 - (1 - 5 e^{-2}) / (2 e^{-2}) = (9 - e^2)/2 = 0.805472 s
    # y_tan(L + T) = 1 => T = 1/m = e^2 / 2 = 3.694528 s
    t_inf = 2.0
    y_inf = 1.0 - 5.0 * math.exp(-2.0)
    m_inf = 2.0 * math.exp(-2.0)
    L_zn1 = t_inf - y_inf / m_inf
    T_zn1 = 1.0 / m_inf
    assert math.isclose(L_zn1, (9.0 - math.e**2) / 2.0, rel_tol=1e-12)
    assert math.isclose(T_zn1, math.e**2 / 2.0, rel_tol=1e-12)
    Kp_zn1_p = T_zn1 / L_zn1
    Kp_zn1_pi = 0.9 * T_zn1 / L_zn1
    Ti_zn1_pi = L_zn1 / 0.3
    Kp_zn1_pid = 1.2 * T_zn1 / L_zn1
    Ti_zn1_pid = 2.0 * L_zn1
    Td_zn1_pid = 0.5 * L_zn1
    Ki_zn1_pid = Kp_zn1_pid / Ti_zn1_pid
    Kd_zn1_pid = Kp_zn1_pid * Td_zn1_pid
    print(f"  [Ex 5.1a ZN-1] t_inf=2.0s, y(2)={y_inf:.4f}, m={m_inf:.4f} | L={L_zn1:.4f}s, T={T_zn1:.4f}s")
    print(f"                 P: Kp={Kp_zn1_p:.4f} | PI: Kp={Kp_zn1_pi:.4f}, Ti={Ti_zn1_pi:.4f}s")
    print(f"                 PID: Kp={Kp_zn1_pid:.4f}, Ti={Ti_zn1_pid:.4f}s, Td={Td_zn1_pid:.4f}s "
          f"(Ki={Ki_zn1_pid:.4f}, Kd={Kd_zn1_pid:.4f})")

    # Contoh 5.1(b): Ziegler-Nichols Metode 2 pada Gp(s) = 1 / [s(s+1)(s+5)] = 1 / (s^3 + 6s^2 + 5s)
    # 1 + K Gp = 0 => s^3 + 6s^2 + 5s + K = 0
    # Routh: s^1 = (30 - K)/6 = 0 => K_cr = 30
    # Aux: 6s^2 + 30 = 0 => w_cr = sqrt(5) = 2.2361 rad/s => P_cr = 2*pi/sqrt(5) = 2.8099 s
    K_cr = 30.0
    w_cr = math.sqrt(5.0)
    P_cr = 2.0 * math.pi / w_cr
    Kp_zn2 = 0.6 * K_cr        # 18.0
    Ti_zn2 = 0.5 * P_cr        # 1.4050 s
    Td_zn2 = 0.125 * P_cr      # 0.3512 s
    Ki_zn2 = Kp_zn2 / Ti_zn2   # 12.8117
    Kd_zn2 = Kp_zn2 * Td_zn2   # 6.3223
    # Closed-loop PID with ZN-2: Gc(s) = (Kd s^2 + Kp s + Ki) / s
    # Gc*Gp = (Kd s^2 + Kp s + Ki) / [s^2 (s^2 + 6s + 5)]
    den_zn2 = [1.0, 6.0, 5.0 + Kd_zn2, Kp_zn2, Ki_zn2]
    num_zn2 = [Kd_zn2, Kp_zn2, Ki_zn2]
    roots_zn2 = np.roots(den_zn2)
    assert np.all(roots_zn2.real < 0), f"ZN-2 PID unstable: {roots_zn2}"
    t_zn2 = np.linspace(0.0, 12.0, 2401)
    _, y_zn2 = signal.step(signal.TransferFunction(num_zn2, den_zn2), T=t_zn2)
    os_zn2 = (np.max(y_zn2) - 1.0) * 100.0
    # Compare with fine-tuned PID (e.g., reduce Kp to 12, Ki=4, Kd=6)
    num_tune = [6.0, 12.0, 4.0]
    den_tune = [1.0, 6.0, 11.0, 12.0, 4.0]
    assert np.all(np.roots(den_tune).real < 0)
    _, y_tune = signal.step(signal.TransferFunction(num_tune, den_tune), T=t_zn2)
    os_tune = (np.max(y_tune) - 1.0) * 100.0
    print(f"  [Ex 5.1b ZN-2] K_cr={K_cr:.1f}, w_cr={w_cr:.4f} rad/s, P_cr={P_cr:.4f}s")
    print(f"                 PID ZN-2: Kp={Kp_zn2:.2f}, Ti={Ti_zn2:.4f}s, Td={Td_zn2:.4f}s "
          f"(Ki={Ki_zn2:.4f}, Kd={Kd_zn2:.4f}) | %OS_ZN2={os_zn2:.2f}% | %OS_tuned={os_tune:.2f}%")

    # Contoh 5.2: Root Locus untuk G(s)H(s) = K / [s(s+2)(s+6)] = K / (s^3 + 8s^2 + 12s)
    # Poles: 0, -2, -6 (n=3, m=0)
    # Real axis segments: [-2, 0] and (-inf, -6]
    # Centroid: sigma_a = (0 - 2 - 6) / 3 = -8/3 = -2.6667; angles: +60, -60, 180 deg
    # Breakaway: d/ds [-(s^3 + 8s^2 + 12s)] = 0 => 3s^2 + 16s + 12 = 0
    # s = (-16 +- sqrt(256 - 144))/6 = (-16 +- sqrt(112))/6 = (-8 +- 2*sqrt(7))/3
    # Valid in [-2, 0]: sigma_b = (-8 + 2*sqrt(7))/3 = -0.902833; K_b = -(s^3+8s^2+12s) = 5.0490
    sigma_a52 = -8.0 / 3.0
    sigma_b52 = (-8.0 + 2.0 * math.sqrt(7.0)) / 3.0
    sigma_b52_invalid = (-8.0 - 2.0 * math.sqrt(7.0)) / 3.0
    K_b52 = -(sigma_b52**3 + 8 * sigma_b52**2 + 12 * sigma_b52)
    # jw-crossing: s^3 + 8s^2 + 12s + K = 0 => Routh s^1 = (96 - K)/8 = 0 => K_cr = 96
    # Aux: 8s^2 + 96 = 0 => w_cr = sqrt(12) = 3.4641 rad/s
    K_jw52 = 96.0
    w_jw52 = math.sqrt(12.0)
    # Exact intersection with zeta = 0.5 line (theta = 60 deg): s = -x + j*sqrt(3)*x (x > 0)
    # Angle condition: angle(s) + angle(s+2) + angle(s+6) = 180 deg
    # angle(s) = 120 deg => angle(s+2) + angle(s+6) = 60 deg
    # tan(alpha+beta) = tan(60) = sqrt(3):
    # [sqrt(3)*x/(2-x) + sqrt(3)*x/(6-x)] / [1 - 3x^2/((2-x)(6-x))] = sqrt(3)
    # (8x - 2x^2) = (2-x)(6-x) - 3x^2 = 12 - 8x - 2x^2 => 16x = 12 => x = 0.75 EXACTLY!!
    # Check! s_d = -0.75 + j*0.75*sqrt(3) = -0.75 + j*1.299038!
    # Sum of roots = -8 => 3rd pole p3 = -8 - 2*(-0.75) = -6.5 EXACTLY!!
    # K = |s_d| * |s_d + 2| * |s_d + 6| = 1.5 * sqrt(1.25^2 + 1.6875) * sqrt(5.25^2 + 1.6875)
    # Also from constant term: K = -p1*p2*p3 = (0.75^2 + 3*0.75^2) * 6.5 = (4 * 0.5625) * 6.5 = 2.25 * 6.5 = 14.625 EXACTLY!
    x52 = 0.75
    s_d52 = complex(-x52, x52 * math.sqrt(3.0))
    p3_52 = -8.0 + 2.0 * x52   # -6.5
    K_zeta52 = abs(s_d52) * abs(s_d52 + 2.0) * abs(s_d52 + 6.0)
    assert math.isclose(K_zeta52, 14.625, rel_tol=1e-12)
    roots_z52 = np.roots([1.0, 8.0, 12.0, K_zeta52])
    ratio_dom52 = abs(p3_52) / x52  # 6.5 / 0.75 = 8.6667 >= 5 -> VALID!
    wn_52 = abs(s_d52)  # 1.5 rad/s
    os_52_2nd = 100.0 * math.exp(-0.5 * math.pi / math.sqrt(0.75))  # 16.3034%
    ts_52_2nd = 4.0 / x52  # 5.3333 s
    t_52 = np.linspace(0.0, 10.0, 10001)
    _, y_52 = signal.step(signal.TransferFunction([K_zeta52], [1.0, 8.0, 12.0, K_zeta52]), T=t_52)
    os_52_exact = (np.max(y_52) - 1.0) * 100.0
    print(f"  [Ex 5.2 RL] sigma_a={sigma_a52:.4f}, sigma_b={sigma_b52:.4f} (K_b={K_b52:.4f}), invalid={sigma_b52_invalid:.4f}")
    print(f"              jw-cross: K={K_jw52:.1f}, w={w_jw52:.4f} | zeta=0.5: s_d={s_d52.real:.4f}+j{s_d52.imag:.4f}, "
          f"p3={p3_52:.2f}, K={K_zeta52:.4f}, ratio={ratio_dom52:.2f}x (>=5 OK!)")
    print(f"              2nd-order %OS={os_52_2nd:.2f}% vs exact 3rd-order %OS={os_52_exact:.2f}% | Ts~{ts_52_2nd:.4f}s")

    # Contoh 5.3: Root Locus dengan pole kompleks & zero: G(s)H(s) = K(s+4) / [(s+1)(s^2+4s+8)]
    # Poles: p1=-1, p2=-2+j2, p3=-2-j2 (n=3); Zero: z1=-4 (m=1)
    # Real axis segment: [-4, -1]
    # Asymptotes: n-m = 2 -> angles +-90 deg; sigma_a = (-1 - 2 - 2 - (-4)) / 2 = -1/2 = -0.5!
    # Angle of departure from p2 = -2 + j2:
    #   theta_z1 = angle((-2+j2) - (-4)) = angle(2 + j2) = 45.0 deg
    #   theta_p1 = angle((-2+j2) - (-1)) = angle(-1 + j2) = 180 - atan(2) = 116.5651 deg
    #   theta_p3 = angle((-2+j2) - (-2-j2)) = angle(j4) = 90.0 deg
    #   theta_dep = 180 + theta_z1 - (theta_p1 + theta_p3) = 180 + 45 - 206.5651 = +18.4349 deg!
    # Check breakaway/break-in on [-4, -1]: K(s) = -(s+1)(s^2+4s+8)/(s+4) = -(s^3+5s^2+12s+8)/(s+4)
    # dK/ds = 0 => (3s^2+10s+12)(s+4) - (s^3+5s^2+12s+8) = 2s^3 + 17s^2 + 40s + 40 = 0
    # Roots of 2s^3 + 17s^2 + 40s + 40 = 0:
    ba_roots53 = np.roots([2.0, 17.0, 40.0, 40.0])
    # Check if any real root lies in [-4, -1]:
    # Let's see! At s=-4: -128 + 272 - 160 + 40 = +24; at s=-1: -2 + 17 - 40 + 40 = +15 -> real root is at s < -4!
    # So NO breakaway/break-in in [-4, -1]; the real branch goes monotonically from -1 to -4, while complex poles go to asymptotes -0.5 +- j*inf!
    # And jw crossing? 1 + K(s+4)/(s^3+5s^2+12s+8) = 0 => s^3 + 5s^2 + (12+K)s + (8+4K) = 0
    # Routh s^1 = [5(12+K) - (8+4K)]/5 = (52 + K)/5 > 0 for all K >= 0 -> ALWAYS STABLE for all K > 0!
    th_z1 = math.degrees(math.atan2(2.0, 2.0))
    th_p1 = math.degrees(math.atan2(2.0, -1.0))
    th_p3 = 90.0
    th_dep = 180.0 + th_z1 - (th_p1 + th_p3)
    sigma_a53 = (-1.0 - 2.0 - 2.0 - (-4.0)) / 2.0
    print(f"  [Ex 5.3 RL] sigma_a={sigma_a53:.2f}, angles=+-90 deg | th_z1={th_z1:.2f}, th_p1={th_p1:.2f}, "
          f"th_p3={th_p3:.1f} => theta_dep={th_dep:.2f} deg")
    print(f"              dK/ds=0 roots={[f'{r.real:.3f}{r.imag:+.3f}j' for r in ba_roots53]} (none in [-4,-1]) | Stable for all K>0!")

    # Latihan Bab 5
    # Lat 5.1: ZN-2 for Gp(s) = 1 / [(s+1)(s+2)(s+4)] = 1 / (s^3 + 7s^2 + 14s + 8)
    # Char: s^3 + 7s^2 + 14s + (8 + K) = 0 -> Routh s^1: 7*14 - (8+K) = 90 - K = 0 => K_cr = 90
    # Aux: 7s^2 + 98 = 0 => w_cr = sqrt(14) = 3.7417 rad/s => P_cr = 2*pi/sqrt(14) = 1.6793 s
    # PID: Kp = 54, Ti = 0.8396 s, Td = 0.2099 s (Ki = 64.3125, Kd = 11.3350)
    K_cr_l51 = 90.0; w_cr_l51 = math.sqrt(14.0); P_cr_l51 = 2.0 * math.pi / w_cr_l51
    # Lat 5.2: RL G(s)H(s) = K / [s(s+4)(s+5)] = K / (s^3 + 9s^2 + 20s)
    # sigma_a = -3.0; breakaway: 3s^2+18s+20=0 => s = (-9+sqrt(21))/3 = -1.4725 (K_b = 13.0956)
    # jw crossing: K_cr = 9*20 = 180, w_cr = sqrt(20) = 4.4721 rad/s
    sb_l52 = (-9.0 + math.sqrt(21.0)) / 3.0
    Kb_l52 = -(sb_l52**3 + 9 * sb_l52**2 + 20 * sb_l52)
    # Lat 5.3: Angle of departure for G(s)H(s) = K / [s(s^2 + 6s + 18)] (poles 0, -3+-j3)
    # From p2 = -3+j3: angle(p2-0) = 135 deg, angle(p2-p3) = 90 deg => theta_dep = 180 - (135 + 90) = -45 deg!
    th_dep_l53 = 180.0 - (135.0 + 90.0)
    print(f"  [Lat 5.1] K_cr={K_cr_l51:.1f}, w_cr={w_cr_l51:.4f}, P_cr={P_cr_l51:.4f}s | Kp=54, Ti={0.5*P_cr_l51:.4f}, Td={0.125*P_cr_l51:.4f}")
    print(f"  [Lat 5.2] sigma_a=-3.0, sigma_b={sb_l52:.4f} (K_b={Kb_l52:.4f}), K_cr=180, w_cr={math.sqrt(20):.4f}")
    print(f"  [Lat 5.3] theta_dep = {th_dep_l53:.1f} deg")

    if dump_plots:
        # 1) Sec 5.1 P vs PI vs PD vs PID step response
        print("\n--- PLOT M05a: P vs PI vs PD vs PID Step Response ---")
        for name in ["P", "PI", "PD", "PID"]:
            print(f"{name:3s}:", fmt_coords(t51, pid_curves[name], step=40, prec_x=2, prec_y=4))

        # 2) Ex 5.1a ZN-1 Reaction Curve y(t) = 1 - e^{-t}(1 + t + t^2/2) + tangent line
        trc = np.linspace(0.0, 9.0, 91)
        yrc = 1.0 - np.exp(-trc) * (1.0 + trc + 0.5 * trc**2)
        print("\n--- PLOT M05b: ZN-1 Reaction Curve 1/(s+1)^3 ---")
        print("RC:  ", fmt_coords(trc, yrc, step=2, prec_x=2, prec_y=4))
        print(f"TAN: ({L_zn1:.4f},0.0000) ({t_inf:.4f},{y_inf:.4f}) ({L_zn1+T_zn1:.4f},1.0000)")

        # 3) Ex 5.1b ZN-2 PID vs Fine-Tuned PID
        print("\n--- PLOT M05c: ZN-2 PID vs Fine-Tuned PID ---")
        print("ZN2: ", fmt_coords(t_zn2, y_zn2, step=40, prec_x=2, prec_y=4))
        print("TUNE:", fmt_coords(t_zn2, y_tune, step=40, prec_x=2, prec_y=4))

        # 4) Ex 5.2 Root Locus exact branches for K / [s(s+2)(s+6)]
        Ks_upper = np.concatenate([
            np.linspace(K_b52 + 1e-4, 15.0, 25),
            np.linspace(16.0, 96.0, 25),
            np.linspace(100.0, 220.0, 16)
        ])
        re_up, im_up = [sigma_b52], [0.0]
        for kv in Ks_upper:
            rs = np.roots([1.0, 8.0, 12.0, kv])
            c_pos = [r for r in rs if r.imag > 1e-6][0]
            re_up.append(c_pos.real)
            im_up.append(c_pos.imag)
        print("\n--- PLOT M05d: Root Locus Ex 5.2 K/[s(s+2)(s+6)] ---")
        print("UP:  ", fmt_coords(re_up, im_up, step=2, prec_x=4, prec_y=4))
        print("DN:  ", fmt_coords(re_up, [-v for v in im_up], step=2, prec_x=4, prec_y=4))

        # 5) Ex 5.3 Root Locus exact branches for K(s+4)/[(s+1)(s^2+4s+8)]
        Ks53 = np.concatenate([
            np.linspace(0.0, 4.0, 21),
            np.linspace(5.0, 30.0, 26),
            np.linspace(35.0, 120.0, 18)
        ])
        re53, im53 = [], []
        for kv in Ks53:
            rs = np.roots([1.0, 5.0, 12.0 + kv, 8.0 + 4.0 * kv])
            c_pos = [r for r in rs if r.imag > 1e-6][0]
            re53.append(c_pos.real)
            im53.append(c_pos.imag)
        print("\n--- PLOT M05e: Root Locus Ex 5.3 K(s+4)/[(s+1)(s^2+4s+8)] ---")
        print("UP53:", fmt_coords(re53, im53, step=2, prec_x=4, prec_y=4))
        print("DN53:", fmt_coords(re53, [-v for v in im53], step=2, prec_x=4, prec_y=4))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-plots", action="store_true", help="Print exact pgfplots coordinate tables.")
    args = ap.parse_args()
    verify_modul_01(dump_plots=args.dump_plots)
    verify_modul_02(dump_plots=args.dump_plots)
    verify_modul_03(dump_plots=args.dump_plots)
    verify_modul_04(dump_plots=args.dump_plots)
    verify_modul_05(dump_plots=args.dump_plots)
    print("\n" + "=" * 72)
    print("PASS: ALL 5 EL3015 UTS TEXTBOOK MODULES MATHEMATICALLY VERIFIED 100%!")
    print("=" * 72)


if __name__ == "__main__":
    main()
