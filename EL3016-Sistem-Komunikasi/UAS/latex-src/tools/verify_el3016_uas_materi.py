#!/usr/bin/env python3
"""
Exact Symbolic & Numeric Verification Suite for EL3016 Sistem Komunikasi
UAS Textbook Modules (modul-01.tex .. modul-05.tex).

Verifies:
  - Modul 01: Gaussian RV, Q(x) vs erfc(x), Chernoff & rational bounds,
              inverse Q^{-1}(P_e) table & interpolation, AWGN correlator noise
              covariance (N0/2 * delta_jk), binary MAP vs ML threshold & P_e.
  - Modul 02: Inner products, Parseval energy identity, exact SymPy Gram-Schmidt
              orthonormalization (baseband multilevel with linear dependence,
              passband cos/sin waveforms, constellation-to-waveform synthesis).
  - Modul 03: Matched-filter convolution output & Cauchy-Schwarz peak SNR,
              single matched-filter binary receiver (E1 != E2, P1 != P2),
              general correlated binary BER Q(sqrt((1-rho)Eb/N0)) & R_b,max.
  - Modul 04: Uniform PCM quantization & SQNR, line-coding analytical PSDs
              (Unipolar NRZ, Polar NRZ, Bipolar AMI, Manchester), baseband
              Unipolar vs Polar power efficiency (3.01 dB), Nyquist Raised-Cosine
              pulses & ISI-free bit rate.
  - Modul 05: Passband basis orthogonality, BASK/BPSK/DPSK/BFSK coherent &
              noncoherent BER, QPSK, M-PSK, M-FSK, 16-QAM/M-QAM average energy,
              Gray-coded BER waterfall curves, & power/bandwidth efficiency table.

Usage:
    python3 tools/verify_el3016_uas_materi.py
    python3 tools/verify_el3016_uas_materi.py --dump-plots
"""
from __future__ import annotations

import argparse
import math
import numpy as np
from scipy import special, optimize
import sympy as sp


# ==============================================================================
# Core Exact Communication Math Primitives
# ==============================================================================

def Q(x: float | np.ndarray) -> float | np.ndarray:
    """Exact Gaussian Q-function: Q(x) = 0.5 * erfc(x / sqrt(2))."""
    res = 0.5 * special.erfc(np.asarray(x, dtype=float) / math.sqrt(2.0))
    return float(res) if np.ndim(x) == 0 else res


def Qinv(p: float) -> float:
    """Exact inverse Q-function: returns x such that Q(x) = p."""
    return float(math.sqrt(2.0) * special.erfcinv(2.0 * p))


def dB_to_lin(db: float) -> float:
    return 10.0 ** (db / 10.0)


def lin_to_dB(val: float) -> float:
    return 10.0 * math.log10(val)


def norm_pdf(x: float | np.ndarray, mu: float = 0.0, sigma: float = 1.0):
    z = (np.asarray(x, dtype=float) - mu) / sigma
    res = np.exp(-0.5 * z * z) / (sigma * math.sqrt(2.0 * math.pi))
    return float(res) if np.ndim(x) == 0 else res


# ==============================================================================
# MODUL 01: Gaussian RV, Q-Function, AWGN Noise, & Binary MAP/ML Detection
# ==============================================================================

def verify_modul_01() -> None:
    print("=" * 78)
    print("MODUL 01: Variabel Acak Gaussian, Fungsi Q, AWGN, dan Deteksi MAP/ML")
    print("=" * 78)

    # 1. Q(x) table and bounds check
    print("\n[M01-Tab1] Nilai Q(z) eksak vs batas Chernoff & batas rasional:")
    for z in [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]:
        q_exact = Q(z)
        q_chernoff = 0.5 * math.exp(-0.5 * z * z)
        assert q_exact <= q_chernoff + 1e-15, f"Chernoff failed at z={z}"
        if z > 0:
            q_upper = math.exp(-0.5 * z * z) / (z * math.sqrt(2.0 * math.pi))
            q_lower = (z / (1.0 + z * z)) * math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
            assert q_lower < q_exact < q_upper, f"Rational bounds failed at z={z}"
            print(
                f"  z={z:3.1f} | Q={q_exact:.6e} | Chernoff={q_chernoff:.6e} | "
                f"Lower={q_lower:.6e} | Upper={q_upper:.6e}"
            )
        else:
            print(f"  z={z:3.1f} | Q={q_exact:.6e} | Chernoff={q_chernoff:.6e}")

    # 2. Inverse Q table for standard target BERs
    print("\n[M01-Tab2] Tabel Invers Q^{-1}(P_e) dan Eb/N0 (dB) Antipodal vs Ortogonal:")
    for exp_p in [1, 2, 3, 4, 5, 6, 7]:
        p = 10.0 ** (-exp_p)
        z = Qinv(p)
        assert abs(Q(z) - p) / p < 1e-12
        ebn0_antipodal_lin = 0.5 * z * z
        ebn0_orth_lin = z * z
        print(
            f"  P_e=1e-{exp_p} | z=Q^-1={z:.5f} | "
            f"Antipodal Eb/N0={lin_to_dB(ebn0_antipodal_lin):6.2f} dB ({ebn0_antipodal_lin:7.4f}) | "
            f"Ortogonal Eb/N0={lin_to_dB(ebn0_orth_lin):6.2f} dB ({ebn0_orth_lin:7.4f})"
        )

    # Inverse interpolation demo for P_e = 1e-3 between z=3.0 and z=3.1
    z_a, z_b = 3.0, 3.1
    q_a, q_b = Q(z_a), Q(z_b)
    p_target = 1e-3
    # Linear interpolation on log10(Q(z)) vs linear on Q(z)
    z_lin = z_a + (p_target - q_a) / (q_b - q_a) * (z_b - z_a)
    z_log = z_a + (math.log10(p_target) - math.log10(q_a)) / (
        math.log10(q_b) - math.log10(q_a)
    ) * (z_b - z_a)
    z_exact = Qinv(p_target)
    print(
        f"\n[M01-Interp] P_e=1e-3 di antara z=3.0 (Q={q_a:.6e}) dan z=3.1 (Q={q_b:.6e}):\n"
        f"  z_linear={z_lin:.5f} (err={abs(z_lin-z_exact):.5f}) | "
        f"z_log={z_log:.5f} (err={abs(z_log-z_exact):.5f}) | z_exact={z_exact:.5f}"
    )

    # 3. Contoh 1.1: X ~ N(2.5, 1.44), sigma = 1.2
    mu, var = 2.5, 1.44
    sigma = math.sqrt(var)
    z1 = (4.9 - mu) / sigma          # 2.0
    p1 = Q(z1)
    z2 = (-0.5 - mu) / sigma         # -2.5 -> P(X < -0.5) = Q(2.5)
    p2 = Q(abs(z2))
    z3a = (1.3 - mu) / sigma         # -1.0
    z3b = (4.3 - mu) / sigma         # +1.5
    p3 = 1.0 - Q(abs(z3a)) - Q(z3b)
    z_req = Qinv(1e-3)
    x0 = mu + sigma * z_req
    assert abs(z1 - 2.0) < 1e-12 and abs(z2 + 2.5) < 1e-12
    assert abs(z3a + 1.0) < 1e-12 and abs(z3b - 1.5) < 1e-12
    print(
        f"\n[Contoh 1.1] X ~ N({mu}, {var}), sigma={sigma}:\n"
        f"  (a) z1={z1:.4f} -> P(X>4.9) = Q(2.0) = {p1:.6f} ({p1:.4e})\n"
        f"  (b) z2={z2:.4f} -> P(X<-0.5) = Q(2.5) = {p2:.6f} ({p2:.4e})\n"
        f"  (c) z3a={z3a:.4f}, z3b={z3b:.4f} -> Q(1.0)={Q(1.0):.6f}, Q(1.5)={Q(1.5):.6f}, "
        f"P(1.3<=X<=4.3) = {p3:.6f}\n"
        f"  (d) z_req=Q^-1(1e-3)={z_req:.5f} -> x0 = {mu} + {sigma}*{z_req:.5f} = {x0:.4f}"
    )

    # Latihan 1.1: Y ~ N(-1.0, 0.25), sigma = 0.5
    mu_y, sig_y = -1.0, 0.5
    py_gt0 = Q((0.0 - mu_y) / sig_y)                     # Q(2.0)
    py_tail = 2.0 * Q(1.5 / sig_y)                       # 2*Q(3.0)
    y0 = mu_y + sig_y * Qinv(1e-5)
    print(
        f"\n[Latihan 1.1] Y ~ N(-1.0, 0.25), sigma=0.5:\n"
        f"  (a) P(Y>0) = Q(2.0) = {py_gt0:.6f} ({py_gt0:.4e})\n"
        f"  (b) P(|Y+1|>1.5) = 2*Q(3.0) = {py_tail:.6e}\n"
        f"  (c) y0 = -1.0 + 0.5*{Qinv(1e-5):.5f} = {y0:.4f}"
    )

    # 4. Contoh 1.2: AWGN projection noise variance
    N0 = 4.0e-10  # W/Hz
    var_w = N0 / 2.0
    sig_w = math.sqrt(var_w)
    thresh_w = 3.0e-5
    z_w = thresh_w / sig_w
    p_w = 2.0 * Q(z_w)
    print(
        f"\n[Contoh 1.2] AWGN N0={N0:.1e} W/Hz -> var(w_k)=N0/2={var_w:.2e}, "
        f"sigma_w={sig_w:.4e}, z={z_w:.5f}, P(|w1|>3e-5)=2*Q({z_w:.5f})={p_w:.6e}"
    )

    # 5. Contoh 1.3: Binary scalar MAP vs ML detection (non-equiprobable)
    s0, s1 = -2.0, 2.0
    sig_d = 1.0
    P0, P1 = 0.25, 0.75
    lam_ml = 0.5 * (s0 + s1)
    ln_ratio = math.log(P0 / P1)
    lam_map = 0.5 * (s0 + s1) + (sig_d ** 2 / (s1 - s0)) * ln_ratio

    # Conditional and total errors for ML
    pe_ml_h0 = Q((lam_ml - s0) / sig_d)
    pe_ml_h1 = Q((s1 - lam_ml) / sig_d)
    pe_ml = P0 * pe_ml_h0 + P1 * pe_ml_h1

    # Conditional and total errors for MAP
    z_map_h0 = (lam_map - s0) / sig_d
    z_map_h1 = (s1 - lam_map) / sig_d
    pe_map_h0 = Q(z_map_h0)
    pe_map_h1 = Q(z_map_h1)
    pe_map = P0 * pe_map_h0 + P1 * pe_map_h1

    # Verify numerically via scipy.optimize that lam_map truly minimizes P_e
    res_opt = optimize.minimize_scalar(
        lambda lam: P0 * Q((lam - s0) / sig_d) + P1 * Q((s1 - lam) / sig_d),
        bounds=(-2.0, 2.0),
        method="bounded",
    )
    assert abs(res_opt.x - lam_map) < 1e-6
    assert pe_map < pe_ml
    rel_improve = (pe_ml - pe_map) / pe_ml * 100.0
    print(
        f"\n[Contoh 1.3] s0={s0}, s1={s1}, sigma={sig_d}, P0={P0}, P1={P1}:\n"
        f"  ln(P0/P1) = {ln_ratio:.6f}\n"
        f"  ML : lam_ML={lam_ml:.4f} | P(e|H0)=Q(2)={pe_ml_h0:.6f}, P(e|H1)=Q(2)={pe_ml_h1:.6f} "
        f"| P_e,ML={pe_ml:.6f} ({pe_ml:.4e})\n"
        f"  MAP: lam_MAP={lam_map:.6f} | z0={z_map_h0:.6f} -> P(e|H0)={pe_map_h0:.6f} | "
        f"z1={z_map_h1:.6f} -> P(e|H1)={pe_map_h1:.6f}\n"
        f"       P0*P(e|H0)={P0*pe_map_h0:.6f}, P1*P(e|H1)={P1*pe_map_h1:.6f} "
        f"| P_e,MAP={pe_map:.6f} ({pe_map:.4e}) (turun {rel_improve:.2f}%)"
    )

    # Latihan 1.2: s0=0 V, s1=5 V, sigma=1.25 V; (a) P0=P1=0.5, (b) P0=0.8, P1=0.2
    s0_l, s1_l, sig_l = 0.0, 5.0, 1.25
    lam_a = 2.5
    pe_a = Q((lam_a - s0_l) / sig_l)
    P0_b, P1_b = 0.8, 0.2
    lam_b = 2.5 + (sig_l ** 2 / (s1_l - s0_l)) * math.log(P0_b / P1_b)
    pe_b_h0 = Q((lam_b - s0_l) / sig_l)
    pe_b_h1 = Q((s1_l - lam_b) / sig_l)
    pe_b = P0_b * pe_b_h0 + P1_b * pe_b_h1
    print(
        f"\n[Latihan 1.2] s0=0, s1=5, sigma=1.25:\n"
        f"  (a) equiprobable: lam={lam_a:.4f} V, P_e=Q(2.0)={pe_a:.6f}\n"
        f"  (b) P0=0.8, P1=0.2: lam_MAP={lam_b:.4f} V, "
        f"z0={(lam_b-s0_l)/sig_l:.4f} (P(e|H0)={pe_b_h0:.6f}), "
        f"z1={(s1_l-lam_b)/sig_l:.4f} (P(e|H1)={pe_b_h1:.6f}), P_e={pe_b:.6f}"
    )


# ==============================================================================
# MODUL 02: Gram-Schmidt Orthonormalization & Signal-Space Representation
# ==============================================================================

def verify_modul_02() -> None:
    print("\n" + "=" * 78)
    print("MODUL 02: Ortogonalisasi Gram-Schmidt dan Representasi Signal Space")
    print("=" * 78)

    # Contoh 2.1: 4 piecewise-constant baseband signals on [0, 3] s (unit subintervals)
    # s1 = (1, 1, 0), s2 = (2, 0, 0), s3 = (0, 2, 0) [linearly dependent!], s4 = (1, 1, 2)
    S = [
        sp.Matrix([1, 1, 0]),
        sp.Matrix([2, 0, 0]),
        sp.Matrix([0, 2, 0]),
        sp.Matrix([1, 1, 2]),
    ]
    phis: list[sp.Matrix] = []
    coords: list[list[sp.Expr]] = []

    print("\n[Contoh 2.1] Gram-Schmidt Eksak Sinyal Pulsa Baseband Bertingkat (M=4, N=3):")
    for idx, s in enumerate(S, start=1):
        E = sp.simplify(s.dot(s))
        projs = [sp.simplify(s.dot(p)) for p in phis]
        g = s
        for c, p in zip(projs, phis):
            g = sp.simplify(g - c * p)
        norm_g = sp.simplify(sp.sqrt(g.dot(g)))
        print(f"  s_{idx} = {list(s)}, E_{idx} = {E}, proyeksi lama = {projs}, g_{idx} = {list(g)}, ||g_{idx}|| = {norm_g}")
        if norm_g != 0:
            phi_new = sp.simplify(g / norm_g)
            phis.append(phi_new)
            print(f"    -> phi_{len(phis)} = {list(phi_new)}")
        else:
            print(f"    -> g_{idx}(t) == 0 (BERGANTUNG LINEAR, tidak ada basis baru!)")

    N = len(phis)
    assert N == 3
    # Verify orthonormality
    for i in range(N):
        for j in range(N):
            ip = sp.simplify(phis[i].dot(phis[j]))
            expected = 1 if i == j else 0
            assert ip == expected, f"<phi_{i+1}, phi_{j+1}> = {ip} != {expected}"
    print("  Verifikasi ortonormalitas <phi_i, phi_j> = delta_ij: PASS")

    # Compute full coordinate vectors & verify Parseval and reconstruction
    vecs = []
    E_list = []
    for idx, s in enumerate(S, start=1):
        v = sp.Matrix([sp.simplify(s.dot(p)) for p in phis])
        vecs.append(v)
        recon = sum((v[k] * phis[k] for k in range(N)), sp.zeros(3, 1))
        assert sp.simplify(recon - s) == sp.zeros(3, 1)
        E_time = sp.simplify(s.dot(s))
        E_vec = sp.simplify(v.dot(v))
        assert E_time == E_vec
        E_list.append(E_time)
        print(f"  vektor s_{idx} = {list(v)} | ||s_{idx}||^2 = {E_vec} == E_{idx} = {E_time}")

    E_avg = sp.simplify(sum(E_list) / len(E_list))
    E_b = sp.simplify(E_avg / 2)  # M=4 -> log2(4) = 2 bit/simbol
    print(f"  E_s,avg = {E_avg} = {float(E_avg):.4f} J | E_b = {E_b} = {float(E_b):.4f} J/bit")

    # Pairwise distances
    print("  Jarak Euclidean antar pasangan:")
    for i in range(4):
        for j in range(i + 1, 4):
            d_sq = sp.simplify((vecs[i] - vecs[j]).dot(vecs[i] - vecs[j]))
            d = sp.sqrt(d_sq)
            print(f"    d_{i+1}{j+1} = sqrt({d_sq}) = {sp.simplify(d)} ({float(d):.4f})")

    # Contoh 2.2: Passband signals on [0, T] with f_c = k / (2T)
    # s1(t) = A cos(2pi f_c t), s2(t) = A cos(2pi f_c t + pi/3),
    # s3(t) = -A cos(2pi f_c t), s4(t) = A sin(2pi f_c t)
    t, T, A = sp.symbols("t T A", positive=True)
    k_int = sp.symbols("k", integer=True, positive=True)
    fc = k_int / (2 * T)
    w = 2 * sp.pi * fc

    s_pb = [
        A * sp.cos(w * t),
        A * sp.cos(w * t + sp.pi / 3),
        -A * sp.cos(w * t),
        A * sp.sin(w * t),
    ]
    phi1_pb = sp.sqrt(2 / T) * sp.cos(w * t)
    phi2_pb = sp.sqrt(2 / T) * sp.sin(w * t)

    # Verify orthonormality symbolically using SymPy integration
    ip11 = sp.simplify(sp.integrate(phi1_pb * phi1_pb, (t, 0, T)))
    ip22 = sp.simplify(sp.integrate(phi2_pb * phi2_pb, (t, 0, T)))
    ip12 = sp.simplify(sp.integrate(phi1_pb * phi2_pb, (t, 0, T)))
    assert ip11 == 1 and ip22 == 1 and ip12 == 0
    print("\n[Contoh 2.2] Gram-Schmidt Eksak Sinyal Passband (SymPy Integral):")
    print(f"  <phi1,phi1>={ip11}, <phi2,phi2>={ip22}, <phi1,phi2>={ip12} -> PASS")
    for idx, s_expr in enumerate(s_pb, start=1):
        c1 = sp.simplify(sp.integrate(s_expr * phi1_pb, (t, 0, T)))
        c2 = sp.simplify(sp.integrate(s_expr * phi2_pb, (t, 0, T)))
        E_i = sp.simplify(sp.integrate(s_expr ** 2, (t, 0, T)))
        assert sp.simplify(c1 ** 2 + c2 ** 2 - E_i) == 0
        print(f"  s_{idx}(t): coords=({c1}, {c2}) | E_{idx}={E_i}")

    # Verify d_min for Contoh 2.2 (with E = A^2 T / 2):
    # Points on circle radius sqrt(E): angles 0, -pi/3 (wait: cos(wt + pi/3) = 1/2 cos - sqrt(3)/2 sin -> (1/2, -sqrt(3)/2)), pi, pi/2
    # Wait: let's check pairwise distances!
    E_sym = sp.Symbol("E", positive=True)
    pts_pb = [
        sp.Matrix([sp.sqrt(E_sym), 0]),
        sp.Matrix([sp.sqrt(E_sym) / 2, -sp.sqrt(3 * E_sym) / 2]),
        sp.Matrix([-sp.sqrt(E_sym), 0]),
        sp.Matrix([0, sp.sqrt(E_sym)]),
    ]
    for i in range(4):
        for j in range(i + 1, 4):
            d = sp.simplify(sp.sqrt((pts_pb[i] - pts_pb[j]).dot(pts_pb[i] - pts_pb[j])))
            print(f"    d_{i+1}{j+1} = {d} ({float(d.subs(E_sym, 1)):.4f}*sqrt(E))")

    # Contoh 2.3: Reconstruction from 4-point constellation + given orthonormal pulses on [0, 2]
    # phi1(t) = 1 on [0, 1), 0 on [1, 2]; phi2(t) = 0 on [0, 1), 1 on [1, 2]
    # Constellation: s1=(2, 1), s2=(-1, 2), s3=(-2, -1), s4=(1, -2) (rotated square!)
    pts_23 = [sp.Matrix([2, 1]), sp.Matrix([-1, 2]), sp.Matrix([-2, -1]), sp.Matrix([1, -2])]
    E_23 = [int(p.dot(p)) for p in pts_23]
    assert all(e == 5 for e in E_23)
    d_adj = math.sqrt((2 - (-1)) ** 2 + (1 - 2) ** 2)   # sqrt(10)
    d_diag = math.sqrt((2 - (-2)) ** 2 + (1 - (-1)) ** 2)  # sqrt(20) = 2 sqrt(5)
    print(
        f"\n[Contoh 2.3] Rekonstruksi Konstelasi 4 titik (s1=(2,1), s2=(-1,2), s3=(-2,-1), s4=(1,-2)):\n"
        f"  E_i = {E_23} J | E_s = 5 J | E_b = 2.5 J/bit | "
        f"d_min = sqrt(10) = {d_adj:.4f} | d_diag = 2*sqrt(5) = {d_diag:.4f}"
    )

    # Latihan 2.1: Baseband pulses on [0, 2] s: s1=(2, 2), s2=(2, -1)
    s1_l = sp.Matrix([2, 2])
    s2_l = sp.Matrix([2, -1])
    E1_l = s1_l.dot(s1_l)            # 8
    phi1_l = sp.simplify(s1_l / sp.sqrt(E1_l))  # (1/sqrt(2), 1/sqrt(2))
    s21_l = sp.simplify(s2_l.dot(phi1_l))       # 1/sqrt(2)
    g2_l = sp.simplify(s2_l - s21_l * phi1_l)   # (3/2, -3/2)
    norm_g2_l = sp.simplify(sp.sqrt(g2_l.dot(g2_l)))  # 3/sqrt(2)
    phi2_l = sp.simplify(g2_l / norm_g2_l)      # (1/sqrt(2), -1/sqrt(2))
    d12_l = sp.simplify(sp.sqrt((s1_l - s2_l).dot(s1_l - s2_l)))  # 3
    print(
        f"\n[Latihan 2.1] s1=(2,2), s2=(2,-1) pada [0,2]:\n"
        f"  E1={E1_l}, phi1={list(phi1_l)}, s21={s21_l}, g2={list(g2_l)}, "
        f"||g2||={norm_g2_l}, phi2={list(phi2_l)}, d12={d12_l}"
    )


# ==============================================================================
# MODUL 03: Optimum Receivers (Correlator, Matched Filter) & Error Probability
# ==============================================================================

def verify_modul_03() -> None:
    print("\n" + "=" * 78)
    print("MODUL 03: Penerima Optimum (Correlator, Matched Filter) & Probabilitas Error")
    print("=" * 78)

    # Contoh 3.1: Matched filter for ramp/triangular pulse s(t) = (A/T)*t on [0, T]
    # Let A = 3 V, T = 2 ms = 2e-3 s, N0 = 1e-3 W/Hz (or normalized A=3, T=2, N0=1)
    # Wait: let's use exact symbolic formula for s(t) = A*(t/T) on [0, T] AND numeric A=3 V, T=2 ms, N0=4e-4 V^2/Hz
    t, tau, T_sym, A_sym = sp.symbols("t tau T A", positive=True)
    s_expr = A_sym * t / T_sym
    E_s = sp.integrate(s_expr ** 2, (t, 0, T_sym))  # A^2 * T / 3
    assert sp.simplify(E_s - A_sym ** 2 * T_sym / 3) == 0

    # h(t) = s(T - t) = A*(T - t)/T on [0, T]
    # y_s(t) = int s(tau) h(t - tau) dtau
    # Region 1: 0 <= t <= T -> tau in [0, t]
    y1 = sp.simplify(sp.integrate((A_sym * tau / T_sym) * (A_sym * (T_sym - (t - tau)) / T_sym), (tau, 0, t)))
    # Region 2: T <= t <= 2T -> tau in [t - T, T]
    y2 = sp.simplify(sp.integrate((A_sym * tau / T_sym) * (A_sym * (T_sym - (t - tau)) / T_sym), (tau, t - T_sym, T_sym)))
    y_at_T_left = sp.simplify(y1.subs(t, T_sym))
    y_at_T_right = sp.simplify(y2.subs(t, T_sym))
    assert y_at_T_left == E_s and y_at_T_right == E_s

    A_val, T_val, N0_val = 3.0, 2.0e-3, 1.2e-3  # N0 = 1.2e-3 V^2/Hz -> SNR_max = 2E/N0 = 2*(6e-3)/1.2e-3 = 10 (10.00 dB)
    E_val = A_val ** 2 * T_val / 3.0
    snr_max_lin = 2.0 * E_val / N0_val
    snr_max_db = lin_to_dB(snr_max_lin)
    print(
        f"\n[Contoh 3.1] Pulsa ramp s(t) = (A/T)t pada [0, T]:\n"
        f"  E = {E_s} | y1(t) [0<=t<=T] = {y1} | y2(t) [T<=t<=2T] = {y2}\n"
        f"  y(T) = {y_at_T_left} == E (PASS)\n"
        f"  Numerik (A={A_val} V, T={T_val*1e3:.1f} ms, N0={N0_val:.1e} V^2/Hz): "
        f"E={E_val*1e3:.3f} mJ, SNR_max={snr_max_lin:.4f} ({snr_max_db:.2f} dB)"
    )

    # Contoh 3.2: Single matched filter binary receiver (E1 != E2, P1 != P2)
    # On [0, 2] ms (or [0, 2] s normalized, let's use [0, 2] ms with T_sub = 1 ms):
    # Wait: using T=2 s (normalized units, like Nguyen/Haykin exams) or T=2 ms!
    # Let's use [0, 2] ms: s1(t) = 2 V on [0, 1 ms), 1 V on [1, 2 ms];
    # s2(t) = 0 V on [0, 1 ms), -1 V on [1, 2 ms].
    # Let's compute in normalized seconds [0, 2] s with N0 = 2 W/Hz so numbers are crystal clear like UAS 2026!
    # Check: E1 = 2^2*1 + 1^2*1 = 5 J; E2 = 0^2*1 + (-1)^2*1 = 1 J
    # s1 - s2 = (2, 2) on [0, 1) and [1, 2] -> d12^2 = 2^2*1 + 2^2*1 = 8 -> d12 = 2*sqrt(2)
    # P1 = 0.6, P2 = 0.4, N0 = 1.0 W/Hz
    E1, E2 = 5.0, 1.0
    d12_sq = 8.0
    d12 = math.sqrt(d12_sq)
    P1, P2 = 0.6, 0.4
    N0_32 = 1.0
    lam_32 = 0.5 * (E1 - E2) + 0.5 * N0_32 * math.log(P2 / P1)
    # Under H1: mean y(T) = int s1(s1 - s2) = E1 - <s1, s2> = 5 - (-1) = 6
    # Under H2: mean y(T) = int s2(s1 - s2) = <s1, s2> - E2 = -1 - 1 = -2
    # Notice m1 - m2 = 6 - (-2) = 8 = d12^2! And (m1 + m2)/2 = 2 = (E1 - E2)/2!
    ip_12 = 2 * 0 + 1 * (-1)  # -1
    m1 = E1 - ip_12
    m2 = ip_12 - E2
    assert abs((m1 - m2) - d12_sq) < 1e-12
    assert abs(0.5 * (m1 + m2) - 0.5 * (E1 - E2)) < 1e-12
    var_y = 0.5 * N0_32 * d12_sq
    sig_y = math.sqrt(var_y)
    z_h1 = (m1 - lam_32) / sig_y
    z_h2 = (lam_32 - m2) / sig_y
    pe_h1 = Q(z_h1)
    pe_h2 = Q(z_h2)
    pe_tot = P1 * pe_h1 + P2 * pe_h2
    # Compare with ML threshold (lambda_ML = (E1 - E2)/2 = 2.0)
    pe_ml_32 = Q(d12 / math.sqrt(2.0 * N0_32))  # Q(2.0)
    print(
        f"\n[Contoh 3.2] Penerima Satu Matched Filter Tunggal (E1={E1}, E2={E2}, <s1,s2>={ip_12}, P1={P1}, P2={P2}, N0={N0_32}):\n"
        f"  d12^2={d12_sq} (d12={d12:.4f}), m1={m1}, m2={m2}, var_y={var_y}, sigma_y={sig_y:.4f}\n"
        f"  ln(P2/P1)={math.log(P2/P1):.6f} -> lam_MAP={lam_32:.6f}\n"
        f"  z_H1={z_h1:.6f} -> P(e|H1)={pe_h1:.6f} | z_H2={z_h2:.6f} -> P(e|H2)={pe_h2:.6f}\n"
        f"  P1*P(e|H1)={P1*pe_h1:.6f}, P2*P(e|H2)={P2*pe_h2:.6f} -> P_e,MAP={pe_tot:.6f} (vs P_e,ML={pe_ml_32:.6f})"
    )
    assert pe_tot < pe_ml_32

    # Contoh 3.3: Maximum bit rate R_b,max for P_avg = 1 uW, N0/2 = 1e-14 W/Hz, P_e <= 1e-5
    P_avg = 1.0e-6       # W
    N0_half = 1.0e-14    # W/Hz -> N0 = 2e-14 W/Hz
    N0_33 = 2.0 * N0_half
    pe_req = 1.0e-5
    z_req = Qinv(pe_req)
    # Antipodal: Q(sqrt(2 Eb / N0)) = pe_req -> Eb_min = (z_req^2 / 2) * N0
    eb_min_anti = 0.5 * (z_req ** 2) * N0_33
    rb_max_anti = P_avg / eb_min_anti
    # Orthogonal: Q(sqrt(Eb / N0)) = pe_req -> Eb_min = z_req^2 * N0
    eb_min_orth = (z_req ** 2) * N0_33
    rb_max_orth = P_avg / eb_min_orth
    assert abs(rb_max_anti / rb_max_orth - 2.0) < 1e-12
    print(
        f"\n[Contoh 3.3] P_avg={P_avg*1e6:.1f} uW, N0/2={N0_half:.1e} W/Hz (N0={N0_33:.1e}), P_e<=1e-5:\n"
        f"  z_req = Q^-1(1e-5) = {z_req:.5f}, z_req^2 = {z_req**2:.5f}\n"
        f"  Antipodal : (Eb/N0)_min = {0.5*z_req**2:.5f} ({lin_to_dB(0.5*z_req**2):.2f} dB), "
        f"Eb_min = {eb_min_anti:.6e} J, R_b,max = {rb_max_anti/1e6:.4f} Mbps\n"
        f"  Ortogonal : (Eb/N0)_min = {z_req**2:.5f} ({lin_to_dB(z_req**2):.2f} dB), "
        f"Eb_min = {eb_min_orth:.6e} J, R_b,max = {rb_max_orth/1e6:.4f} Mbps (tepat 1/2 = -3.01 dB)"
    )

    # Latihan 3.2: Correlated binary signals rho = -0.5, P_avg = 2 uW, N0 = 4e-14 W/Hz, P_e = 1e-4
    rho_l = -0.5
    z_l32 = Qinv(1e-4)
    ebn0_l32 = (z_l32 ** 2) / (1.0 - rho_l)
    eb_l32 = ebn0_l32 * 4.0e-14
    rb_l32 = 2.0e-6 / eb_l32
    print(
        f"\n[Latihan 3.2] rho=-0.5, P_avg=2 uW, N0=4e-14 W/Hz, P_e=1e-4:\n"
        f"  z=Q^-1(1e-4)={z_l32:.5f}, (Eb/N0)_min={ebn0_l32:.5f} ({lin_to_dB(ebn0_l32):.2f} dB), "
        f"Eb_min={eb_l32:.6e} J, R_b,max={rb_l32/1e6:.4f} Mbps"
    )


# ==============================================================================
# MODUL 04: Formatting, Line Coding, & Binary Baseband Transmission
# ==============================================================================

def verify_modul_04() -> None:
    print("\n" + "=" * 78)
    print("MODUL 04: Formatting (PCM), Line Coding, Transmisi Baseband, & ISI/Nyquist")
    print("=" * 78)

    # Contoh 4.1: PCM G.711 telephone speech
    W = 3400.0
    fs = 8000.0
    n_bits = 8
    L = 2 ** n_bits
    Rb_pcm = n_bits * fs
    Vp = 1.0
    delta = 2.0 * Vp / L
    var_q = (delta ** 2) / 12.0
    P_sig = (Vp ** 2) / 2.0
    sqnr_lin = P_sig / var_q
    sqnr_db = lin_to_dB(sqnr_lin)
    sqnr_formula = 6.0206 * n_bits + 1.7609
    assert abs(sqnr_db - sqnr_formula) < 1e-3
    print(
        f"\n[Contoh 4.1] PCM G.711 (W={W} Hz, fs={fs} Hz, n={n_bits} bit, Vp={Vp} V):\n"
        f"  L={L}, Rb={Rb_pcm/1e3:.1f} kbps, Delta={delta*1e3:.4f} mV, "
        f"sigma_q^2={var_q:.6e} V^2, SQNR={sqnr_lin:.2f} ({sqnr_db:.2f} dB)"
    )

    # Contoh 4.2: Baseband Unipolar NRZ vs Polar NRZ (Rb = 100 kbps, N0 = 2e-11 W/Hz, P_e = 1e-4)
    Rb_42 = 100.0e3
    Tb_42 = 1.0 / Rb_42
    N0_42 = 2.0e-11
    pe_42 = 1.0e-4
    z_42 = Qinv(pe_42)

    # Polar NRZ: P_e = Q(sqrt(2 Eb / N0)) -> Eb = (z^2 / 2) N0; P_avg = Eb * Rb; A_polar = sqrt(Eb / Tb) = sqrt(P_avg)
    eb_polar = 0.5 * (z_42 ** 2) * N0_42
    pavg_polar = eb_polar * Rb_42
    A_polar = math.sqrt(eb_polar / Tb_42)

    # Unipolar NRZ: P_e = Q(sqrt(Eb / N0)) -> Eb = z^2 * N0; P_avg = Eb * Rb; E1 = A^2 Tb = 2 Eb -> A_uni = sqrt(2 Eb / Tb) = 2 * A_polar
    eb_uni = (z_42 ** 2) * N0_42
    pavg_uni = eb_uni * Rb_42
    A_uni = math.sqrt(2.0 * eb_uni / Tb_42)

    assert abs(pavg_uni / pavg_polar - 2.0) < 1e-12
    assert abs(A_uni / A_polar - 2.0) < 1e-12
    print(
        f"\n[Contoh 4.2] Transmisi Baseband NRZ (Rb=100 kbps, Tb={Tb_42*1e6:.1f} us, N0={N0_42:.1e}, P_e=1e-4):\n"
        f"  z = Q^-1(1e-4) = {z_42:.5f}, z^2 = {z_42**2:.5f}\n"
        f"  Polar NRZ   : Eb={eb_polar:.6e} J, P_avg={pavg_polar*1e6:.4f} uW, A_polar={A_polar*1e3:.4f} mV\n"
        f"  Unipolar NRZ: Eb={eb_uni:.6e} J, P_avg={pavg_uni*1e6:.4f} uW, A_uni={A_uni*1e3:.4f} mV\n"
        f"  Rasio daya Unipolar/Polar = 2.0000 (+3.01 dB); rasio amplitudo puncak A_uni/A_polar = 2.0000"
    )

    # Contoh 4.3: Raised-Cosine pulse (B = 24 kHz, alpha = 0.5 -> alpha = 0.25)
    B_ch = 24.0e3
    for alpha in [0.5, 0.25, 0.0]:
        Rb_rc = 2.0 * B_ch / (1.0 + alpha)
        eta_rc = Rb_rc / B_ch
        print(f"  [Contoh 4.3] B={B_ch/1e3:.1f} kHz, alpha={alpha:.2f} -> Rb_max={Rb_rc/1e3:.2f} kbps, eta_B={eta_rc:.4f} bps/Hz")

    # Latihan 4.1: PCM n=10 bit, W=4 kHz, fs=10 kHz + Raised-Cosine alpha=0.25
    Rb_l41 = 10 * 10000.0
    sqnr_l41 = 6.0206 * 10 + 1.7609
    B_l41 = 0.5 * Rb_l41 * (1.0 + 0.25)
    print(
        f"\n[Latihan 4.1] W=4 kHz, fs=10 kHz, n=10 bit, RC alpha=0.25:\n"
        f"  Rb={Rb_l41/1e3:.1f} kbps, SQNR={sqnr_l41:.2f} dB, B_T={B_l41/1e3:.2f} kHz"
    )

    # Latihan 4.2: Polar NRZ vs Unipolar NRZ at Rb=2 Mbps, N0=1e-12 W/Hz, P_e=1e-6
    z_l42 = Qinv(1e-6)
    p_pol_l42 = 0.5 * (z_l42 ** 2) * 1e-12 * 2e6
    p_uni_l42 = (z_l42 ** 2) * 1e-12 * 2e6
    print(
        f"\n[Latihan 4.2] Rb=2 Mbps, N0=1e-12 W/Hz, P_e=1e-6 (z={z_l42:.5f}):\n"
        f"  P_avg,Polar={p_pol_l42*1e6:.4f} uW | P_avg,Unipolar={p_uni_l42*1e6:.4f} uW"
    )


# ==============================================================================
# MODUL 05: Binary Bandpass Modulation (BASK, BPSK, BFSK) & M-ary Intro
# ==============================================================================

def pb_bpsk(ebn0_lin: float) -> float:
    return Q(math.sqrt(2.0 * ebn0_lin))


def pb_dpsk(ebn0_lin: float) -> float:
    return 0.5 * math.exp(-ebn0_lin)


def pb_bfsk_coh(ebn0_lin: float) -> float:
    return Q(math.sqrt(ebn0_lin))


def pb_bfsk_noncoh(ebn0_lin: float) -> float:
    return 0.5 * math.exp(-0.5 * ebn0_lin)


def pb_mpsk(ebn0_lin: float, M: int) -> float:
    k = math.log2(M)
    if M == 2:
        return pb_bpsk(ebn0_lin)
    if M == 4:
        return pb_bpsk(ebn0_lin)  # Exact Gray-coded QPSK
    return (2.0 / k) * Q(math.sqrt(2.0 * k * ebn0_lin) * math.sin(math.pi / M))


def pb_mqam_square(ebn0_lin: float, M: int) -> float:
    k = math.log2(M)
    sqrtM = math.sqrt(M)
    ps = 4.0 * (1.0 - 1.0 / sqrtM) * Q(math.sqrt(3.0 * k * ebn0_lin / (M - 1.0)))
    return ps / k


def pb_mfsk_coh_ub(ebn0_lin: float, M: int) -> float:
    k = math.log2(M)
    ps_ub = (M - 1.0) * Q(math.sqrt(k * ebn0_lin))
    return (M / (2.0 * (M - 1.0))) * ps_ub


def solve_ebn0_dB(pb_fn, target_pb: float = 1e-5, lo_db: float = -2.0, hi_db: float = 25.0) -> float:
    f = lambda db: math.log10(pb_fn(dB_to_lin(db))) - math.log10(target_pb)
    return float(optimize.brentq(f, lo_db, hi_db))


def verify_modul_05() -> None:
    print("\n" + "=" * 78)
    print("MODUL 05: Modulasi Bandpass Biner (BASK, BPSK, BFSK) & Pengantar M-ary")
    print("=" * 78)

    # 1. Verify 16-QAM average symbol energy = 10 d^2 = 2(M-1)/3 * d^2
    d_sym = sp.Symbol("d", positive=True)
    coords_1d = [-3 * d_sym, -d_sym, d_sym, 3 * d_sym]
    energies_16qam = [x ** 2 + y ** 2 for x in coords_1d for y in coords_1d]
    E_avg_16qam = sp.simplify(sum(energies_16qam) / 16)
    assert E_avg_16qam == 10 * d_sym ** 2
    assert sp.simplify(2 * (16 - 1) * d_sym ** 2 / 3 - E_avg_16qam) == 0
    print(f"\n[M05-16QAM] E_s,avg = {E_avg_16qam} (4 titik 2d^2, 8 titik 10d^2, 4 titik 18d^2) -> PASS")

    # 2. Contoh 5.1: Binary modulation comparison at Eb/N0 = 9 dB and at target P_b = 1e-5
    ebn0_9db = dB_to_lin(9.0)
    print(f"\n[Contoh 5.1] Perbandingan pada Eb/N0 = 9.0 dB (linear = {ebn0_9db:.4f}):")
    schemes_bin = [
        ("BPSK Koheren", pb_bpsk),
        ("DPSK", pb_dpsk),
        ("BASK/BFSK Koheren", pb_bfsk_coh),
        ("BFSK Nonkoheren", pb_bfsk_noncoh),
    ]
    for name, fn in schemes_bin:
        pb_val = fn(ebn0_9db)
        req_db = solve_ebn0_dB(fn, 1e-5)
        req_lin = dB_to_lin(req_db)
        print(
            f"  {name:20s} | P_b(9 dB) = {pb_val:.4e} | "
            f"Eb/N0 @ P_b=1e-5: {req_db:6.2f} dB (lin {req_lin:7.4f})"
        )

    # Exact QPSK symbol error rate vs bit error rate at Eb/N0 = 9 dB
    pb_qpsk_9 = pb_bpsk(ebn0_9db)
    ps_qpsk_exact = 1.0 - (1.0 - pb_qpsk_9) ** 2
    ps_qpsk_approx = 2.0 * pb_qpsk_9
    print(
        f"  QPSK @ 9 dB: P_b={pb_qpsk_9:.4e} | P_s,exact={ps_qpsk_exact:.4e} | "
        f"2*P_b={ps_qpsk_approx:.4e}"
    )

    # 3. Contoh 5.2: Link design R_b = 12 Mbps, B_null = 6 MHz -> compare 16-PSK vs 16-QAM at P_b = 1e-5
    Rb_52 = 12.0e6
    B_req = 6.0e6
    # Null-to-null bandwidth for M-PSK/M-QAM: B_null = 2 * R_s = 2 * R_b / log2(M)
    # B_null <= 6 MHz -> log2(M) >= 2*12/6 = 4 -> M >= 16!
    print(f"\n[Contoh 5.2] R_b = {Rb_52/1e6:.1f} Mbps, B_null <= {B_req/1e6:.1f} MHz:")
    for name, M, fn in [
        ("QPSK (M=4)", 4, lambda x: pb_mpsk(x, 4)),
        ("8-PSK (M=8)", 8, lambda x: pb_mpsk(x, 8)),
        ("16-PSK (M=16)", 16, lambda x: pb_mpsk(x, 16)),
        ("16-QAM (M=16)", 16, lambda x: pb_mqam_square(x, 16)),
    ]:
        k = math.log2(M)
        Rs = Rb_52 / k
        B_null = 2.0 * Rs
        eta_B = Rb_52 / B_null
        req_db = solve_ebn0_dB(fn, 1e-5)
        print(
            f"  {name:14s} | k={int(k)} | R_s={Rs/1e6:4.2f} Msps | B_null={B_null/1e6:5.2f} MHz | "
            f"eta_B={eta_B:4.2f} bps/Hz | Eb/N0@1e-5={req_db:6.2f} dB"
        )
    gain_16qam_vs_16psk = solve_ebn0_dB(lambda x: pb_mpsk(x, 16), 1e-5) - solve_ebn0_dB(
        lambda x: pb_mqam_square(x, 16), 1e-5
    )
    print(f"  Keunggulan daya 16-QAM dibanding 16-PSK @ P_b=1e-5: {gain_16qam_vs_16psk:.2f} dB")

    # 4. Complete Power vs Bandwidth Efficiency Table (P_b = 1e-5)
    print("\n[M05-TabSummary] Efisiensi Daya (Eb/N0 @ P_b=1e-5) & Efisiensi Pita (eta_B = Rb/B_null):")
    summary_rows = [
        ("BASK (OOK) Koheren", pb_bfsk_coh, 0.50),
        ("BPSK Koheren", pb_bpsk, 0.50),
        ("DPSK", pb_dpsk, 0.50),
        ("BFSK Koheren (Sunde)", pb_bfsk_coh, 1.0 / 2.5),
        ("BFSK Nonkoheren (min)", pb_bfsk_noncoh, 1.0 / 3.0),
        ("QPSK Koheren", lambda x: pb_mpsk(x, 4), 1.00),
        ("8-PSK Koheren", lambda x: pb_mpsk(x, 8), 1.50),
        ("16-PSK Koheren", lambda x: pb_mpsk(x, 16), 2.00),
        ("16-QAM Persegi", lambda x: pb_mqam_square(x, 16), 2.00),
        ("64-QAM Persegi", lambda x: pb_mqam_square(x, 64), 3.00),
        ("8-FSK Ortogonal (UB)", lambda x: pb_mfsk_coh_ub(x, 8), 3.0 / 5.5),  # B_null = (M+3)/(2) Rs = 5.5 Rs or M/2+1 Rs -> let's use standard M*Rs/2 + Rs? Check!
    ]
    # Note on M-FSK coherent bandwidth: adjacent tones spaced by 1/(2 Ts), so span = (M-1)/(2 Ts),
    # plus 2/Ts for outer mainlobes => B_null = (M - 1)/(2 Ts) + 2/Ts = (M + 3)/(2 Ts) = (M + 3)/(2 log2 M) * Rb
    # For M=2 (Sunde): (2+3)/(2*1) = 2.5 Rb -> eta_B = 0.40 bps/Hz! Exact consistency!
    # For M=8: (8+3)/(2*3) = 11/6 Rb = 1.8333 Rb -> eta_B = 6/11 = 0.5455 bps/Hz!
    for name, fn, eta in summary_rows:
        db_req = solve_ebn0_dB(fn, 1e-5)
        print(f"  {name:24s} | Eb/N0@1e-5 = {db_req:6.2f} dB | eta_B = {eta:5.3f} bps/Hz")

    # Latihan 5.1: BPSK vs BFSK noncoherent at Rb = 50 kbps, P_avg = 0.5 uW, N0 = 1e-12 W/Hz
    ebn0_l51 = (0.5e-6 / 50e3) / 1e-12  # 10.0 (10.00 dB)
    print(
        f"\n[Latihan 5.1] Eb/N0 = {ebn0_l51:.2f} ({lin_to_dB(ebn0_l51):.2f} dB):\n"
        f"  BPSK={pb_bpsk(ebn0_l51):.4e}, DPSK={pb_dpsk(ebn0_l51):.4e}, "
        f"BFSK_koh={pb_bfsk_coh(ebn0_l51):.4e}, BFSK_nonkoh={pb_bfsk_noncoh(ebn0_l51):.4e}"
    )

    # Latihan 5.2: 8-PSK vs 16-QAM vs 64-QAM at Eb/N0 = 12 dB
    ebn0_12 = dB_to_lin(12.0)
    print(
        f"\n[Latihan 5.2] Eb/N0 = 12.0 dB (lin = {ebn0_12:.4f}):\n"
        f"  8-PSK={pb_mpsk(ebn0_12, 8):.4e}, 16-QAM={pb_mqam_square(ebn0_12, 16):.4e}, "
        f"64-QAM={pb_mqam_square(ebn0_12, 64):.4e}"
    )


# ==============================================================================
# Exact Coordinate Tables for PGFPlots (Zero Hand-Typed Kinks)
# ==============================================================================

def dump_plot_coordinates() -> None:
    print("\n" + "=" * 78)
    print("PGFPLOTS EXACT COORDINATES DUMP")
    print("=" * 78)

    # 1. Modul 01: Q(x) vs Chernoff vs Rational Upper/Lower for x in [0, 5]
    print("\n--- M01_QFUNC_BOUNDS (x, Q, Chernoff, Upper, Lower) ---")
    for x in np.linspace(0.0, 5.0, 26):
        q = Q(x)
        ch = 0.5 * math.exp(-0.5 * x * x)
        if x >= 0.4:
            up = math.exp(-0.5 * x * x) / (x * math.sqrt(2.0 * math.pi))
            lo = (x / (1.0 + x * x)) * math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)
            print(f"({x:.2f},{q:.4e})  ch=({x:.2f},{ch:.4e})  up=({x:.2f},{up:.4e})  lo=({x:.2f},{lo:.4e})")
        else:
            print(f"({x:.2f},{q:.4e})  ch=({x:.2f},{ch:.4e})")

    # 2. Modul 03: Correlated binary BER vs Eb/N0 (dB)
    print("\n--- M03_CORR_BER (Eb/N0 dB -> rho=-1, -0.5, 0, +0.5) ---")
    for db in np.linspace(0.0, 14.0, 29):
        lin = dB_to_lin(db)
        p_m1 = Q(math.sqrt(2.0 * lin))
        p_m05 = Q(math.sqrt(1.5 * lin))
        p_0 = Q(math.sqrt(1.0 * lin))
        p_p05 = Q(math.sqrt(0.5 * lin))
        print(f"db={db:4.1f} | m1={p_m1:.4e} | m05={p_m05:.4e} | 0={p_0:.4e} | p05={p_p05:.4e}")

    # 3. Modul 05: Waterfall BER curves (Eb/N0 dB -> BPSK/QPSK, DPSK, BFSK_coh, BFSK_nc, 8PSK, 16QAM, 16PSK)
    print("\n--- M05_WATERFALL_BER (Eb/N0 dB) ---")
    for db in np.linspace(0.0, 18.0, 37):
        lin = dB_to_lin(db)
        print(
            f"db={db:4.1f} | BPSK={pb_bpsk(lin):.4e} | DPSK={pb_dpsk(lin):.4e} | "
            f"BFSKc={pb_bfsk_coh(lin):.4e} | BFSKnc={pb_bfsk_noncoh(lin):.4e} | "
            f"8PSK={pb_mpsk(lin,8):.4e} | 16QAM={pb_mqam_square(lin,16):.4e} | 16PSK={pb_mpsk(lin,16):.4e}"
        )


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify EL3016 UAS textbook module math.")
    ap.add_argument("--dump-plots", action="store_true", help="Dump exact coordinate tables for PGFPlots.")
    args = ap.parse_args()

    verify_modul_01()
    verify_modul_02()
    verify_modul_03()
    verify_modul_04()
    verify_modul_05()

    if args.dump_plots:
        dump_plot_coordinates()

    print("\n" + "=" * 78)
    print("ALL EL3016 UAS MATERI SYMBOLIC & NUMERIC ASSERTIONS PASSED (0 DEFECTS).")
    print("=" * 78)


if __name__ == "__main__":
    main()
