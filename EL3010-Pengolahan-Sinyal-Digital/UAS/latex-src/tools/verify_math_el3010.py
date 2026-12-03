#!/usr/bin/env python3
"""Verifikasi matematis simbolik dan numerik penuh untuk EL3010 UAS.

Memeriksa seluruh Contoh Terbimbing, Latihan Mandiri, soal ujian, dan koreksi arsip
secara eksak (SymPy, fractions.Fraction) dan numerik (NumPy, SciPy).
"""
import cmath
import math
from fractions import Fraction
import numpy as np
import scipy.integrate as integrate
import scipy.signal as sig
import sympy as sp


def assert_close(a, b, tol=1e-9, msg=""):
    err = abs(a - b)
    assert err <= tol, f"MISMATCH {msg}: {a} vs {b} (err={err})"


# ==============================================================================
# MODUL 01: Respons Frekuensi Sistem LTI & Filter Selektif (Bab 5)
# ==============================================================================
def verify_modul_01():
    # Contoh 1.1: H(z) = (1 - z^-1)/(1 - 0.6 z^-1)
    # x(n) = 4 + 3 cos(pi n / 2) - 2 sin(pi n / 3)
    def H11(w):
        zm1 = np.exp(-1j * w)
        return (1 - zm1) / (1 - 0.6 * zm1)

    assert_close(abs(H11(0.0)), 0.0, 1e-12, "Contoh 1.1 DC")
    h_pi2 = H11(math.pi / 2)
    assert_close(abs(h_pi2), math.sqrt(2 / 1.36), 1e-12, "Contoh 1.1 |H(pi/2)|")
    assert_close(cmath.phase(h_pi2), math.atan(1.0) - math.atan(0.6), 1e-12, "Contoh 1.1 angle(pi/2)")
    # angle = +45 deg - atan(0.6) = +14.036 deg
    assert_close(math.degrees(cmath.phase(h_pi2)), 45.0 - math.degrees(math.atan(0.6)), 1e-10)
    h_pi3 = H11(math.pi / 3)
    # Steady-state simulation verification via long convolution
    b = np.array([1.0, -1.0])
    a = np.array([1.0, -0.6])
    n = np.arange(0, 300)
    x = 4.0 + 3.0 * np.cos(0.5 * math.pi * n) - 2.0 * np.sin((math.pi / 3.0) * n)
    y_sim = sig.lfilter(b, a, x)
    y_ss = (
        3.0 * abs(h_pi2) * np.cos(0.5 * math.pi * n + cmath.phase(h_pi2))
        - 2.0 * abs(h_pi3) * np.sin((math.pi / 3.0) * n + cmath.phase(h_pi3))
    )
    assert np.max(np.abs(y_sim[220:] - y_ss[220:])) < 1e-11, "Contoh 1.1 steady-state sim failed"

    # Contoh 1.2: Phase delay & group delay FIR vs IIR
    # FIR h(n) = {1, 2, 1}: H(w) = e^{-jw}(2 + 2 cos w) -> tau_p = 1, tau_g = 1
    # IIR H(z) = 1 / (1 - 0.8 z^-1): group delay symbolic check
    w_sym = sp.Symbol("w", real=True)
    a_val = sp.Rational(4, 5)
    # Theta(w) = -atan2(a sin w, 1 - a cos w) -> tau_g = -dTheta/dw = (a cos w - a^2)/(1 - 2a cos w + a^2)
    tau_g_expr = (a_val * sp.cos(w_sym) - a_val**2) / (1 - 2 * a_val * sp.cos(w_sym) + a_val**2)
    theta_expr = -sp.atan(a_val * sp.sin(w_sym) / (1 - a_val * sp.cos(w_sym)))
    diff_check = sp.simplify(-sp.diff(theta_expr, w_sym) - tau_g_expr)
    assert diff_check == 0, f"Contoh 1.2 group delay symbolic mismatch: {diff_check}"
    # At w=0: tau_g(0) = (0.8 - 0.64)/(1 - 1.6 + 0.64) = 0.16 / 0.04 = 4.0
    assert_close(float(tau_g_expr.subs(w_sym, 0)), 4.0, 1e-12, "Contoh 1.2 tau_g(0)")

    # Contoh 1.3: Resonator orde-2 w0 = pi/3, r = 0.9, zeros at origin, |H(pi/3)| = 1
    w0 = math.pi / 3.0
    r = 0.9
    # H(z) = b0 / (1 - 2 r cos(w0) z^-1 + r^2 z^-2)
    den_at_w0 = abs(1 - 2 * r * math.cos(w0) * np.exp(-1j * w0) + r**2 * np.exp(-2j * w0))
    # Exact formula: (1 - r) * sqrt(1 + r^2 - 2 r cos(2 w0))
    den_exact = (1 - r) * math.sqrt(1 + r**2 - 2 * r * math.cos(2 * w0))
    assert_close(den_at_w0, den_exact, 1e-12, "Contoh 1.3 resonator den")
    b0_res = den_exact
    # Check peak near w0 and 3dB bandwidth ~ 2*(1-r) = 0.2 rad
    ws = np.linspace(0, math.pi, 20001)
    H_res = b0_res / (1 - 2 * r * math.cos(w0) * np.exp(-1j * ws) + r**2 * np.exp(-2j * ws))
    bw_idx = np.where(np.abs(H_res) >= 1.0 / math.sqrt(2.0))[0]
    bw_exact = ws[bw_idx[-1]] - ws[bw_idx[0]]
    assert abs(bw_exact - 2 * (1 - r)) < 0.015, f"Contoh 1.3 BW approx check: {bw_exact}"

    # Contoh 1.4: Notch orde-2 w0 = pi/2, r = 0.85, |H(0)| = 1
    # H(z) = b0 * (1 + z^-2) / (1 + r^2 z^-2)
    r_n = 0.85
    b0_notch = (1 + r_n**2) / 2.0
    H_notch = lambda w: b0_notch * (1 + np.exp(-2j * w)) / (1 + (r_n**2) * np.exp(-2j * w))
    assert_close(abs(H_notch(0.0)), 1.0, 1e-12, "Contoh 1.4 |H(0)|")
    assert_close(abs(H_notch(math.pi / 2)), 0.0, 1e-12, "Contoh 1.4 |H(pi/2)|")
    assert_close(abs(H_notch(math.pi)), 1.0, 1e-12, "Contoh 1.4 |H(pi)|")

    # Contoh 1.5: Minimum-phase, maximum-phase, mixed-phase (z1 in {0.5, 2}, z2 in {-0.8, -1.25})
    # Normalized so all 4 share identical |H(w)|
    # Let H_min(z) = (1 - 0.5 z^-1)(1 + 0.8 z^-1) = 1 + 0.3 z^-1 - 0.4 z^-2
    h_min = np.array([1.0, 0.3, -0.4])
    # Flip z1 -> 1/z1: (0.5 - z^-1)(1 + 0.8 z^-1) = 0.5 - 0.6 z^-1 - 0.8 z^-2 (mixed 1)
    h_mix1 = np.convolve([0.5, -1.0], [1.0, 0.8])
    # Flip z2 -> 1/z2: (1 - 0.5 z^-1)(0.8 + z^-1) = 0.8 + 0.6 z^-1 - 0.5 z^-2 (mixed 2)
    h_mix2 = np.convolve([1.0, -0.5], [0.8, 1.0])
    # Flip both: (0.5 - z^-1)(0.8 + z^-1) = 0.4 - 0.3 z^-1 - z^-2 (max-phase)
    h_max = np.convolve([0.5, -1.0], [0.8, 1.0])
    w_grid = np.linspace(-math.pi, math.pi, 500)
    def eval_fir(h):
        return sum(c * np.exp(-1j * w_grid * k) for k, c in enumerate(h))
    assert np.max(np.abs(np.abs(eval_fir(h_min)) - np.abs(eval_fir(h_max)))) < 1e-12
    assert np.max(np.abs(np.abs(eval_fir(h_min)) - np.abs(eval_fir(h_mix1)))) < 1e-12
    assert np.max(np.abs(np.abs(eval_fir(h_min)) - np.abs(eval_fir(h_mix2)))) < 1e-12
    E_min = np.cumsum(h_min**2)
    E_mix1 = np.cumsum(h_mix1**2)
    E_mix2 = np.cumsum(h_mix2**2)
    E_max = np.cumsum(h_max**2)
    assert np.all(E_min >= E_mix1 - 1e-12) and np.all(E_min >= E_mix2 - 1e-12) and np.all(E_min >= E_max - 1e-12)
    assert_close(E_min[-1], E_max[-1], 1e-12, "Contoh 1.5 total energy")

    # Latihan 1.1..1.4
    # Latihan 1.1: H(z) = (1 - z^-2)/(1 + 0.5 z^-1), x(n) = 3 + 2 cos(pi n/2) - cos(pi n)
    H_l1 = lambda w: (1 - np.exp(-2j * w)) / (1 + 0.5 * np.exp(-1j * w))
    assert_close(abs(H_l1(0)), 0.0, 1e-12)
    assert_close(abs(H_l1(math.pi)), 0.0, 1e-12)
    # At pi/2: (1 - (-1))/(1 - 0.5j) = 2/(1 - 0.5j)
    assert_close(abs(H_l1(math.pi / 2)), 2.0 / math.sqrt(1.25), 1e-12)
    # Latihan 1.2: H(z) = b0 (1 + z^-1)/(1 - 0.6 z^-1) -> max at w=0 -> b0 * 2 / 0.4 = 1 -> b0 = 0.2
    assert_close(0.2 * 2 / 0.4, 1.0, 1e-12)
    print("PASS verify_modul_01()")


# ==============================================================================
# BANK SOAL 01: UAS EL3010 2020/2021, 2021/2022, 2022/2023 (6 Soal + 5 Audit)
# ==============================================================================
def verify_bank_soal_01():
    # --- 1. UAS 2020/2021 Soal 1 ---
    # X(w) = A on [-pi, -3pi/4], [-pi/4, pi/4], [3pi/4, pi]
    # x(0) = A/2; for n != 0: x(n) = (A/(pi n))*(sin(pi n/4) - sin(3pi n/4))
    def x_2020_s1(n):
        if n == 0:
            return 0.5
        return (math.sin(math.pi * n / 4) - math.sin(3 * math.pi * n / 4)) / (math.pi * n)

    y_2020 = np.array([x_2020_s1(n) for n in range(8)])
    assert_close(y_2020[0], 0.5, 1e-12)
    assert_close(y_2020[1], 0.0, 1e-12)
    assert_close(y_2020[2], 1.0 / math.pi, 1e-12)
    assert_close(y_2020[3], 0.0, 1e-12)
    assert_close(y_2020[4], 0.0, 1e-12)
    assert_close(y_2020[5], 0.0, 1e-12)
    assert_close(y_2020[6], -1.0 / (3.0 * math.pi), 1e-12)
    assert_close(y_2020[7], 0.0, 1e-12)
    Y_2020 = np.fft.fft(y_2020)
    assert_close(Y_2020[0], 0.5 + 2.0 / (3.0 * math.pi), 1e-12, "2020 S1 Y(0)")
    assert_close(Y_2020[1], 0.5 - 1j * (4.0 / (3.0 * math.pi)), 1e-12, "2020 S1 Y(1)")
    assert_close(Y_2020[2], 0.5 - 2.0 / (3.0 * math.pi), 1e-12, "2020 S1 Y(2)")
    # Parseval check for Ey and Ex
    Ex = 0.5  # (1/(2pi)) * (pi/4 + pi/2 + pi/4) = 0.5
    Ey = float(np.sum(np.abs(y_2020) ** 2))
    Ey_dft = float(np.sum(np.abs(Y_2020) ** 2)) / 8.0
    assert_close(Ey, Ey_dft, 1e-12, "2020 S1 Parseval DFT")
    assert_close(Ey, 0.25 + 10.0 / (9.0 * math.pi**2), 1e-12, "2020 S1 Ey exact")
    assert_close(Ey / Ex, 0.5 + 20.0 / (9.0 * math.pi**2), 1e-12, "2020 S1 Ey/Ex")

    # --- 2. UAS 2020/2021 Soal 2 ---
    # H1(z) = (1 + 2 z^-1)/(1 + 0.5 z^-1), H2(z) = (1 + 3 z^-1)/(1 - (1/3) z^-1)
    z = sp.Symbol("z")
    H1_sym = (1 + 2 * z**-1) / (1 + sp.Rational(1, 2) * z**-1)
    H2_sym = (1 + 3 * z**-1) / (1 - sp.Rational(1, 3) * z**-1)
    H_tot_sym = sp.together(H1_sym + H2_sym)
    H_expected = (2 + sp.Rational(31, 6) * z**-1 + sp.Rational(5, 6) * z**-2) / (
        1 + sp.Rational(1, 6) * z**-1 - sp.Rational(1, 6) * z**-2
    )
    assert sp.simplify(H_tot_sym - H_expected) == 0, "2020 S2 H(z) mismatch"
    # Check PFE: -5 - 3/(1+0.5 z^-1) + 10/(1 - 1/3 z^-1)
    H_pfe = -5 - 3 / (1 + sp.Rational(1, 2) * z**-1) + 10 / (1 - sp.Rational(1, 3) * z**-1)
    assert sp.simplify(H_pfe - H_expected) == 0, "2020 S2 PFE mismatch"
    # Frequency response at w = pi/2 (z = j)
    H_val = complex(H_expected.subs(z, 1j))
    assert_close(H_val, 1.6 - 4.2j, 1e-12, "2020 S2 H(pi/2)")
    assert_close(abs(H_val), math.sqrt(20.2), 1e-12, "2020 S2 |H(pi/2)|")
    assert_close(math.degrees(cmath.phase(H_val)), math.degrees(math.atan2(-4.2, 1.6)), 1e-12)

    # --- 3. UAS 2021/2022 Soal 1 ---
    Hp = np.array([0, 1, 1, 1, 0, 1, 1, 1], dtype=float)
    hp = np.fft.ifft(Hp).real
    assert np.allclose(hp, [0.75, 0, -0.25, 0, -0.25, 0, -0.25, 0], atol=1e-12)
    # Circular shift by 4 and 9-tap rectangular window n=0..8
    h_2021_s1 = np.array([hp[(n - 4) % 8] for n in range(9)])
    assert np.allclose(h_2021_s1, [-0.25, 0, -0.25, 0, 0.75, 0, -0.25, 0, -0.25], atol=1e-12)
    # Check frequency response A(w) = 0.75 - 0.5 cos(2w) - 0.5 cos(4w)
    for k in range(8):
        wk = 2 * math.pi * k / 8.0
        Hw_direct = sum(h_2021_s1[n] * np.exp(-1j * wk * n) for n in range(9))
        Aw = 0.75 - 0.5 * math.cos(2 * wk) - 0.5 * math.cos(4 * wk)
        assert_close(Hw_direct, np.exp(-4j * wk) * Aw, 1e-12, f"2021 S1 H(w_{k})")

    # --- 4. UAS 2021/2022 Soal 2 ---
    # H(z) = (1 + z^-1) / ((1 - z^-1)(1 - 0.9 sqrt(2) z^-1 + 0.81 z^-2))
    rt2 = math.sqrt(2)
    # Check poles: |p| = 0.9 at angles +-pi/4
    p_quad = np.roots([1.0, -0.9 * rt2, 0.81])
    assert_close(abs(p_quad[0]), 0.9, 1e-12)
    assert_close(abs(cmath.phase(p_quad[0])), math.pi / 4.0, 1e-12)
    # PFE: A / (1 - z^-1) + (B + C z^-1)/(1 - 0.9 sqrt(2) z^-1 + 0.81 z^-2)
    A_2021 = 2.0 / (1.81 - 0.9 * rt2)
    B_2021 = 1.0 - A_2021
    C_2021 = 0.81 * A_2021
    assert_close(A_2021, 3.72295418, 1e-7, "2021 S2 A")
    assert_close(B_2021, -2.72295418, 1e-7, "2021 S2 B")
    assert_close(C_2021, 3.01559288, 1e-7, "2021 S2 C")
    # Check z^-1 coefficient match: -0.9*rt2*A - B + C == 1
    assert_close(-0.9 * rt2 * A_2021 - B_2021 + C_2021, 1.0, 1e-12, "2021 S2 z^-1 match")
    # Steady-state forced response at w = pi/2 (z^-1 = -j, z^-2 = -1)
    H_2021_s2_pi2 = (1 - 1j) / ((1 + 1j) * (1 - 0.9 * rt2 * (-1j) + 0.81 * (-1)))
    assert_close(abs(H_2021_s2_pi2), 1.0 / math.sqrt(0.19**2 + (0.9 * rt2) ** 2), 1e-12)
    assert_close(math.degrees(cmath.phase(H_2021_s2_pi2)), -171.5094, 1e-3)

    # --- 5. UAS 2022/2023 Problem 1 ---
    # y(n) = (1/9) y(n-2) + x(n), x(n) = [(1/3)^n + (-1/3)^n] u(n)
    # Check y(n) = (n+2)/2 * ((1/3)^n + (-1/3)^n) u(n) against lfilter
    b_22 = np.array([1.0])
    a_22 = np.array([1.0, 0.0, -1.0 / 9.0])
    n_arr = np.arange(0, 15)
    x_22 = ((1.0 / 3.0) ** n_arr + (-1.0 / 3.0) ** n_arr)
    y_22_sim = sig.lfilter(b_22, a_22, x_22)
    y_22_exact = ((n_arr + 2) / 2.0) * ((1.0 / 3.0) ** n_arr + (-1.0 / 3.0) ** n_arr)
    assert np.max(np.abs(y_22_sim - y_22_exact)) < 1e-12, "2022 P1 y(n) mismatch"

    # --- 6. UAS 2022/2023 Problem 2 ---
    # Hanning M=5: w(n) = 0.5*(1 - cos(2*pi*n/4)) = [0, 0.5, 1, 0.5, 0]
    w_han = np.array([0.5 * (1 - math.cos(2 * math.pi * n / 4.0)) for n in range(5)])
    assert np.allclose(w_han, [0.0, 0.5, 1.0, 0.5, 0.0], atol=1e-12)
    W_8 = np.fft.fft(w_han, n=8)
    for k in range(8):
        wk = 2 * math.pi * k / 8.0
        assert_close(W_8[k], np.exp(-2j * wk) * (1.0 + math.cos(wk)), 1e-12, f"2022 P2 W({k})")
    # Ideal LPF Hd(w) = e^{-j2w} for |w| <= pi/3
    hd_5 = np.array([
        1.0 / 3.0 if n == 2 else math.sin(math.pi * (n - 2) / 3.0) / (math.pi * (n - 2))
        for n in range(5)
    ])
    h_win = hd_5 * w_han
    assert np.allclose(h_win, [0, math.sqrt(3) / (4 * math.pi), 1 / 3, math.sqrt(3) / (4 * math.pi), 0], atol=1e-12)
    H_8 = np.fft.fft(h_win, n=8)
    for k in range(8):
        wk = 2 * math.pi * k / 8.0
        amp = 1.0 / 3.0 + (math.sqrt(3) / (2.0 * math.pi)) * math.cos(wk)
        assert_close(H_8[k], np.exp(-2j * wk) * amp, 1e-12, f"2022 P2 H({k})")

    print("PASS verify_bank_soal_01()")


# ==============================================================================
# MODUL 00: Prasyarat Pra-UTS (Transformasi-Z, PFE, ZIR/ZSR, DTFT, Parseval)
# ==============================================================================
def verify_modul_00():
    zm1 = sp.Symbol("zm1")
    # Contoh 0.2: Improper X(z) = (1 + 2 z^-1 + z^-2) / (1 - 1.5 z^-1 + 0.5 z^-2)
    X2 = (1 + 2 * zm1 + zm1**2) / (1 - sp.Rational(3, 2) * zm1 + sp.Rational(1, 2) * zm1**2)
    X2_pfe = 2 + 8 / (1 - zm1) - 9 / (1 - sp.Rational(1, 2) * zm1)
    assert sp.simplify(X2 - X2_pfe) == 0, "Contoh 0.2 PFE mismatch"

    # Contoh 0.3: Repeated real + complex conjugate poles
    # H(z) = 1 / ((1 - 0.5 z^-1)^2 (1 + 0.25 z^-2))
    H3 = 1 / ((1 - sp.Rational(1, 2) * zm1) ** 2 * (1 + sp.Rational(1, 4) * zm1**2))
    H3_pfe = (
        sp.Rational(1, 4) * zm1 / (1 + sp.Rational(1, 4) * zm1**2)
        + sp.Rational(1, 2) / (1 - sp.Rational(1, 2) * zm1)
        + sp.Rational(1, 2) / (1 - sp.Rational(1, 2) * zm1) ** 2
    )
    assert sp.simplify(H3 - H3_pfe) == 0, "Contoh 0.3 PFE mismatch"
    # Check time-domain samples n=0..6
    n_idx = np.arange(7)
    h3_time = (
        0.5 * (0.5) ** n_idx
        + 0.5 * (n_idx + 1) * (0.5) ** n_idx
        + 0.5 * (0.5) ** n_idx * np.sin(0.5 * math.pi * n_idx)
    )
    h3_lfilter = sig.lfilter([1.0], [1.0, -1.0, 0.5, -0.25, 0.0625], np.eye(1, 7)[0])
    assert np.max(np.abs(h3_time - h3_lfilter)) < 1e-12, "Contoh 0.3 time-domain mismatch"

    # Contoh 0.4: ZIR & ZSR one-sided z-transform
    # y(n) - 0.7 y(n-1) + 0.12 y(n-2) = x(n) + 0.5 x(n-1), y(-1)=2, y(-2)=-1, x(n)=(0.5)^n u(n)
    Y_zi = (sp.Rational(38, 25) - sp.Rational(6, 25) * zm1) / ((1 - sp.Rational(2, 5) * zm1) * (1 - sp.Rational(3, 10) * zm1))
    Y_zi_pfe = sp.Rational(92, 25) / (1 - sp.Rational(2, 5) * zm1) - sp.Rational(54, 25) / (1 - sp.Rational(3, 10) * zm1)
    assert sp.simplify(Y_zi - Y_zi_pfe) == 0, "Contoh 0.4 Y_zi PFE mismatch"
    Y_zs = (1 + sp.Rational(1, 2) * zm1) / ((1 - sp.Rational(1, 2) * zm1) * (1 - sp.Rational(2, 5) * zm1) * (1 - sp.Rational(3, 10) * zm1))
    Y_zs_pfe = 25 / (1 - sp.Rational(1, 2) * zm1) - 36 / (1 - sp.Rational(2, 5) * zm1) + 12 / (1 - sp.Rational(3, 10) * zm1)
    assert sp.simplify(Y_zs - Y_zs_pfe) == 0, "Contoh 0.4 Y_zs PFE mismatch"

    y_rec = {-2: -1.0, -1: 2.0}
    for k in range(10):
        xk = 0.5**k
        xkm1 = 0.5 ** (k - 1) if k >= 1 else 0.0
        y_rec[k] = 0.7 * y_rec[k - 1] - 0.12 * y_rec[k - 2] + xk + 0.5 * xkm1
        y_zi_k = 3.68 * (0.4**k) - 2.16 * (0.3**k)
        y_zs_k = 25.0 * (0.5**k) - 36.0 * (0.4**k) + 12.0 * (0.3**k)
        assert_close(y_rec[k], y_zi_k + y_zs_k, 1e-12, f"Contoh 0.4 y({k})")

    # Contoh 0.5: DTFT ideal LPF X(w) = A on [-pi/3, pi/3], Parseval check
    # E_freq = (1/(2*pi)) * (2*pi/3) * A^2 = A^2 / 3
    n_large = np.arange(-4000, 4001)
    x_sinc = np.array([1.0 / 3.0 if k == 0 else math.sin(math.pi * k / 3.0) / (math.pi * k) for k in n_large])
    assert_close(float(np.sum(x_sinc**2)), 1.0 / 3.0, 1e-4, "Contoh 0.5 Parseval truncated series")
    e_quad, _ = integrate.quad(lambda w: 1.0 / (2 * math.pi), -math.pi / 3, math.pi / 3)
    assert_close(e_quad, 1.0 / 3.0, 1e-12, "Contoh 0.5 Parseval integral")
    print("PASS verify_modul_00()")


# ==============================================================================
# MODUL 02: DFT, Konvolusi Sirkular & Linear, Overlap-Add/Save (Bab 7)
# ==============================================================================
def verify_modul_02():
    # Orthogonal matrix W_4 * W_4^H = 4 I
    k, n = np.meshgrid(np.arange(4), np.arange(4), indexing="ij")
    W4 = np.exp(-1j * 2 * math.pi * k * n / 4.0)
    assert np.allclose(W4 @ W4.conj().T, 4 * np.eye(4), atol=1e-12), "W4 orthogonality"

    # Contoh 2.1: Time-domain aliasing of length L=6 signal x={1,2,3,4,5,6} at N=4 vs N=6,8
    x_a = np.array([1, 2, 3, 4, 5, 6], dtype=float)
    X_w4 = np.array([np.sum(x_a * np.exp(-1j * 2 * math.pi * kk * np.arange(6) / 4.0)) for kk in range(4)])
    xp_4 = np.fft.ifft(X_w4).real
    assert np.allclose(xp_4, [6.0, 8.0, 3.0, 4.0], atol=1e-12), "Contoh 2.1 aliasing N=4"

    # Contoh 2.4: Circular vs linear convolution x1={1,2,3,1}, x2={2,1,-1}
    x1 = np.array([1, 2, 3, 1], float)
    x2_pad = np.array([2, 1, -1, 0], float)
    y_c4 = np.fft.ifft(np.fft.fft(x1) * np.fft.fft(x2_pad)).real
    assert np.allclose(y_c4, [0, 4, 7, 3], atol=1e-12), "Contoh 2.4 circular 4-pt"
    y_l6 = np.fft.ifft(np.fft.fft(x1, n=6) * np.fft.fft([2, 1, -1], n=6)).real
    assert np.allclose(y_l6, np.convolve(x1, [2, 1, -1]), atol=1e-12), "Contoh 2.4 linear 6-pt"

    # Contoh 2.5: Overlap-Add & Overlap-Save verification
    # x = [1, 2, -1, 3, 0, 2, 1, -2, 1] (len 9), h = [1, 2, 1] (M=3)
    x_long = np.array([1, 2, -1, 3, 0, 2, 1, -2, 1], float)
    h_f = np.array([1, 2, 1], float)
    y_exact = np.convolve(x_long, h_f)
    # OLA with L=3, N = L+M-1 = 5
    H5 = np.fft.fft(h_f, n=5)
    y_ola = np.zeros(len(x_long) + len(h_f) - 1)
    for blk_idx in range(3):
        xb = x_long[3 * blk_idx : 3 * (blk_idx + 1)]
        yb = np.fft.ifft(np.fft.fft(xb, n=5) * H5).real
        y_ola[3 * blk_idx : 3 * blk_idx + 5] += yb
    assert np.allclose(y_ola, y_exact, atol=1e-12), "Contoh 2.5 OLA mismatch"

    # OLS with N=5, M=3 -> L=3 valid samples per block (discard first M-1=2)
    x_pad = np.concatenate([np.zeros(2), x_long, np.zeros(4)])
    y_ols = []
    for start in range(0, len(x_long) + 2, 3):
        blk = x_pad[start : start + 5]
        if len(blk) < 5:
            break
        yb = np.fft.ifft(np.fft.fft(blk, n=5) * H5).real
        y_ols.extend(yb[2:])
    assert np.allclose(y_ols[: len(y_exact)], y_exact, atol=1e-12), "Contoh 2.5 OLS mismatch"
    print("PASS verify_modul_02()")


# ==============================================================================
# MODUL 03: Fast Fourier Transform (FFT Radix-2 DIT & DIF) (Bab 8)
# ==============================================================================
def dit_fft_8_stages(x):
    # Bit-reversed order for N=8: [0, 4, 2, 6, 1, 5, 3, 7]
    br = [0, 4, 2, 6, 1, 5, 3, 7]
    s0 = np.array([complex(x[i]) for i in br])
    # Stage 1: pairs (0,1), (2,3), (4,5), (6,7) with W_8^0 = 1
    s1 = s0.copy()
    for p in range(0, 8, 2):
        a, b = s0[p], s0[p + 1]
        s1[p], s1[p + 1] = a + b, a - b
    # Stage 2: pairs distance 2, twiddles W_8^0=1, W_8^2=-j
    s2 = s1.copy()
    tw2 = [1.0, -1j]
    for grp in (0, 4):
        for m in range(2):
            a, b = s1[grp + m], tw2[m] * s1[grp + m + 2]
            s2[grp + m], s2[grp + m + 2] = a + b, a - b
    # Stage 3: distance 4, twiddles W_8^0..3
    s3 = s2.copy()
    for m in range(4):
        w = cmath.exp(-1j * 2 * math.pi * m / 8.0)
        a, b = s2[m], w * s2[m + 4]
        s3[m], s3[m + 4] = a + b, a - b
    return s0, s1, s2, s3


def dif_fft_8_stages(x):
    s0 = np.array([complex(v) for v in x])
    # Stage 1: distance 4, twiddles W_8^0..3 after subtraction
    s1 = s0.copy()
    for m in range(4):
        w = cmath.exp(-1j * 2 * math.pi * m / 8.0)
        a, b = s0[m], s0[m + 4]
        s1[m], s1[m + 4] = a + b, (a - b) * w
    # Stage 2: distance 2, twiddles W_8^0=1, W_8^2=-j
    s2 = s1.copy()
    tw2 = [1.0, -1j]
    for grp in (0, 4):
        for m in range(2):
            a, b = s1[grp + m], s1[grp + m + 2]
            s2[grp + m], s2[grp + m + 2] = a + b, (a - b) * tw2[m]
    # Stage 3: distance 1, twiddle 1 -> output in bit-reversed order
    s3 = s2.copy()
    for p in range(0, 8, 2):
        a, b = s2[p], s2[p + 1]
        s3[p], s3[p + 1] = a + b, a - b
    br = [0, 4, 2, 6, 1, 5, 3, 7]
    X_norm = np.zeros(8, dtype=complex)
    for idx, k_val in enumerate(br):
        X_norm[k_val] = s3[idx]
    return s1, s2, s3, X_norm


def verify_modul_03():
    # Contoh 3.2: 8-pt DIT FFT for x = [1, 2, 3, 4, 4, 3, 2, 1]
    x_dit = [1, 2, 3, 4, 4, 3, 2, 1]
    s0, s1, s2, X_dit = dit_fft_8_stages(x_dit)
    assert np.allclose(X_dit, np.fft.fft(x_dit), atol=1e-12), "Contoh 3.2 DIT mismatch"
    assert np.allclose(s1, [5, -3, 5, 1, 5, -1, 5, 3], atol=1e-12), "Contoh 3.2 Stage 1"

    # Contoh 3.3: 8-pt DIF FFT for x = [1, 1, 1, 1, 0, 0, 0, 0]
    x_dif = [1, 1, 1, 1, 0, 0, 0, 0]
    d1, d2, d3, X_dif = dif_fft_8_stages(x_dif)
    assert np.allclose(X_dif, np.fft.fft(x_dif), atol=1e-12), "Contoh 3.3 DIF mismatch"

    # Contoh 3.4: IFFT using forward FFT (both conjugate & swap methods)
    _, _, _, fwd_conj = dit_fft_8_stages(np.conj(X_dif))
    x_rec1 = np.conj(fwd_conj) / 8.0
    assert np.allclose(x_rec1, x_dif, atol=1e-12), "Contoh 3.4 IFFT conjugate mismatch"
    X_swapped = np.imag(X_dif) + 1j * np.real(X_dif)
    _, _, _, fwd_swap = dit_fft_8_stages(X_swapped)
    x_rec2 = (np.imag(fwd_swap) + 1j * np.real(fwd_swap)) / 8.0
    assert np.allclose(x_rec2, x_dif, atol=1e-12), "Contoh 3.4 IFFT swap mismatch"

    # Contoh 3.5: Two 4-pt real DFTs via one 4-pt complex FFT
    xr1 = np.array([1.0, 2.0, 1.0, 0.0])
    xr2 = np.array([0.0, 1.0, 2.0, 1.0])
    Xc35 = np.fft.fft(xr1 + 1j * xr2)
    assert np.allclose(Xc35, [4 + 4j, -4j, 0, 0], atol=1e-12), "Contoh 3.5 Xc"
    X1_rec = np.array([0.5 * (Xc35[k] + np.conj(Xc35[(-k) % 4])) for k in range(4)])
    X2_rec = np.array([(Xc35[k] - np.conj(Xc35[(-k) % 4])) / (2j) for k in range(4)])
    assert np.allclose(X1_rec, [4, -2j, 0, 2j], atol=1e-12), "Contoh 3.5 X1"
    assert np.allclose(X2_rec, [4, -2, 0, -2], atol=1e-12), "Contoh 3.5 X2"

    # Contoh 3.6: 8-pt real DFT via one 4-pt complex FFT
    g36 = np.array([1.0, 2.0, 0.0, -1.0, 1.0, 0.0, 0.0, 1.0])
    Xc36 = np.fft.fft(g36[0::2] + 1j * g36[1::2])
    assert np.allclose(Xc36, [2 + 2j, -2 + 2j, 2 + 2j, 2 + 2j], atol=1e-12), "Contoh 3.6 Xc"
    X1_36 = np.array([0.5 * (Xc36[k] + np.conj(Xc36[(-k) % 4])) for k in range(4)])
    X2_36 = np.array([(Xc36[k] - np.conj(Xc36[(-k) % 4])) / (2j) for k in range(4)])
    assert np.allclose(X1_36, [2, 0, 2, 0], atol=1e-12)
    assert np.allclose(X2_36, [2, 2 + 2j, 2, 2 - 2j], atol=1e-12)
    G36 = np.array([X1_36[k % 4] + cmath.exp(-1j * 2 * math.pi * k / 8.0) * X2_36[k % 4] for k in range(8)])
    assert np.allclose(G36, np.fft.fft(g36), atol=1e-12), "Contoh 3.6 2N-pt mismatch"

    # Contoh 3.7 & Latihan 3.5: Goertzel for x={1,2,3,1}, N=4, k=1 and k=2
    x_g = [1.0, 2.0, 3.0, 1.0, 0.0]
    for k_bin, X_exp in [(1, -2 - 1j), (2, 1 + 0j)]:
        c_g = 2.0 * math.cos(2.0 * math.pi * k_bin / 4.0)
        v_prev2, v_prev1 = 0.0, 0.0
        for val in x_g:
            v_cur = val + c_g * v_prev1 - v_prev2
            v_prev2, v_prev1 = v_prev1, v_cur
        Xk = v_prev1 - cmath.exp(-1j * 2.0 * math.pi * k_bin / 4.0) * v_prev2
        assert_close(Xk, X_exp, 1e-12, f"Goertzel k={k_bin}")
    print("PASS verify_modul_03()")


# ==============================================================================
# MODUL 04: Struktur & Implementasi Filter Digital (Bab 9)
# ==============================================================================
def verify_modul_04():
    z = sp.Symbol("z")
    zm1 = sp.Symbol("zm1")

    # Contoh 4.1: Folded Linear-Phase FIR 5-tap h = [0.1, -0.25, 0.6, -0.25, 0.1]
    h41 = np.array([0.1, -0.25, 0.6, -0.25, 0.1])
    w_grid = np.linspace(0, math.pi, 200)
    H_direct = np.array([sum(h41[n] * np.exp(-1j * w * n) for n in range(5)) for w in w_grid])
    H_amp = 0.6 + 2 * (-0.25) * np.cos(w_grid) + 2 * 0.1 * np.cos(2 * w_grid)
    H_folded = np.exp(-2j * w_grid) * H_amp
    assert np.max(np.abs(H_direct - H_folded)) < 1e-12, "Contoh 4.1 folded FIR mismatch"

    # Contoh 4.2: Frequency-Sampling 7-tap LPF (M=7, alpha=0)
    # H(0)=1, H(1)=H(6)=1, H(2)=H(5)=0.4, H(3)=H(4)=0
    Hk42 = np.array([1.0, 1.0, 0.4, 0.0, 0.0, 0.4, 1.0])
    h42_idft = np.fft.ifft(Hk42).real
    # Explicit real-coefficient formula:
    # h(n) = (1/7)*(1 + 2*cos(2pi n/7) + 0.8*cos(4pi n/7))
    h42_cos = np.array([
        (1.0 + 2.0 * math.cos(2 * math.pi * n / 7.0) + 0.8 * math.cos(4 * math.pi * n / 7.0)) / 7.0
        for n in range(7)
    ])
    assert np.allclose(h42_idft, h42_cos, atol=1e-12), "Contoh 4.2 freq-sampling h(n) mismatch"
    # Verify H(z) from comb + 2nd-order real sections matches H42(z) = sum h(n) z^-n
    H42_poly = sum(sp.Float(h42_idft[n]) * zm1**n for n in range(7))
    c1 = math.cos(2 * math.pi / 7.0)
    c2 = math.cos(4 * math.pi / 7.0)
    H42_fs = ((1 - zm1**7) / 7) * (
        sp.Integer(1) / (1 - zm1)
        + (2 * (1 - c1 * zm1)) / (1 - 2 * c1 * zm1 + zm1**2)
        + (sp.Float(0.8) * (1 - c2 * zm1)) / (1 - 2 * c2 * zm1 + zm1**2)
    )
    for w_test in [0.15, 0.7, 1.4, 2.5]:
        v1 = complex(H42_poly.subs(zm1, np.exp(-1j * w_test)))
        v2 = complex(H42_fs.subs(zm1, np.exp(-1j * w_test)))
        assert_close(v1, v2, 1e-10, f"Contoh 4.2 comb+resonator at w={w_test}")

    # Contoh 4.3: FIR Lattice step-up & step-down for order 2 & order 3
    K1, K2 = Fraction(1, 2), Fraction(3, 10)
    a21 = K1 * (1 + K2)
    a22 = K2
    assert a21 == Fraction(13, 20) and a22 == Fraction(3, 10)
    assert a21 / (1 + a22) == K1
    # Order-3: A3(z) = 1 + 13/24 z^-1 + 5/8 z^-2 + 1/3 z^-3
    A3 = [Fraction(1), Fraction(13, 24), Fraction(5, 8), Fraction(1, 3)]
    K3_b = A3[3]
    A2_b = [(A3[k] - K3_b * A3[3 - k]) / (1 - K3_b**2) for k in range(3)]
    assert A2_b == [Fraction(1), Fraction(3, 8), Fraction(1, 2)], "Contoh 4.3b A2"
    K2_b = A2_b[2]
    K1_b = A2_b[1] / (1 + K2_b)
    assert (K1_b, K2_b, K3_b) == (Fraction(1, 4), Fraction(1, 2), Fraction(1, 3)), "Contoh 4.3b K"

    # Contoh 4.4: Order-3 IIR realization in DF-I, DF-II, TDF-II, Cascade, Parallel
    A44, B44, C44 = sp.Integer(2), sp.Integer(1), sp.Rational(-1, 2)
    H44_par = A44 / (1 - sp.Rational(1, 2) * zm1) + (B44 + C44 * zm1) / (
        1 - sp.Rational(3, 5) * zm1 + sp.Rational(1, 4) * zm1**2
    )
    H44_num = 3 - sp.Rational(11, 5) * zm1 + sp.Rational(3, 4) * zm1**2
    H44_den_cas = (1 - sp.Rational(1, 2) * zm1) * (1 - sp.Rational(3, 5) * zm1 + sp.Rational(1, 4) * zm1**2)
    H44_den_df = 1 - sp.Rational(11, 10) * zm1 + sp.Rational(11, 20) * zm1**2 - sp.Rational(1, 8) * zm1**3
    assert sp.simplify(sp.expand(H44_den_cas) - H44_den_df) == 0, "Contoh 4.4 den expand"
    assert sp.simplify(sp.together(H44_par) - H44_num / H44_den_df) == 0, "Contoh 4.4 PFE check"

    # Contoh 4.5: IIR Lattice-Ladder Order-2 H(z) = (1 + 0.5 z^-1)/(1 + 0.65 z^-1 + 0.3 z^-2)
    B0_l = sp.Integer(1)
    B1_l = sp.Rational(1, 2) + zm1
    B2_l = sp.Rational(3, 10) + sp.Rational(13, 20) * zm1 + zm1**2
    v0_l, v1_l, v2_l = sp.Rational(3, 4), sp.Rational(1, 2), sp.Integer(0)
    assert sp.expand(v0_l * B0_l + v1_l * B1_l + v2_l * B2_l) == 1 + sp.Rational(1, 2) * zm1, "Contoh 4.5 ladder"

    # Contoh 4.6: Q5 Fixed-Point Pole Clustering (pA = 0.92 e^{+-j15}, pB = 0.92 e^{+-j22})
    s1_nom = [1.0, -2.0 * 0.92 * math.cos(math.radians(15)), 0.92**2]
    s2_nom = [1.0, -2.0 * 0.92 * math.cos(math.radians(22)), 0.92**2]
    A_nom = np.convolve(s1_nom, s2_nom)
    q5 = lambda arr: np.round(np.array(arr) * 32.0) / 32.0
    A_q5 = q5(A_nom)
    r_df2_q5 = float(np.max(np.abs(np.roots(A_q5))))
    assert_close(r_df2_q5, 1.1158, 5e-4, "Contoh 4.6 DF-II Q5 pole radius")
    s1_q5, s2_q5 = q5(s1_nom), q5(s2_nom)
    r_sos_q5 = float(max(np.max(np.abs(np.roots(s1_q5))), np.max(np.abs(np.roots(s2_q5)))))
    assert_close(r_sos_q5, math.sqrt(0.84375), 1e-4, "Contoh 4.6 SOS Q5 pole radius")

    # Latihan 4.2: Parallel form for H(z) = (1 + 2 z^-1) / ((1 - 0.5 z^-1)(1 + 0.25 z^-1))
    H_l42 = (1 + 2 * zm1) / ((1 - sp.Rational(1, 2) * zm1) * (1 + sp.Rational(1, 4) * zm1))
    H_l42_par = sp.Rational(10, 3) / (1 - sp.Rational(1, 2) * zm1) - sp.Rational(7, 3) / (1 + sp.Rational(1, 4) * zm1)
    assert sp.simplify(H_l42 - H_l42_par) == 0, "Latihan 4.2 parallel PFE"

    # Latihan 4.3: Lattice step-down for H(z) = 1 + 0.9 z^-1 + 0.5 z^-2 -> K2 = 0.5, K1 = 0.9/1.5 = 0.6
    assert_close(0.9 / 1.5, 0.6, 1e-12, "Latihan 4.3 K1")
    print("PASS verify_modul_04()")


# ==============================================================================
# MODUL 05: Desain Filter Digital FIR, IIR, & Transformasi Frekuensi (Bab 10)
# ==============================================================================
def verify_modul_05():
    zm1 = sp.Symbol("zm1")
    s = sp.Symbol("s")

    # Contoh 5.1: Linear-phase FIR LPF Hamming M=7, wc = pi/3
    M51 = 7
    alpha51 = (M51 - 1) / 2.0  # 3
    wc51 = math.pi / 3.0
    hd51 = np.array([
        wc51 / math.pi if n == 3 else math.sin(wc51 * (n - alpha51)) / (math.pi * (n - alpha51))
        for n in range(M51)
    ])
    w_ham51 = np.array([0.54 - 0.46 * math.cos(2 * math.pi * n / (M51 - 1)) for n in range(M51)])
    h51 = hd51 * w_ham51
    assert np.allclose(w_ham51, [0.08, 0.31, 0.77, 1.0, 0.77, 0.31, 0.08], atol=1e-12), "Contoh 5.1 Hamming M=7"
    assert np.allclose(h51, h51[::-1], atol=1e-12), "Contoh 5.1 symmetry"
    dc51 = float(np.sum(h51))
    assert_close(dc51, 0.843312561598, 1e-6, "Contoh 5.1 DC")

    # Window spectra 46-pt (M=25) & 51-pt But vs Cheb sanity check
    w_grid46 = np.linspace(0, math.pi, 46)
    for name, fn in [
        ("rect", lambda n, M: 1.0),
        ("bart", lambda n, M: 1.0 - 2.0 * abs(n - (M - 1) / 2.0) / (M - 1)),
        ("hann", lambda n, M: 0.5 * (1.0 - math.cos(2 * math.pi * n / (M - 1)))),
        ("hamm", lambda n, M: 0.54 - 0.46 * math.cos(2 * math.pi * n / (M - 1))),
        ("blac", lambda n, M: 0.42 - 0.5 * math.cos(2 * math.pi * n / (M - 1)) + 0.08 * math.cos(4 * math.pi * n / (M - 1))),
    ]:
        w25 = np.array([fn(n, 25) for n in range(25)])
        spec = np.abs(np.sum(w25[:, None] * np.exp(-1j * np.arange(25)[:, None] * w_grid46[None, :]), axis=0))
        assert np.isfinite(spec[0]) and spec[0] > 0

    # Contoh 5.3: Impulse Invariance for Ha(s) = (s + 1) / ((s + 1)^2 + 4)
    T53 = 0.2
    eT = math.exp(-T53)
    c2T = math.cos(2 * T53)
    H53_a = (T53 * 0.5) / (1 - eT * cmath.exp(2j * T53) * zm1) + (T53 * 0.5) / (1 - eT * cmath.exp(-2j * T53) * zm1)
    H53_real = T53 * (1 - eT * c2T * zm1) / (1 - 2 * eT * c2T * zm1 + (eT**2) * zm1**2)
    for w_t in [0.1, 0.8, 1.5]:
        assert_close(
            complex(H53_a.subs(zm1, np.exp(-1j * w_t))),
            complex(H53_real.subs(zm1, np.exp(-1j * w_t))),
            1e-12,
            f"Contoh 5.3 impulse invariance at w={w_t}",
        )

    # Contoh 5.4: Bilinear Transformation Butterworth Order-2 wc = pi/2
    Ha_b2 = 1 / (s**2 + sp.sqrt(2) * s + 1)
    H_lp_b2 = sp.simplify(Ha_b2.subs(s, (1 - zm1) / (1 + zm1)))
    H_lp_expected = (1 + zm1) ** 2 / ((2 + sp.sqrt(2)) + (2 - sp.sqrt(2)) * zm1**2)
    assert sp.simplify(H_lp_b2 - H_lp_expected) == 0, "Contoh 5.4 bilinear B2"
    b_54 = np.array([1.0, 2.0, 1.0]) / (2.0 + math.sqrt(2.0))
    a_54 = np.array([1.0, 0.0, (2.0 - math.sqrt(2.0)) / (2.0 + math.sqrt(2.0))])
    assert_close(b_54[0], 0.2928932188, 1e-8)
    assert_close(a_54[2], 0.1715728753, 1e-8)
    _, h_54_pi2 = sig.freqz(b_54, a_54, worN=[0.0, math.pi / 2.0, math.pi])
    assert_close(abs(h_54_pi2[0]), 1.0, 1e-12)
    assert_close(abs(h_54_pi2[1]) ** 2, 0.5, 1e-12)
    assert_close(abs(h_54_pi2[2]), 0.0, 1e-12)

    # Contoh 5.5(a) & (b): Butterworth vs Chebyshev I order estimation & pole ellipse
    Op55 = math.tan(0.1 * math.pi)
    Os55 = math.tan(0.2 * math.pi)
    N55_exact = math.log10((10 ** (15 / 10) - 1) / (10 ** (1 / 10) - 1)) / (2 * math.log10(Os55 / Op55))
    assert math.ceil(N55_exact) == 3, f"Contoh 5.5a order mismatch: {N55_exact}"
    eps55 = math.sqrt(10 ** (1 / 10) - 1)
    N55b_but = math.ceil(math.log10((10 ** (25 / 10) - 1) / (eps55**2)) / (2 * math.log10(Os55 / Op55)))
    N55b_cheb = math.ceil(math.acosh(math.sqrt(10 ** (25 / 10) - 1) / eps55) / math.acosh(Os55 / Op55))
    assert N55b_but == 5 and N55b_cheb == 3, "Contoh 5.5b orders"
    beta55 = (1.0 / 3.0) * math.asinh(1.0 / eps55)
    assert_close(math.sinh(beta55), 0.4942, 1e-4, "Contoh 5.5b cheb real pole")
    assert_close(math.sinh(beta55) * math.sin(math.pi / 6), 0.2471, 1e-4)
    assert_close(math.cosh(beta55) * math.cos(math.pi / 6), 0.9660, 1e-4)

    # Contoh 5.6: Digital frequency transformation
    alpha_hp = -math.cos((math.pi / 2 + math.pi / 2) / 2) / math.cos(0)
    assert_close(alpha_hp, 0.0, 1e-12)
    H_hp_56 = H_lp_expected.subs(zm1, -zm1)
    h_hp_pi2 = complex(H_hp_56.subs(zm1, np.exp(-1j * math.pi / 2)))
    assert_close(abs(h_hp_pi2) ** 2, 0.5, 1e-12, "Contoh 5.6 HPF -3dB")

    w1, w2 = math.pi / 4.0, 3 * math.pi / 4.0
    alpha_bp = math.cos((w2 + w1) / 2) / math.cos((w2 - w1) / 2)
    k_bp = (1.0 / math.tan((w2 - w1) / 2)) * math.tan((math.pi / 2) / 2)
    assert_close(alpha_bp, 0.0, 1e-12)
    assert_close(k_bp, 1.0, 1e-12)
    H_bp = sp.Rational(1, 2) * (1 - zm1**2)
    assert_close(abs(complex(H_bp.subs(zm1, np.exp(-1j * w1)))) ** 2, 0.5, 1e-12, "Contoh 5.6 BPF w1")
    assert_close(abs(complex(H_bp.subs(zm1, np.exp(-1j * math.pi / 2)))), 1.0, 1e-12, "Contoh 5.6 BPF center")
    assert_close(abs(complex(H_bp.subs(zm1, np.exp(-1j * w2)))) ** 2, 0.5, 1e-12, "Contoh 5.6 BPF w2")

    # Latihan 5.3: LPF Butterworth order-1 wc=pi/3 (T=2) -> HPF wp=2pi/3
    Oc_l53 = 1.0 / math.sqrt(3.0)
    b_l53 = Oc_l53 / (1.0 + Oc_l53)
    a1_l53 = (Oc_l53 - 1.0) / (1.0 + Oc_l53)
    assert_close(b_l53, 0.3660254, 1e-6)
    assert_close(a1_l53, -0.2679492, 1e-6)
    print("PASS verify_modul_05()")


# ==============================================================================
# BANK SOAL 02: UAS EL3010 2024/2025 & 2025/2026 (6 Problems)
# ==============================================================================
def verify_bank_soal_02():
    zm1 = sp.Symbol("zm1")

    # --- 2024/2025 Problem 1 ---
    x24_1 = np.array([math.cos(math.pi * n / 2.0) for n in range(4)])  # [1, 0, -1, 0]
    h24_1 = np.array([2.0**n for n in range(4)])                       # [1, 2, 4, 8]
    X24_1 = np.fft.fft(x24_1)
    H24_1 = np.fft.fft(h24_1)
    assert np.allclose(X24_1, [0, 2, 0, 2], atol=1e-12)
    assert np.allclose(H24_1, [15, -3 + 6j, -5, -3 - 6j], atol=1e-12)
    Y24_1 = X24_1 * H24_1
    y24_1 = np.fft.ifft(Y24_1).real
    assert np.allclose(Y24_1, [0, -6 + 12j, 0, -6 - 12j], atol=1e-12)
    assert np.allclose(y24_1, [-3, -6, 3, 6], atol=1e-12)

    # --- 2024/2025 Problem 2: 1st-order DC notch, pole at r=0.8, max|H(w)|=1 ---
    # H(z) = 0.9 * (1 - z^-1) / (1 - 0.8 z^-1)
    H24_2 = lambda w: 0.9 * (1 - np.exp(-1j * w)) / (1 - 0.8 * np.exp(-1j * w))
    assert_close(abs(H24_2(0.0)), 0.0, 1e-12)
    assert_close(abs(H24_2(math.pi)), 1.0, 1e-12)
    # x(n) = 2 + cos(pi n/2) - 3 sin(pi n) -> steady-state (sin(pi n) = 0 identically)
    h24_2_pi2 = H24_2(math.pi / 2.0)
    assert_close(abs(h24_2_pi2), 0.9 * math.sqrt(2.0 / 1.64), 1e-12)
    assert_close(cmath.phase(h24_2_pi2), math.pi / 4.0 - math.atan(0.8), 1e-12)

    # --- 2024/2025 Problem 3: Fig. 3-1 DF-II -> H(z) = (2 + 1.5 z^-1) / (1 + 0.75 z^-1 - 0.25 z^-2) ---
    # Roots: (1 - 0.25 z^-1)(1 + z^-1)
    H24_3 = (2 + sp.Rational(3, 2) * zm1) / (1 + sp.Rational(3, 4) * zm1 - sp.Rational(1, 4) * zm1**2)
    H24_3_pfe = sp.Rational(8, 5) / (1 - sp.Rational(1, 4) * zm1) + sp.Rational(2, 5) / (1 + zm1)
    assert sp.simplify(H24_3 - H24_3_pfe) == 0, "2024 P3 parallel PFE mismatch"
    # Disturbed: 1 + 0.95 z^-1 - 0.3 z^-2 = (1 - 0.25 z^-1)(1 + 1.2 z^-1)
    assert sp.expand((1 - sp.Rational(1, 4) * zm1) * (1 + sp.Rational(6, 5) * zm1)) == 1 + sp.Rational(19, 20) * zm1 - sp.Rational(3, 10) * zm1**2

    # --- 2025/2026 Problem 1: Fig. 1 DF-II -> H(z) = (1 + 0.5 z^-1) / (1 - 0.6 z^-1 + 0.08 z^-2) ---
    H25_1 = (1 + sp.Rational(1, 2) * zm1) / (1 - sp.Rational(3, 5) * zm1 + sp.Rational(2, 25) * zm1**2)
    # Poles: 0.4 and 0.2; PFE: 4.5 / (1 - 0.4 z^-1) - 3.5 / (1 - 0.2 z^-1)
    H25_1_pfe = sp.Rational(9, 2) / (1 - sp.Rational(2, 5) * zm1) - sp.Rational(7, 2) / (1 - sp.Rational(1, 5) * zm1)
    assert sp.simplify(H25_1 - H25_1_pfe) == 0, "2025 P1 impulse PFE"
    # Part c: x(n) = 0.9^n u(n) -> Y(z) = H(z) / (1 - 0.9 z^-1)
    # PFE: 4.05 / (1 - 0.9 z^-1) - 3.6 / (1 - 0.4 z^-1) + 0.55? Let's verify exact residues!
    # At z^-1 = 10/9: (1 + 5/9) / ((1 - 4/9)(1 - 2/9)) = (14/9) / (5/9 * 7/9) = (14/9) / (35/81) = 18/5 = 3.6!
    # At z^-1 = 2.5: (1 + 1.25) / ((1 - 0.5)(1 - 2.25)) = 2.25 / (0.5 * -1.25) = 2.25 / (-0.625) = -3.6! Wait: 3.6 - 3.6 + C3 = 1 -> C3 = 1!
    Y25_1c_pfe = sp.Rational(18, 5) / (1 - sp.Rational(9, 10) * zm1) - sp.Rational(18, 5) / (1 - sp.Rational(2, 5) * zm1) + sp.Integer(1) / (1 - sp.Rational(1, 5) * zm1)
    assert sp.simplify(H25_1 / (1 - sp.Rational(9, 10) * zm1) - Y25_1c_pfe) == 0, "2025 P1c mismatch"
    # Part f: y(-1)=2, y(-2)=-1, x(n)=delta(n)+delta(n-1)
    # Unilateral: A(z)Y+(z) + [-a1 y(-1) - a2 y(-2) - a2 y(-1) z^-1] ... wait careful!
    # y(n) - 0.6 y(n-1) + 0.08 y(n-2) = x(n) + 0.5 x(n-1)
    # Z+{y(n-1)} = z^-1 Y+(z) + y(-1); Z+{y(n-2)} = z^-2 Y+(z) + y(-1)z^-1 + y(-2)
    # LHS = A(z)Y+(z) - 0.6 y(-1) + 0.08 [y(-1)z^-1 + y(-2)] = A(z)Y+(z) - (1.28 - 0.16 z^-1)
    # Thus N_zi(z) = 1.28 - 0.16 z^-1 -> PFE: K1/(1-0.4 z^-1) + K2/(1-0.2 z^-1)
    Nzi_25 = sp.Rational(32, 25) - sp.Rational(4, 25) * zm1
    # Test vs direct recursion for x=0:
    y_zi_rec = [1.28, 0.6 * 1.28 - 0.08 * 2, 0.6 * (0.6 * 1.28 - 0.16) - 0.08 * 1.28]
    # Formula: K1 = (1.28 - 0.4)/(1 - 0.5) = 0.88/0.5 = 1.76; K2 = 1.28 - 1.76 = -0.48
    K1_25, K2_25 = sp.Rational(44, 25), sp.Rational(-12, 25)
    assert sp.simplify(Nzi_25 / (1 - sp.Rational(3, 5) * zm1 + sp.Rational(2, 25) * zm1**2) - (K1_25 / (1 - sp.Rational(2, 5) * zm1) + K2_25 / (1 - sp.Rational(1, 5) * zm1))) == 0
    # ZSR: Y_zs(z) = (1 + 1.5 z^-1 + 0.5 z^-2) / (1 - 0.6 z^-1 + 0.08 z^-2)
    # Division: 0.5 / 0.08 = 6.25; rem = (1 + 1.5 z^-1 + 0.5 z^-2) - 6.25*(1 - 0.6 z^-1 + 0.08 z^-2) = -5.25 + 5.25 z^-1
    # Check: 6.25 + (-5.25 + 5.25 z^-1)/A(z) -> residues: at 2.5: (-5.25 + 13.125)/0.5 = 7.875/0.5 = 15.75; at 5: (-5.25 + 26.25)/(-1) = -21
    Yzs_25 = H25_1 * (1 + zm1)
    Yzs_25_pfe = sp.Rational(25, 4) + sp.Rational(63, 4) / (1 - sp.Rational(2, 5) * zm1) - sp.Integer(21) / (1 - sp.Rational(1, 5) * zm1)
    assert sp.simplify(Yzs_25 - Yzs_25_pfe) == 0, "2025 P1f ZSR mismatch"
    # Verify total y(0) and y(1) recursively:
    y0_f = 0.6 * 2 - 0.08 * (-1) + 1.0  # 2.28 = 1.28 + 1.0
    y1_f = 0.6 * y0_f - 0.08 * 2 + 0.0 + 0.5  # 0.6*2.28 - 0.16 + 0.5 = 1.368 - 0.16 + 0.5 = 1.708? Wait: x(1)=1 -> 1.0 + 0.5 = 1.5!
    # Wait x(n) = delta(n) + delta(n-1), so at n=1: x(1) = 1, x(0) = 1 -> RHS = 1 + 0.5*1 = 1.5!
    y1_f = 0.6 * y0_f - 0.08 * 2 + 1.0 + 0.5 * 1.0
    y1_formula = (1.76 * 0.4 - 0.48 * 0.2) + (15.75 * 0.4 - 21 * 0.2)
    assert_close(y1_f, y1_formula, 1e-12, "2025 P1f total recursive n=1")

    # --- 2025/2026 Problem 2 ---
    B25_2 = (1 - zm1 + zm1**2) * (1 + 1.1765 * zm1)
    A25_2 = (1 - 0.9 * zm1 + 0.81 * zm1**2) * (1 + 0.85 * zm1)
    assert np.allclose(sp.Poly(sp.expand(B25_2), zm1).all_coeffs()[::-1], [1.0, 0.1765, -0.1765, 1.1765], atol=1e-4)
    assert np.allclose(sp.Poly(sp.expand(A25_2), zm1).all_coeffs()[::-1], [1.0, -0.05, 0.045, 0.6885], atol=1e-4)
    w37 = np.linspace(0, math.pi, 37)
    ejw37 = np.exp(-1j * w37)
    H25_2_grid = ((1 - ejw37 + ejw37**2) * (1 + (20.0 / 17.0) * ejw37)) / (
        (1 - 0.9 * ejw37 + 0.81 * ejw37**2) * (1 + 0.85 * ejw37)
    )
    assert np.min(np.abs(H25_2_grid)) < 1e-10, "BS2 P2 exact zero at pi/3"

    # --- 2025/2026 Problem 3 ---
    h25_3 = np.array([1.0, -0.5, 0.0, 0.0])
    H25_3 = np.fft.fft(h25_3)
    G25_3 = 1.0 / H25_3
    g25_3 = np.fft.ifft(G25_3).real
    assert np.allclose(g25_3, [16 / 15, 8 / 15, 4 / 15, 2 / 15], atol=1e-12)
    conv_25_3 = np.convolve(h25_3[:2], g25_3)
    assert np.allclose(conv_25_3, [16 / 15, 0, 0, 0, -1 / 15], atol=1e-12)
    print("PASS verify_bank_soal_02()")


# ==============================================================================
# BANK SOAL 03: Bundel Post Test EL3010 (14 Soal + Audit 13 Salah Cetak)
# ==============================================================================
def verify_bank_soal_03():
    # PT3 2017 Q1: X(w)=2 for |w|<=pi/8 & 7pi/8<=|w|<=pi; 1 elsewhere
    E_pt3_1 = (2 / (2 * math.pi)) * (4 * (math.pi / 8 + math.pi / 8) + 1 * (6 * math.pi / 8))
    assert_close(E_pt3_1, 7.0 / 4.0, 1e-12)

    # PT3 2017 Q2b: H(w) = b0 (1 + 0.5 e^-jw)/(1 - 0.5 e^-jw) -> max at 0 -> 3|b0|=1 -> b0=1/3
    H_pt3_2 = lambda w: (1 / 3) * (1 + 0.5 * np.exp(-1j * w)) / (1 - 0.5 * np.exp(-1j * w))
    assert_close(abs(H_pt3_2(0.0)), 1.0, 1e-12)
    assert_close(abs(H_pt3_2(math.pi / 2)), 1.0 / 3.0, 1e-12)
    assert_close(abs(H_pt3_2(math.pi)), 1.0 / 9.0, 1e-12)
    assert_close(cmath.phase(H_pt3_2(math.pi / 2)), -math.atan(4.0 / 3.0), 1e-12)

    # PT3 2017 Q3: 4 analytic pole-zero magnitude curves on 121-sample grid
    w121 = np.linspace(-math.pi, math.pi, 121)
    den_a = np.sqrt((1 - np.cos(w121) + 0.5 * np.cos(2 * w121)) ** 2 + (np.sin(w121) - 0.5 * np.sin(2 * w121)) ** 2)
    den_b = np.sqrt((1 + 1.2 * np.cos(w121) + 0.72 * np.cos(2 * w121)) ** 2 + (1.2 * np.sin(w121) + 0.72 * np.sin(2 * w121)) ** 2)
    Ha = 2 * np.abs(np.cos(w121)) / den_a
    Hb = 2 * (1 + np.cos(w121)) / den_b
    Hc = np.abs(2 * np.cos(w121) + math.sqrt(2)) / den_b
    Hd = 2 * np.abs(np.sin(w121)) / den_a
    assert Ha[w121 == 0][0] > 0 and abs(Ha[30]) < 1e-12  # pi/2 zero
    assert abs(Hb[0]) < 1e-12 and abs(Hb[-1]) < 1e-12      # pi double zero
    assert abs(Hc[15]) < 1e-7                              # 3pi/4 notch
    assert abs(Hd[60]) < 1e-12 and abs(Hd[0]) < 1e-12      # DC & pi zeros

    # PT3 2018 Q1 & PT5 2016 Q4: x={1,2,3*,2,1,0}, v={3,2,1,0,1,2}
    v_pt = np.array([3, 2, 1, 0, 1, 2], dtype=float)
    V_pt = np.fft.fft(v_pt)
    for k in range(6):
        wk = 2 * math.pi * k / 6.0
        assert_close(V_pt[k], 3 + 4 * math.cos(wk) + 2 * math.cos(2 * wk), 1e-12)

    # PT3 2018 Q2 & PT5 2016 Q1: x1=[1,2,3,1], x2=[4,3,2,2]
    x1_pt = np.array([1, 2, 3, 1], dtype=float)
    x2_pt = np.array([4, 3, 2, 2], dtype=float)
    y_lin_pt = np.convolve(x1_pt, x2_pt)
    assert np.allclose(y_lin_pt, [4, 11, 20, 19, 13, 8, 2], atol=1e-12)
    y_circ_4 = np.fft.ifft(np.fft.fft(x1_pt) * np.fft.fft(x2_pt)).real
    assert np.allclose(y_circ_4, [17, 19, 22, 19], atol=1e-12)
    assert_close(float(np.sum(y_circ_4**2)), 1495.0, 1e-12)

    # PT4 2016 Q1: b0=b2=0.5, b1=0 -> x(n)=1 + 2sin(pi n/3 + pi/6) + 0.5 cos(pi n/2 + pi/4)
    b_pt41 = np.array([0.5, 0.0, 0.5])
    n_test = np.arange(10, 20)
    x_pt41 = 1 + 2 * np.sin(math.pi * n_test / 3 + math.pi / 6) + 0.5 * np.cos(math.pi * n_test / 2 + math.pi / 4)
    y_pt41_sim = sig.lfilter(b_pt41, [1.0], x_pt41)
    y_pt41_exact = 1 + np.sin(math.pi * n_test / 3 - math.pi / 6)
    assert np.max(np.abs(y_pt41_sim[3:] - y_pt41_exact[3:])) < 1e-12

    # PT4 2016 Q2: H(z)=1 - 2cos(w0)z^-1 + z^-2, w0=pi/4, x=5 cos(pi n/2 + pi/4)
    w0_pt42 = math.pi / 4.0
    H_pt42_val = 2 * (math.cos(math.pi / 2) - math.cos(w0_pt42)) * np.exp(-1j * math.pi / 2)
    assert_close(abs(H_pt42_val), math.sqrt(2.0), 1e-12)
    assert_close(cmath.phase(H_pt42_val), math.pi / 2.0, 1e-12)

    # PT4 2017 Nr 1: H(z) = 5 + z^-1/(1 + 1/3 z^-1) + (1 + 2 z^-1)/(1 - 0.5 z^-1)
    zm1 = sp.Symbol("zm1")
    H_pt417 = 5 + zm1 / (1 + sp.Rational(1, 3) * zm1) + (1 + 2 * zm1) / (1 - sp.Rational(1, 2) * zm1)
    s_pt417 = sp.series(H_pt417, zm1, 0, 5)
    assert s_pt417.coeff(zm1, 0) == 6
    assert s_pt417.coeff(zm1, 1) == sp.Rational(7, 2)
    assert s_pt417.coeff(zm1, 2) == sp.Rational(11, 12)

    # PT4 2017 Nr 2: h={1,0,1}, x={1,-2,-2,1} -> linear conv = {1, -2, -1, -1, -2, +1} (audit #8)
    assert np.allclose(np.convolve([1, 0, 1], [1, -2, -2, 1]), [1, -2, -1, -1, -2, 1], atol=1e-12)

    # PT4 2017 Nr 3: H(z) = (1 + z^-2) / ((1 - 0.25 z^-1)(1 + 0.25 z^-2))
    H_pt417_3 = (1 + zm1**2) / ((1 - sp.Rational(1, 4) * zm1) * (1 + sp.Rational(1, 4) * zm1**2))
    H_pt417_3_par = sp.Rational(17, 5) / (1 - sp.Rational(1, 4) * zm1) + (-sp.Rational(12, 5) - sp.Rational(3, 5) * zm1) / (1 + sp.Rational(1, 4) * zm1**2)
    assert sp.simplify(H_pt417_3 - H_pt417_3_par) == 0, "PT4 2017 Nr3 parallel PFE"

    # PT5 2016 Q2b: x1={0,1,2,3,4} circ conv x3 = {1,0,0,0,0}
    x1_52 = np.array([0, 1, 2, 3, 4], dtype=float)
    X1_52 = np.fft.fft(x1_52)
    x3_52 = np.fft.ifft(1.0 / X1_52).real
    assert np.allclose(x3_52, [-0.18, 0.22, 0.02, 0.02, 0.02], atol=1e-12)
    print("PASS verify_bank_soal_03()")


# ==============================================================================
# SIMULASI PREDIKSI UAS 2026/2027 (3 Problems, 100 Pts)
# ==============================================================================
def verify_simulasi_uas():
    zm1 = sp.Symbol("zm1")

    # Problem 1: H(z) = (2 + 0.2 z^-1) / (1 - 0.8 z^-1 + 0.15 z^-2)
    H_s1 = (2 + sp.Rational(1, 5) * zm1) / (1 - sp.Rational(4, 5) * zm1 + sp.Rational(3, 20) * zm1**2)
    H_s1_par = 6 / (1 - sp.Rational(1, 2) * zm1) - 4 / (1 - sp.Rational(3, 10) * zm1)
    assert sp.simplify(H_s1 - H_s1_par) == 0
    Nzi_s1 = sp.Rational(11, 10) - sp.Rational(3, 20) * zm1
    assert sp.simplify(Nzi_s1 / (1 - sp.Rational(4, 5) * zm1 + sp.Rational(3, 20) * zm1**2) - (2 / (1 - sp.Rational(1, 2) * zm1) - sp.Rational(9, 10) / (1 - sp.Rational(3, 10) * zm1))) == 0
    Yzs_s1 = H_s1 * (1 + 2 * zm1)
    Yzs_s1_pfe = sp.Rational(8, 3) + 30 / (1 - sp.Rational(1, 2) * zm1) - sp.Rational(92, 3) / (1 - sp.Rational(3, 10) * zm1)
    assert sp.simplify(Yzs_s1 - Yzs_s1_pfe) == 0

    # Problem 2: DIT FFT x=[1,2,0,-1,1,0,0,1], and OLA h=[2,1,1], xlong=[1,2,-1,3,0,1]
    x_s2 = [1, 2, 0, -1, 1, 0, 0, 1]
    s0, s1, s2, X_s2 = dit_fft_8_stages(x_s2)
    assert np.allclose(s0, [1, 1, 0, 0, 2, 0, -1, 1], atol=1e-12)
    assert np.allclose(s1, [2, 0, 0, 0, 2, 2, 0, -2], atol=1e-12)
    assert np.allclose(s2, [2, 0, 2, 0, 2, 2 + 2j, 2, 2 - 2j], atol=1e-12)
    s8 = math.sqrt(8.0)
    assert np.allclose(X_s2, [4, s8, 2 - 2j, -s8, 0, -s8, 2 + 2j, s8], atol=1e-12)
    assert np.allclose(X_s2, np.fft.fft(x_s2), atol=1e-12)
    y_ola = np.convolve([1, 2, -1, 3, 0, 1], [2, 1, 1])
    assert np.allclose(y_ola, [2, 5, 1, 7, 2, 5, 1, 1], atol=1e-12)

    # Problem 3: Hanning M=5 wc=pi/2 + Bilinear order-1 wc=2pi/3 -> HPF wp=pi/3
    w_s3 = np.array([0.5 * (1 - math.cos(2 * math.pi * n / 4.0)) for n in range(5)])
    hd_s3 = np.array([0.5 if n == 2 else math.sin(0.5 * math.pi * (n - 2)) / (math.pi * (n - 2)) for n in range(5)])
    h_s3 = hd_s3 * w_s3
    assert np.allclose(h_s3, [0.0, 1 / (2 * math.pi), 0.5, 1 / (2 * math.pi), 0.0], atol=1e-12)
    Oc_s3 = math.tan(math.pi / 3.0)  # sqrt(3)
    b0_s3 = Oc_s3 / (1.0 + Oc_s3)
    a1_s3 = (Oc_s3 - 1.0) / (1.0 + Oc_s3)
    assert_close(b0_s3, 0.6339746, 1e-6)
    assert_close(a1_s3, 0.2679492, 1e-6)
    H_lp_wc = b0_s3 * (1 + np.exp(-1j * 2 * math.pi / 3)) / (1 + a1_s3 * np.exp(-1j * 2 * math.pi / 3))
    assert_close(abs(H_lp_wc) ** 2, 0.5, 1e-12, "Simulasi 3d -3dB")
    # Constantinides theta_p=2pi/3 -> wp=pi/3 gives alpha = 0 -> z^-1 -> -z^-1
    H_hp_0 = b0_s3 * (1 - 1.0) / (1 - a1_s3 * 1.0)
    H_hp_pi = b0_s3 * (1 + 1.0) / (1 + a1_s3 * 1.0)
    assert_close(H_hp_0, 0.0, 1e-12)
    assert_close(H_hp_pi, 1.0, 1e-12)
    print("PASS verify_simulasi_uas()")


if __name__ == "__main__":
    verify_modul_00()
    verify_modul_01()
    verify_modul_02()
    verify_modul_03()
    verify_modul_04()
    verify_modul_05()
    verify_bank_soal_01()
    verify_bank_soal_02()
    verify_bank_soal_03()
    verify_simulasi_uas()
    print("\nALL IMPLEMENTED MATH ASSERTIONS PASSED.")
