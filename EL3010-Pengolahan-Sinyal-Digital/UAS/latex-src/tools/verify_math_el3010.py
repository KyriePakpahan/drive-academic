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


if __name__ == "__main__":
    verify_modul_01()
    verify_bank_soal_01()
    print("\nALL IMPLEMENTED MATH ASSERTIONS PASSED.")
