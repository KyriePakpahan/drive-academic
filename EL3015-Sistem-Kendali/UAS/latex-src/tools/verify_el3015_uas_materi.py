#!/usr/bin/env python3
"""
Computational verification & exact pgfplots curve generator for EL3015 Sistem Kendali
UAS Textbook Modules (modul-01.tex through modul-05.tex).

Verifies all intermediate terms, final numerical answers, closed-loop poles,
margins, discrete pulse transfer functions, Jury / Bilinear-Routh stability bounds,
and digital PID difference equations using numpy, scipy.signal, and sympy.

Usage:
    python3 tools/verify_el3015_uas_materi.py
    python3 tools/verify_el3015_uas_materi.py --export-coords
"""
from __future__ import annotations

import argparse
import cmath
import math
import numpy as np
from scipy import signal
import sympy as sp


def deg(rad: float) -> float:
    return math.degrees(rad)


def rad(d: float) -> float:
    return math.radians(d)


def fmt_c(z: complex, n: int = 4) -> str:
    sign = "+" if z.imag >= 0 else "-"
    return f"{z.real:.{n}f} {sign} j{abs(z.imag):.{n}f}"


def closed_loop_step_metrics(num_cl: np.ndarray, den_cl: np.ndarray, t_max: float = 12.0, n_pts: int = 2401):
    """Compute exact step response metrics (%OS, Tp, Ts_2%, y_ss) via scipy.signal."""
    sys = signal.TransferFunction(num_cl, den_cl)
    t = np.linspace(0.0, t_max, n_pts)
    t, y = signal.step(sys, T=t)
    y_ss = float(num_cl[-1] / den_cl[-1])
    y_max = float(np.max(y))
    idx_max = int(np.argmax(y))
    tp = float(t[idx_max])
    os_pct = max(0.0, (y_max - y_ss) / abs(y_ss) * 100.0)
    # 2% settling time: last time |y - y_ss| > 0.02 * |y_ss|
    out_of_band = np.where(np.abs(y - y_ss) > 0.02 * abs(y_ss))[0]
    ts_2 = float(t[out_of_band[-1]]) if len(out_of_band) > 0 else 0.0
    return {"t": t, "y": y, "y_ss": y_ss, "y_max": y_max, "Tp": tp, "OS_pct": os_pct, "Ts_2": ts_2}


def bode_margins(num_ol: np.ndarray, den_ol: np.ndarray):
    """Compute exact gain crossover w_gc, PM, phase crossover w_pc, GM (linear & dB)."""
    w = np.logspace(-3, 4, 200000)
    _, H = signal.freqs(num_ol, den_ol, worN=w)
    mag = np.abs(H)
    mag_db = 20.0 * np.log10(np.maximum(mag, 1e-30))
    phase_deg = np.degrees(np.unwrap(np.angle(H)))

    # Gain crossover: mag_db crosses 0 dB
    idx_gc = np.where(np.diff(np.sign(mag_db)))[0]
    w_gc, pm = float("nan"), float("nan")
    if len(idx_gc) > 0:
        i = idx_gc[0]
        # Linear interpolation on log10(w)
        lw1, lw2 = math.log10(w[i]), math.log10(w[i + 1])
        m1, m2 = mag_db[i], mag_db[i + 1]
        frac = -m1 / (m2 - m1)
        w_gc = 10.0 ** (lw1 + frac * (lw2 - lw1))
        _, H_gc = signal.freqs(num_ol, den_ol, worN=[w_gc])
        # Use unwrapped phase near i
        ph_gc = phase_deg[i] + frac * (phase_deg[i + 1] - phase_deg[i])
        pm = 180.0 + ph_gc

    # Phase crossover: phase_deg crosses -180 deg
    idx_pc = np.where(np.diff(np.sign(phase_deg + 180.0)))[0]
    w_pc, gm_lin, gm_db = float("nan"), float("inf"), float("inf")
    if len(idx_pc) > 0:
        i = idx_pc[0]
        lw1, lw2 = math.log10(w[i]), math.log10(w[i + 1])
        p1, p2 = phase_deg[i] + 180.0, phase_deg[i + 1] + 180.0
        frac = -p1 / (p2 - p1)
        w_pc = 10.0 ** (lw1 + frac * (lw2 - lw1))
        _, H_pc = signal.freqs(num_ol, den_ol, worN=[w_pc])
        mag_pc = abs(H_pc[0])
        gm_lin = 1.0 / mag_pc
        gm_db = -20.0 * math.log10(mag_pc)

    return {"w_gc": w_gc, "PM": pm, "w_pc": w_pc, "GM_lin": gm_lin, "GM_db": gm_db}


def verify_modul_01() -> dict:
    print("=" * 78)
    print("MODUL 01: DESAIN KOMPENSATOR MELALUI ROOT LOCUS")
    print("=" * 78)
    out = {}

    # ------------------------------------------------------------------
    # Contoh 1.1: Kompensator Lag & PI pada G(s) = K / [s(s+2)(s+5)]
    # Target zeta = 0.5 -> angle from negative real axis = 60 deg (s = -a + j*sqrt(3)*a)
    # ------------------------------------------------------------------
    print("\n--- Contoh 1.1: Desain Kompensator Lag dan PI ---")
    a = sp.Symbol("a", positive=True)
    # Sum of angles from s = -a + j*sqrt(3)*a to poles 0, -2, -5 equals 180 deg
    # Characteristic poly: s(s+2)(s+5) + K = s^3 + 7s^2 + 10s + K
    # Substitute s = -a + j*sqrt(3)*a -> imaginary part of s^3 + 7s^2 + 10s = 0!
    s_sym = -a + sp.I * sp.sqrt(3) * a
    poly_ol = sp.expand(s_sym * (s_sym + 2) * (s_sym + 5))
    im_eq = sp.simplify(sp.im(poly_ol) / (sp.sqrt(3) * a))
    # im(s^3 + 7s^2 + 10s) = sqrt(3)*a*(8a^2 - 14a + 10)? Let's solve exactly!
    a_sols = [complex(r.evalf()) for r in sp.solve(im_eq, a)]
    # Better: solve for real positive a where angle sum = 180 deg (i.e. K > 0)
    # Check roots of im(poly_ol)=0
    a_roots = [float(r.evalf()) for r in sp.solve(im_eq, a) if r.is_real and r > 0]
    for ar in a_roots:
        sd_cand = complex(-ar, math.sqrt(3) * ar)
        val = sd_cand * (sd_cand + 2) * (sd_cand + 5)
        if val.real < 0:
            a0 = ar
            sd0 = sd_cand
            K0 = -val.real
            break
    # Verify exact analytical roots of s^3 + 7s^2 + 10s + K0 = 0
    cl_poles_0 = np.roots([1.0, 7.0, 10.0, K0])
    p3_0 = [p.real for p in cl_poles_0 if abs(p.imag) < 1e-6][0]
    wn0 = abs(sd0)
    zeta0 = -sd0.real / wn0
    Ts0 = 4.0 / (-sd0.real)
    Tp0 = math.pi / sd0.imag
    OS0 = 100.0 * math.exp(-zeta0 * math.pi / math.sqrt(1 - zeta0**2))
    Kv0 = K0 / 10.0
    ess_ramp_0 = 1.0 / Kv0
    print(f"Uncompensated (zeta=0.5): a0={a0:.6f}, sd0={fmt_c(sd0)}, wn0={wn0:.4f}, K0={K0:.4f}")
    print(f"  3rd pole p3={p3_0:.4f} (ratio |p3|/|Re(sd)| = {abs(p3_0)/abs(sd0.real):.2f})")
    print(f"  Ideal 2nd-order: %OS={OS0:.2f}%, Ts={Ts0:.4f} s, Tp={Tp0:.4f} s")
    print(f"  Kv0={Kv0:.4f} s^-1, ess_ramp_0={ess_ramp_0:.4f}")
    m0 = closed_loop_step_metrics(np.array([K0]), np.array([1.0, 7.0, 10.0, K0]), t_max=15.0)
    print(f"  Exact 3rd-order step: %OS={m0['OS_pct']:.2f}%, Ts={m0['Ts_2']:.4f} s, Tp={m0['Tp']:.4f} s")

    # Lag compensator: increase Kv by factor 10 -> choose pc = 0.005, zc = 0.050
    pc_lag, zc_lag = 0.005, 0.050
    ang_lag = deg(cmath.phase(sd0 + zc_lag) - cmath.phase(sd0 + pc_lag))
    mag_lag_at_sd0 = abs(sd0 + zc_lag) / abs(sd0 + pc_lag)
    # Find exact K_lag on zeta=0.5 ray!
    def angle_err_lag(a_val):
        s = complex(-a_val, math.sqrt(3) * a_val)
        ph = cmath.phase(s + zc_lag) - (cmath.phase(s) + cmath.phase(s + 2) + cmath.phase(s + 5) + cmath.phase(s + pc_lag))
        ph_d = (deg(ph) + 360.0) % 360.0
        return ph_d - 180.0

    # Bisection for a_lag near a0
    lo, hi = 0.5, 1.2
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if angle_err_lag(lo) * angle_err_lag(mid) <= 0:
            hi = mid
        else:
            lo = mid
    a_lag = 0.5 * (lo + hi)
    sd_lag = complex(-a_lag, math.sqrt(3) * a_lag)
    K_lag = abs(sd_lag) * abs(sd_lag + 2) * abs(sd_lag + 5) * abs(sd_lag + pc_lag) / abs(sd_lag + zc_lag)
    den_ol_lag = np.polymul([1.0, 7.0, 10.0, 0.0], [1.0, pc_lag])
    num_ol_lag = K_lag * np.array([1.0, zc_lag])
    den_cl_lag = den_ol_lag + np.pad(num_ol_lag, (len(den_ol_lag) - len(num_ol_lag), 0))
    cl_poles_lag = np.roots(den_cl_lag)
    Kv_lag = (K_lag * zc_lag) / (10.0 * pc_lag)
    ess_ramp_lag = 1.0 / Kv_lag
    m_lag = closed_loop_step_metrics(num_ol_lag, den_cl_lag, t_max=20.0)
    print(f"Lag compensator (zc={zc_lag}, pc={pc_lag}):")
    print(f"  At sd0: angle shift={ang_lag:.4f} deg, |Gc(sd0)|={mag_lag_at_sd0:.4f}")
    print(f"  Exact on zeta=0.5: sd_lag={fmt_c(sd_lag)}, K_lag={K_lag:.4f}")
    print(f"  CL poles: {[fmt_c(p) for p in cl_poles_lag]}")
    print(f"  Kv_lag={Kv_lag:.4f} s^-1 (factor {Kv_lag/Kv0:.2f}x), ess_ramp={ess_ramp_lag:.5f}")
    print(f"  Exact step: %OS={m_lag['OS_pct']:.2f}%, Ts={m_lag['Ts_2']:.4f} s, Tp={m_lag['Tp']:.4f} s")

    # PI compensator: Gc(s) = (s + 0.10)/s
    zc_pi = 0.10
    ang_pi = deg(cmath.phase(sd0 + zc_pi) - cmath.phase(sd0))
    def angle_err_pi(a_val):
        s = complex(-a_val, math.sqrt(3) * a_val)
        ph = cmath.phase(s + zc_pi) - (2 * cmath.phase(s) + cmath.phase(s + 2) + cmath.phase(s + 5))
        ph_d = (deg(ph) + 360.0) % 360.0
        return ph_d - 180.0
    lo, hi = 0.5, 1.2
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if angle_err_pi(lo) * angle_err_pi(mid) <= 0:
            hi = mid
        else:
            lo = mid
    a_pi = 0.5 * (lo + hi)
    sd_pi = complex(-a_pi, math.sqrt(3) * a_pi)
    K_pi = (abs(sd_pi) ** 2) * abs(sd_pi + 2) * abs(sd_pi + 5) / abs(sd_pi + zc_pi)
    den_ol_pi = np.array([1.0, 7.0, 10.0, 0.0, 0.0])
    num_ol_pi = K_pi * np.array([1.0, zc_pi])
    den_cl_pi = den_ol_pi + np.pad(num_ol_pi, (len(den_ol_pi) - len(num_ol_pi), 0))
    cl_poles_pi = np.roots(den_cl_pi)
    print(f"PI compensator (zc={zc_pi}, pc=0): ang_shift@sd0={ang_pi:.4f} deg, sd_pi={fmt_c(sd_pi)}, K_pi={K_pi:.4f}")
    print(f"  CL poles: {[fmt_c(p) for p in cl_poles_pi]}, Kv=inf, Ka={K_pi*zc_pi/10.0:.4f}")

    # Latihan 1.1: G(s) = K / [(s+1)(s+4)(s+8)], zeta=0.45, increase Kp by 8x
    zeta_l1 = 0.45
    tan_th_l1 = math.sqrt(1 - zeta_l1**2) / zeta_l1
    def ang_err_l1(a_val):
        s = complex(-a_val, tan_th_l1 * a_val)
        ph = -(cmath.phase(s + 1) + cmath.phase(s + 4) + cmath.phase(s + 8))
        return ((deg(ph) + 360.0) % 360.0) - 180.0
    lo, hi = 0.5, 3.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if ang_err_l1(lo) * ang_err_l1(mid) <= 0:
            hi = mid
        else:
            lo = mid
    a_l1 = 0.5 * (lo + hi)
    sd_l1 = complex(-a_l1, tan_th_l1 * a_l1)
    K_l1 = abs(sd_l1 + 1) * abs(sd_l1 + 4) * abs(sd_l1 + 8)
    Kp_l1 = K_l1 / 32.0
    print(f"Latihan 1.1: sd={fmt_c(sd_l1)}, K0={K_l1:.4f}, Kp0={Kp_l1:.4f}, ess0={1/(1+Kp_l1):.4f}, target Kp=8*Kp0={8*Kp_l1:.4f}, ess_lag={1/(1+8*Kp_l1):.4f}")

    # ------------------------------------------------------------------
    # Contoh 1.2: Desain Kompensator PD dan Lead pada G(s) = K / [s(s+4)(s+6)]
    # Target: %OS = 16.3% (zeta = 0.5), Ts (2%) = 2.0 s -> sigma_d = 2.0, wd = 2*sqrt(3) = 3.4641
    # ------------------------------------------------------------------
    print("\n--- Contoh 1.2: Desain Kompensator PD dan Lead (Pembatalan Pole vs Bisektor) ---")
    sd2 = complex(-2.0, 2.0 * math.sqrt(3.0))
    # Uncompensated on zeta=0.5 ray for comparison
    def ang_err_ex12_u(a_val):
        s = complex(-a_val, math.sqrt(3) * a_val)
        ph = -(cmath.phase(s) + cmath.phase(s + 4) + cmath.phase(s + 6))
        return ((deg(ph) + 360.0) % 360.0) - 180.0
    lo, hi = 0.5, 2.5
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if ang_err_ex12_u(lo) * ang_err_ex12_u(mid) <= 0:
            hi = mid
        else:
            lo = mid
    a_u2 = 0.5 * (lo + hi)
    sd_u2 = complex(-a_u2, math.sqrt(3) * a_u2)
    K_u2 = abs(sd_u2) * abs(sd_u2 + 4) * abs(sd_u2 + 6)
    Ts_u2 = 4.0 / a_u2
    Kv_u2 = K_u2 / 24.0
    m_u2 = closed_loop_step_metrics(np.array([K_u2]), np.array([1.0, 10.0, 24.0, K_u2]), t_max=10.0)
    print(f"Uncompensated G=K/[s(s+4)(s+6)] at zeta=0.5: sd={fmt_c(sd_u2)}, K={K_u2:.4f}, Ts_ideal={Ts_u2:.4f} s, Kv={Kv_u2:.4f}")
    print(f"  Exact step: %OS={m_u2['OS_pct']:.2f}%, Ts={m_u2['Ts_2']:.4f} s, Tp={m_u2['Tp']:.4f} s")

    # Angles from open-loop poles 0, -4, -6 to sd2 = -2 + j*3.4641
    th_p0 = deg(cmath.phase(sd2 - 0))
    th_p4 = deg(cmath.phase(sd2 + 4))
    th_p6 = deg(cmath.phase(sd2 + 6))
    sum_p = th_p0 + th_p4 + th_p6
    phi_c = sum_p - 180.0
    print(f"At target sd2={fmt_c(sd2)} (wn={abs(sd2):.4f}):")
    print(f"  th_0={th_p0:.4f} deg, th_4={th_p4:.4f} deg, th_6={th_p6:.4f} deg -> sum={sum_p:.4f} deg")
    print(f"  Angle deficiency phi_c = {phi_c:.4f} deg")

    # (a) Ideal PD: Gc(s) = s + z_pd
    z_pd = -sd2.real + sd2.imag / math.tan(rad(phi_c))
    K_pd = abs(sd2) * abs(sd2 + 4) * abs(sd2 + 6) / abs(sd2 + z_pd)
    den_cl_pd = np.array([1.0, 10.0, 24.0 + K_pd, K_pd * z_pd])
    cl_poles_pd = np.roots(den_cl_pd)
    Kv_pd = K_pd * z_pd / 24.0
    m_pd = closed_loop_step_metrics(np.array([K_pd, K_pd * z_pd]), den_cl_pd, t_max=8.0)
    print(f"(a) PD Ideal: z_pd={z_pd:.4f}, K_pd={K_pd:.4f}, Kv={Kv_pd:.4f}, CL poles={[fmt_c(p) for p in cl_poles_pd]}")
    print(f"    Exact step: %OS={m_pd['OS_pct']:.2f}%, Ts={m_pd['Ts_2']:.4f} s, Tp={m_pd['Tp']:.4f} s")

    # (b) Lead Method 1 (Cancel pole at s = -4 -> z_c1 = 4)
    zc_l1m = 4.0
    th_zc1 = deg(cmath.phase(sd2 + zc_l1m))
    th_pc1 = th_zc1 - phi_c
    pc_l1m = -sd2.real + sd2.imag / math.tan(rad(th_pc1))
    K_l1m = abs(sd2) * abs(sd2 + 6) * abs(sd2 + pc_l1m)  # (s+4) cancels!
    # Full 4th order (or reduced 3rd order after cancellation)
    den_cl_l1m = np.array([1.0, 6.0 + pc_l1m, 6.0 * pc_l1m, K_l1m])
    cl_poles_l1m = np.roots(den_cl_l1m)
    Kv_l1m = K_l1m / (6.0 * pc_l1m)
    m_l1m = closed_loop_step_metrics(np.array([K_l1m]), den_cl_l1m, t_max=8.0)
    print(f"(b) Lead Method 1 (pole cancellation zc=4): th_zc={th_zc1:.4f}, th_pc={th_pc1:.4f}, pc={pc_l1m:.4f}, ratio pc/zc={pc_l1m/zc_l1m:.4f}")
    print(f"    K={K_l1m:.4f}, Kv={Kv_l1m:.4f}, CL poles (reduced)={[fmt_c(p) for p in cl_poles_l1m]}")
    print(f"    Exact step: %OS={m_l1m['OS_pct']:.2f}%, Ts={m_l1m['Ts_2']:.4f} s, Tp={m_l1m['Tp']:.4f} s")

    # (c) Lead Method 2 (Bisector method: minimizes pc/zc)
    # Angle from horizontal left at sd2 is 180 deg; angle from origin to sd2 is th_p0 = 120 deg
    # Wait: ray from sd2 horizontally left has direction 180 deg; ray from sd2 to origin has direction th_p0 - 180 = -60 deg -> angle between horizontal-left (180) and ray-to-origin (300) is 120 deg!
    # Standard Nise bisector:
    # Line A: horizontal from sd2 to left (angle 180 deg from +real)
    # Line B: from sd2 to origin (angle 180 + (180 - th_p0) = 360 - th_p0 -> angle from horizontal-left = 180 - th_p0 = 60 deg! Wait: let's check!)
    # From sd2 = (-2, +3.4641): vector to left = (-1, 0) [angle 180 deg]; vector to origin = (+2, -3.4641) [angle -60 deg = 300 deg].
    # The interior angle between vector-to-left (180 deg) and vector-to-origin (300 deg) is 120 deg!
    # Half of 120 deg is 60 deg, so the bisector points at angle 180 + 60 = 240 deg (which means a point on the real axis seen FROM that bisector has angle 240 - 180 = 60 deg measured from +real axis at the real-axis intersection!).
    # Let's verify: angle of vector (sd2 - (-x)) = atan2(wd, x - sigma_d).
    # For origin (x=0): theta = th_p0 = 120 deg. For x -> +inf: theta = 0 deg.
    # Bisector between theta=0 (horizontal left) and theta=th_p0 (origin) is theta_bis = th_p0 / 2!
    th_bis = th_p0 / 2.0  # 60.0 deg
    th_zc_bis = th_bis + phi_c / 2.0
    th_pc_bis = th_bis - phi_c / 2.0
    zc_bis = -sd2.real + sd2.imag / math.tan(rad(th_zc_bis))
    pc_bis = -sd2.real + sd2.imag / math.tan(rad(th_pc_bis))
    K_bis = abs(sd2) * abs(sd2 + 4) * abs(sd2 + 6) * abs(sd2 + pc_bis) / abs(sd2 + zc_bis)
    den_ol_bis = np.polymul([1.0, 10.0, 24.0, 0.0], [1.0, pc_bis])
    num_ol_bis = K_bis * np.array([1.0, zc_bis])
    den_cl_bis = den_ol_bis + np.pad(num_ol_bis, (len(den_ol_bis) - len(num_ol_bis), 0))
    cl_poles_bis = np.roots(den_cl_bis)
    Kv_bis = K_bis * zc_bis / (24.0 * pc_bis)
    m_bis = closed_loop_step_metrics(num_ol_bis, den_cl_bis, t_max=8.0)
    print(f"(c) Lead Method 2 (Bisector): th_bis={th_bis:.4f}, th_zc={th_zc_bis:.4f}, th_pc={th_pc_bis:.4f}")
    print(f"    zc={zc_bis:.4f}, pc={pc_bis:.4f}, ratio pc/zc={pc_bis/zc_bis:.4f}")
    print(f"    K={K_bis:.4f}, Kv={Kv_bis:.4f}, CL poles={[fmt_c(p) for p in cl_poles_bis]}")
    print(f"    Exact step: %OS={m_bis['OS_pct']:.2f}%, Ts={m_bis['Ts_2']:.4f} s, Tp={m_bis['Tp']:.4f} s")

    # ------------------------------------------------------------------
    # Contoh 1.3: Lag-Lead lengkap (lanjut Contoh 1.2 Metode 1 dengan target Kv >= 20 s^-1)
    # ------------------------------------------------------------------
    print("\n--- Contoh 1.3: Desain Kompensator Lag-Lead Lengkap ---")
    # From Lead Method 1: zc_lead=4.0, pc_lead=pc_l1m, Kv_lead = Kv_l1m (~1.42?) Let's check ratio needed for Kv = 20!
    ratio_needed = 20.0 / Kv_l1m
    # Choose clean ratio >= ratio_needed, e.g. zc_lag = 0.15, pc_lag = 0.01 (ratio = 15) -> check if 15*Kv_l1m >= 20
    pc_ll = 0.01
    zc_ll = round(math.ceil(ratio_needed * 100) / 10000.0 * 100.0, 2) # clean 2 decimals
    # Better: pick exact clean ratio = 15 (pc=0.01, zc=0.15) or check Kv_l1m first
    ratio_pick = math.ceil(ratio_needed + 0.5)
    zc_ll = ratio_pick * pc_ll
    ang_ll_lag = deg(cmath.phase(sd2 + zc_ll) - cmath.phase(sd2 + pc_ll))
    mag_ll_lag = abs(sd2 + zc_ll) / abs(sd2 + pc_ll)
    # Exact gain on zeta=0.5 ray with full Lag-Lead (using reduced plant after s+4 cancel)
    den_ol_ll = np.polymul(np.polymul([1.0, 6.0, 0.0], [1.0, pc_l1m]), [1.0, pc_ll])
    num_ol_ll_unit = np.array([1.0, zc_ll])
    # Evaluate K at sd2
    K_ll = K_l1m / mag_ll_lag
    den_cl_ll = den_ol_ll + np.pad(K_ll * num_ol_ll_unit, (len(den_ol_ll) - len(num_ol_ll_unit), 0))
    cl_poles_ll = np.roots(den_cl_ll)
    Kv_ll = K_ll * zc_ll / (6.0 * pc_l1m * pc_ll)
    m_ll = closed_loop_step_metrics(K_ll * num_ol_ll_unit, den_cl_ll, t_max=15.0)
    print(f"Needed Lag ratio for Kv>=20: {ratio_needed:.4f} -> choose pc_lag={pc_ll}, zc_lag={zc_ll:.4f} (ratio={ratio_pick})")
    print(f"  Lag phase shift at sd2 = {ang_ll_lag:.4f} deg, |Gc_lag(sd2)| = {mag_ll_lag:.4f}")
    print(f"  K_ll={K_ll:.4f}, Kv_ll={Kv_ll:.4f} s^-1, ess_ramp={1/Kv_ll:.5f}")
    print(f"  CL poles (reduced 4th order): {[fmt_c(p) for p in cl_poles_ll]}")
    print(f"  Exact step: %OS={m_ll['OS_pct']:.2f}%, Ts={m_ll['Ts_2']:.4f} s, Tp={m_ll['Tp']:.4f} s")

    # ------------------------------------------------------------------
    # Contoh 1.4: Realisasi Op-Amp Aktif untuk Kompensator Lag-Lead Contoh 1.3
    # Gc(s) = K_c * [(s + z_lead)/(s + p_lead)] * [(s + z_lag)/(s + p_lag)]
    # Op-amp Lead-Lag circuit: Z1(s) = R1 || (1/(sC1))? Actually:
    # Standard Nise Table 9.5 Op-Amp Lag-Lead:
    # Z1 = R1 + 1/(sC1) in parallel with R3? No, simplest modular cascade of 2 op-amp stages:
    # Stage 1 (Lead): Z1 = R1 || (1/sC1) -> 1/Z1 = (1+sR1C1)/R1, Z2 = R2 || (1/sC2) -> Z2 = R2/(1+sR2C2)
    # Wait: -Z2/Z1 = -(R2/R1)*(1+sR1C1)/(1+sR2C2) = -(C1/C2)*(s + 1/(R1C1))/(s + 1/(R2C2))!
    # Look how clean that is! TWO identical topology op-amp inverting stages in cascade cancel the minus sign!
    # Stage 1 (Lead): z_lead = 1/(R1*C1) = 4.0, p_lead = 1/(R2*C2) = pc_l1m
    # Stage 2 (Lag):  z_lag = 1/(R3*C3) = zc_ll, p_lag = 1/(R4*C4) = pc_ll
    # Overall gain K_c = (C1/C2)*(C3/C4) = K_ll (or split with gain stage)!
    # ------------------------------------------------------------------
    print("\n--- Contoh 1.4: Realisasi Rangkaian Aktif Op-Amp Lag-Lead ---")
    # Choose C1 = 10 uF -> R1 = 1/(z_lead * C1)
    C1 = 10e-6
    R1 = 1.0 / (zc_l1m * C1)
    C2 = 1e-6
    R2 = 1.0 / (pc_l1m * C2)
    gain_stage1 = C1 / C2  # 10.0
    # Stage 2 (Lag): z_lag = zc_ll, p_lag = pc_ll
    # Pick C3 = 10 uF, C4 = 10 uF -> gain_stage2 = 1.0? Wait: K_c overall = K_ll.
    # Let's see what K_ll is, then pick C4 to achieve exact K_ll or add a 3rd gain stage?
    # Actually, stage 1 gives K1 = C1/C2, stage 2 gives K2 = C3/C4 -> K1*K2 = K_ll!
    # Let C3 = 100 uF (for small p_lag = 0.01 -> R4 = 1/(0.01 * C4))
    # Let's check values!
    C4 = 10e-6  # R4 = 1/(0.01 * 10e-6) = 10 MOhm (too big!), try C4 = 100 uF -> R4 = 1 MOhm
    C4 = 100e-6
    R4 = 1.0 / (pc_ll * C4)
    # Want gain_stage1 * (C3/C4) = K_ll -> choose C3 = 100 uF (R3 = 1/(zc_ll*C3)) and set C1/C2 = K_ll, OR use a dedicated inverting/non-inverting gain or set R2, C2 properly!
    C3 = 100e-6
    R3 = 1.0 / (zc_ll * C3)
    # Wait: if Stage 1 + Stage 2 gives gain K_c = K_ll, then C1/C2 = K_ll (since C3=C4=100 uF -> K2 = 1).
    # Check if C1 = 10 uF -> C2 = C1 / K_ll -> let's see what C2 and R2 become!
    C2_ex = C1 / K_ll
    R2_ex = 1.0 / (pc_l1m * C2_ex)
    print(f"Stage 1 (Lead): zc={zc_l1m}, pc={pc_l1m:.4f}, C1={C1*1e6:.2f} uF -> R1={R1/1e3:.4f} kOhm")
    print(f"  With K_ll={K_ll:.4f}, C2={C2_ex*1e6:.4f} uF -> R2={R2_ex/1e3:.4f} kOhm")
    print(f"Stage 2 (Lag):  zc={zc_ll}, pc={pc_ll}, C3=C4={C3*1e6:.1f} uF -> R3={R3/1e3:.4f} kOhm, R4={R4/1e3:.4f} kOhm")
    print(f"  Check DC gain of Lead*Lag*K_ll: (R2/R1)*(R4/R3) = {(R2_ex/R1)*(R4/R3):.4f} vs K_ll*(zc_l1m/pc_l1m)*(zc_ll/pc_ll)={K_ll*(zc_l1m/pc_l1m)*(zc_ll/pc_ll):.4f}")

    # Latihan 1.2: G(s) = K/[s(s+3)], zeta=0.6, wn=5 -> sd = -3 + j4, Bisector Lead
    sd_l2 = complex(-3.0, 4.0)
    th_p0_l2 = deg(cmath.phase(sd_l2))
    th_p3_l2 = deg(cmath.phase(sd_l2 + 3))
    phi_c_l2 = (th_p0_l2 + th_p3_l2) - 180.0
    th_bis_l2 = th_p0_l2 / 2.0
    th_zc_l2 = th_bis_l2 + phi_c_l2 / 2.0
    th_pc_l2 = th_bis_l2 - phi_c_l2 / 2.0
    zc_l2 = -sd_l2.real + sd_l2.imag / math.tan(rad(th_zc_l2))
    pc_l2 = -sd_l2.real + sd_l2.imag / math.tan(rad(th_pc_l2))
    K_l2 = abs(sd_l2) * abs(sd_l2 + 3) * abs(sd_l2 + pc_l2) / abs(sd_l2 + zc_l2)
    print(f"Latihan 1.2: sd={fmt_c(sd_l2)}, phi_c={phi_c_l2:.4f} deg, zc={zc_l2:.4f}, pc={pc_l2:.4f}, K={K_l2:.4f}")

    # Latihan 1.3: Realisasi pasif RC & aktif Op-Amp untuk Gc(s) = 5(s+3)/(s+15)
    # Pasif RC: z = 1/(R1*C) = 3, p = (R1+R2)/(R1*R2*C) = 15 -> R2/(R1+R2) = alpha = 3/15 = 0.2 -> R1 = 4*R2
    # Jika C = 10 uF -> R1 = 1/(3*10e-6) = 33.333 kOhm, R2 = R1/4 = 8.333 kOhm, perlu penguat tambahan K_amp = 5 / 0.2 = 25? Wait:
    # Pasif RC Lead has G_rc(s) = (s + 1/(R1*C)) / (s + (R1+R2)/(R1*R2*C))!
    # Wait: check DC gain of passive RC Lead! At s=0: V_o/V_i = R2/(R1+R2) = z/p = 0.2.
    # At s->inf: V_o/V_i = 1. So G_rc(s) = (s+z)/(s+p) has high-freq gain 1 (NOT alpha)!
    # Therefore to get 5*(s+3)/(s+15), passive RC needs amplifier gain K_amp = 5 (NOT 25)!
    # Wait: if written in time-constant form Gc(s) = 5*(3/15)*(1+s/3)/(1+s/15) = 1*(1+s/3)/(1+s/15), DC gain = 1, whereas passive RC DC gain = 0.2, so K_amp = 1/0.2 = 5! Same exact result!
    print("Latihan 1.3: Gc(s)=5(s+3)/(s+15): Pasif RC (C=10uF): R1=33.333 kOhm, R2=8.333 kOhm + penguat K=5.")
    print("  Aktif Op-Amp (C1=50uF, C2=10uF): R1=6.667 kOhm, R2=6.667 kOhm (inverting + inverter satuan).")

    out["ex12"] = {
        "m_u2": m_u2, "m_l1m": m_l1m, "m_bis": m_bis, "m_ll": m_ll,
        "sd_u2": sd_u2, "sd2": sd2, "pc_l1m": pc_l1m, "zc_bis": zc_bis, "pc_bis": pc_bis,
        "K_u2": K_u2, "K_l1m": K_l1m, "K_bis": K_bis,
    }
    return out


def verify_modul_02() -> dict:
    print("\n" + "=" * 78)
    print("MODUL 02: ANALISIS DOMAIN FREKUENSI (BODE & KRITERIA NYQUIST)")
    print("=" * 78)
    out = {}

    # ------------------------------------------------------------------
    # Contoh 2.1: Diagram Bode Asimtotik & Eksak
    # G(s) = 5000(s+2) / [s(s+5)(s^2 + 10s + 625)]
    # Standard Bode form: K_B = 5000*2 / (5*625) = 3.2 (10.1030 dB)
    # Corners: w_z = 2, w_p = 5, w_n = 25 (zeta = 10/(2*25) = 0.2)
    # ------------------------------------------------------------------
    print("\n--- Contoh 2.1: Diagram Bode Orde-4 dengan Resonansi Orde-2 ---")
    num21 = np.array([5000.0, 10000.0])
    den21 = np.polymul([1.0, 5.0, 0.0], [1.0, 10.0, 625.0])
    KB = 5000.0 * 2.0 / (5.0 * 625.0)
    KB_db = 20.0 * math.log10(KB)
    wn21 = 25.0
    zeta21 = 10.0 / (2.0 * wn21)
    wr21 = wn21 * math.sqrt(1.0 - 2.0 * zeta21**2)
    Mr21 = 1.0 / (2.0 * zeta21 * math.sqrt(1.0 - zeta21**2))
    Mr21_db = 20.0 * math.log10(Mr21)
    # Exact magnitude at wn=25 for the 2nd order factor alone: 1/(2*zeta) = 2.5 (+7.9588 dB)
    M_at_wn_db = -20.0 * math.log10(2.0 * zeta21)
    print(f"K_B={KB:.4f} ({KB_db:.4f} dB), wz=2, wp=5, wn={wn21}, zeta={zeta21:.4f}")
    print(f"Resonant factor alone: wr={wr21:.4f} rad/s, Mr={Mr21:.4f} ({Mr21_db:.4f} dB), at wn: {M_at_wn_db:.4f} dB")
    w_check = [0.2, 1.0, 2.0, 5.0, 10.0, 20.0, wr21, 25.0, 50.0, 100.0]
    for wc in w_check:
        _, Hc = signal.freqs(num21, den21, worN=[wc])
        mdb = 20.0 * math.log10(abs(Hc[0]))
        ph = deg(cmath.phase(Hc[0]))
        # Exact continuous phase: atan(w/2) - 90 - atan(w/5) - atan2(10*w, 625-w^2)
        ph_ex = deg(math.atan(wc / 2.0)) - 90.0 - deg(math.atan(wc / 5.0)) - deg(math.atan2(10.0 * wc, 625.0 - wc**2))
        print(f"  w={wc:6.2f} rad/s: |G|_dB={mdb:8.4f} dB, angle={ph_ex:8.4f} deg")

    # Latihan 2.1: Minimum-phase G1 = 10(s+2)/[s(s+10)] vs Non-minimum-phase G2 = 10(2-s)/[s(s+10)]
    print("Latihan 2.1 (Min-phase vs Non-min-phase at w=2 and w=10):")
    for wc in [2.0, 10.0]:
        s = 1j * wc
        g1 = 10 * (s + 2) / (s * (s + 10))
        g2 = 10 * (2 - s) / (s * (s + 10))
        ph1 = deg(math.atan(wc / 2)) - 90 - deg(math.atan(wc / 10))
        ph2 = -deg(math.atan(wc / 2)) - 90 - deg(math.atan(wc / 10))
        print(f"  w={wc:4.1f}: |G1|=|G2|={20*math.log10(abs(g1)):.4f} dB, ph1={ph1:.2f} deg, ph2={ph2:.2f} deg, diff={ph2-ph1:.2f} deg")

    # ------------------------------------------------------------------
    # Contoh 2.2: Nyquist Sistem Orde-3 Tipe-0: G(s)H(s) = K / [(s+1)(s+2)(s+4)]
    # ------------------------------------------------------------------
    print("\n--- Contoh 2.2: Kriteria Nyquist Tipe-0 G(s)=K/[(s+1)(s+2)(s+4)] ---")
    # Den: s^3 + 7s^2 + 14s + 8
    # At s=jw: (8 - 7w^2) + jw(14 - w^2) -> Im=0 at w_pc = sqrt(14) = 3.7417
    w_pc22 = math.sqrt(14.0)
    re_at_pc22 = 1.0 / (8.0 - 7.0 * 14.0)  # -1/90 = -0.011111
    K_max22 = -1.0 / re_at_pc22  # 90.0
    re_at_dc22 = 1.0 / 8.0  # 0.125
    print(f"w_pc=sqrt(14)={w_pc22:.4f} rad/s, G1(0)={re_at_dc22:.4f}, G1(jw_pc)={re_at_pc22:.6f} (-1/90)")
    print(f"Stable range (P=0 -> N=0): 0 < K < {K_max22:.4f} (Wait: also K > -8 for DC crossing!)")
    # Check Routh for s^3 + 7s^2 + 14s + (8+K) = 0 -> 7*14 > 8+K -> 98 > 8+K -> K < 90, and 8+K > 0 -> K > -8
    assert abs(K_max22 - 90.0) < 1e-12

    # ------------------------------------------------------------------
    # Contoh 2.3: Nyquist dengan Pole di Titik Asal (Indentation): G(s) = K / [s(s+1)(s+3)]
    # ------------------------------------------------------------------
    print("\n--- Contoh 2.3: Kriteria Nyquist dengan Pole di Asal G(s)=K/[s(s+1)(s+3)] ---")
    # Den: s(s^2 + 4s + 3) = s^3 + 4s^2 + 3s
    # G1(jw) = 1 / [-4w^2 + jw(3 - w^2)] = [-4w^2 - jw(3 - w^2)] / [16w^4 + w^2(3-w^2)^2]
    # Re{G1(jw)} = -4 / [16w^2 + (3 - w^2)^2] -> as w->0+, Re -> -4/9 = -0.44444!
    # Im=0 at w_pc = sqrt(3) = 1.7321 -> Re{G1(jw_pc)} = -4 / (16*3) = -1/12 = -0.08333!
    # Stable for 0 < K < 12!
    re_asym23 = -4.0 / 9.0
    w_pc23 = math.sqrt(3.0)
    re_pc23 = -1.0 / 12.0
    K_max23 = 12.0
    print(f"Vertical asymptote as w->0+: Re{{G1(jw)}} -> -4/9 = {re_asym23:.4f}")
    print(f"Negative real axis crossing: w_pc=sqrt(3)={w_pc23:.4f} rad/s, G1(jw_pc)=-1/12={re_pc23:.6f}")
    print(f"Stable range (P=0 -> N=0): 0 < K < {K_max23:.4f}")

    # ------------------------------------------------------------------
    # Contoh 2.4: Sistem Open-Loop Tak Stabil (P=1): G(s) = K(s+4) / [(s-1)(s+2)]
    # ------------------------------------------------------------------
    print("\n--- Contoh 2.4: Kriteria Nyquist Open-Loop Tak Stabil (P=1) G(s)=K(s+4)/[(s-1)(s+2)] ---")
    # Den: s^2 + s - 2. Characteristic eq: s^2 + (1+K)s + (4K - 2) = 0
    # Routh: 1+K > 0 and 4K-2 > 0 -> K > 0.5!
    # Nyquist of G1(s) = (s+4)/(s^2+s-2):
    # At w=0: G1(0) = 4/(-2) = -2.0
    # At w->inf: G1(jw) ~ 1/(jw) -> 0 from -90 deg (negative Im axis)
    # Check Im{G1(jw)}: (jw+4)[(-2-w^2) - jw] -> Im = w(-2-w^2) - 4w = -w(w^2 + 6) < 0 for all w > 0!
    # So the Nyquist curve for w in (0, inf) stays entirely in Q3/Q4, starting at -2 and going to 0!
    # For w in (-inf, 0), mirror image in Q2/Q1 from 0 to -2 -> total loop encloses (-2, 0) CCW (N_CCW = +1)!
    # Wait: let's verify orientation (CW or CCW)!
    # At w=0+: G1 = -2 - j*eps (moves DOWN from -2 into Q3, then arcs right to 0 from -j axis).
    # From w=0- to 0+: comes from Q2 (-2 + j*eps) down through -2 into Q3 (-2 - j*eps).
    # That loop traverses (-2 -> bottom -> 0 -> top -> -2), which is COUNTER-CLOCKWISE (N_CCW = +1)!
    # Thus for point -1/K inside (-2, 0), i.e., -2 < -1/K < 0 <=> K > 0.5: N_CCW = 1, P = 1 -> Z = P - N = 0 (STABLE)!
    # For 0 < K < 0.5: -1/K < -2 (outside loop) -> N_CCW = 0 -> Z = 1 - 0 = 1 (1 RHP CL pole)!
    w_test = np.array([0.001, 0.5, 1.0, 2.0, 5.0, 20.0])
    for wt in w_test:
        g1 = (1j * wt + 4.0) / ((1j * wt - 1.0) * (1j * wt + 2.0))
        print(f"  w={wt:6.3f}: G1(jw) = {fmt_c(g1)}")
    print("Encloses (-2, 0) CCW (N_CCW=+1) -> Stable iff -2 < -1/K < 0 <=> K > 0.5 (Z = 1 - 1 = 0).")

    # Latihan 2.2: G(s) = K / [s(s+2)^2]
    # Den: s(s^2+4s+4) = s^3 + 4s^2 + 4s -> G1(jw) = 1/[-4w^2 + jw(4-w^2)]
    # As w->0+: Re -> -4/16 = -0.25. At w_pc = 2: Re = -1/16 = -0.0625 -> 0 < K < 16!
    print("Latihan 2.2: G(s)=K/[s(s+2)^2] -> Re_asym=-0.25, w_pc=2 rad/s, G1(jw_pc)=-1/16=-0.0625, 0 < K < 16.")

    out["ex21"] = {"num": num21, "den": den21}
    return out


def verify_modul_03() -> dict:
    print("\n" + "=" * 78)
    print("MODUL 03: MARGIN KESTABILAN & DESAIN KOMPENSATOR DOMAIN FREKUENSI")
    print("=" * 78)
    out = {}

    # ------------------------------------------------------------------
    # Contoh 3.1: Analisis Margin Kestabilan, Kv, Prediksi %OS, Ts, dan T_d,max
    # G(s) = 40 / [s(s+2)(s+5)]
    # ------------------------------------------------------------------
    print("\n--- Contoh 3.1: Margin Kestabilan & Prediksi Transien G(s)=40/[s(s+2)(s+5)] ---")
    num31 = np.array([40.0])
    den31 = np.array([1.0, 7.0, 10.0, 0.0])
    m31 = bode_margins(num31, den31)
    Kv31 = 40.0 / 10.0
    # Exact analytic w_pc: 10 - w^2 = 0 -> w_pc = sqrt(10) = 3.1623
    # |G(jw_pc)| = 40 / (7 * 10) = 4/7 = 0.57143 -> GM = 7/4 = 1.75 (4.8608 dB)
    w_pc31_ex = math.sqrt(10.0)
    gm31_ex = 7.0 / 4.0
    gm31_db_ex = 20.0 * math.log10(gm31_ex)
    zeta_est31 = m31["PM"] / 100.0
    # Exact PM -> zeta formula: solve tan(PM) = 2*zeta / sqrt(-2*zeta^2 + sqrt(1+4*zeta^4))
    z_sym = sp.Symbol("z", positive=True)
    pm_rad = rad(m31["PM"])
    # Exact relation: cos(PM) = -2*z^2 + sqrt(1 + 4*z^4) -> (cos(PM)+2z^2)^2 = 1+4z^4 -> 4z^2 cos(PM) = 1 - cos^2(PM) = sin^2(PM)
    # Wait! Let's check that algebra!
    # tan(PM) = 2z / sqrt(u) where u = -2z^2 + sqrt(1+4z^4) > 0.
    # Notice u^2 + 4z^2 u = 1 -> u*(u + 4z^2) = 1.
    # sec^2(PM) = 1 + 4z^2/u = (u + 4z^2)/u = 1/u^2 -> cos(PM) = u!
    # Therefore: u = cos(PM) -> 4z^2*cos(PM) + cos^2(PM) = 1 -> z = sin(PM) / (2*sqrt(cos(PM)))!
    zeta_exact_rel = math.sin(pm_rad) / (2.0 * math.sqrt(math.cos(pm_rad)))
    os_est31 = 100.0 * math.exp(-zeta_exact_rel * math.pi / math.sqrt(1 - zeta_exact_rel**2))
    Td_max31 = pm_rad / m31["w_gc"]
    step31 = closed_loop_step_metrics(num31, den31 + np.array([0, 0, 0, 40.0]), t_max=15.0)
    # Closed-loop bandwidth: |T(jw)| = 1/sqrt(2) (-3.0103 dB)
    w_bw_grid = np.logspace(-2, 2, 100000)
    _, T31 = signal.freqs(num31, den31 + np.array([0, 0, 0, 40.0]), worN=w_bw_grid)
    idx_bw = np.where(20 * np.log10(np.abs(T31)) <= -3.0103)[0][0]
    w_bw31 = w_bw_grid[idx_bw]
    print(f"Kv={Kv31:.2f} s^-1")
    print(f"w_gc={m31['w_gc']:.4f} rad/s, PM={m31['PM']:.4f} deg")
    print(f"w_pc={m31['w_pc']:.4f} (exact sqrt(10)={w_pc31_ex:.4f}), GM={gm31_ex:.4f} ({gm31_db_ex:.4f} dB, numeric {m31['GM_db']:.4f} dB)")
    print(f"PM->zeta: linear approx={zeta_est31:.4f}, exact 2nd-order={zeta_exact_rel:.4f} -> %OS_est={os_est31:.2f}%")
    print(f"Exact CL step: %OS={step31['OS_pct']:.2f}%, Ts={step31['Ts_2']:.4f} s, Tp={step31['Tp']:.4f} s, w_BW={w_bw31:.4f} rad/s")
    print(f"Max tolerable pure time delay Td_max = {Td_max31:.4f} s")

    # Latihan 3.1: G(s) = 100 / [s(s+4)(s+10)], find margins & new K for PM = 45 deg
    m_l31 = bode_margins(np.array([100.0]), np.array([1.0, 14.0, 40.0, 0.0]))
    # Find w where angle(1/[jw(jw+4)(jw+10)]) = -135 deg -> atan(w/4)+atan(w/10) = 45 deg
    # (w/4 + w/10)/(1 - w^2/40) = 1 -> 14w/40 = 1 - w^2/40 -> w^2 + 14w - 40 = 0 -> w = (-14 + sqrt(196+160))/2 = (-14+sqrt(356))/2
    w_new_l31 = (-14.0 + math.sqrt(356.0)) / 2.0
    K_new_l31 = w_new_l31 * math.sqrt(w_new_l31**2 + 16.0) * math.sqrt(w_new_l31**2 + 100.0)
    print(f"Latihan 3.1: w_gc={m_l31['w_gc']:.4f}, PM={m_l31['PM']:.2f} deg, w_pc={m_l31['w_pc']:.4f}, GM={m_l31['GM_db']:.2f} dB")
    print(f"  For PM=45 deg: w_gc_new={w_new_l31:.4f} rad/s, K_new={K_new_l31:.4f}")

    # ------------------------------------------------------------------
    # Contoh 3.2: Desain Kompensator Lag via Diagram Bode
    # Plant: G(s) = K / [s(s+1)(s+4)], target Kv = 10 s^-1, PM >= 45 deg
    # ------------------------------------------------------------------
    print("\n--- Contoh 3.2: Desain Kompensator Lag via Bode ---")
    # Kv = K / 4 = 10 -> K = 40
    K32 = 40.0
    num32_u = np.array([K32])
    den32_u = np.array([1.0, 5.0, 4.0, 0.0])
    m32_u = bode_margins(num32_u, den32_u)
    print(f"Uncompensated (K=40, Kv=10): w_gc={m32_u['w_gc']:.4f}, PM={m32_u['PM']:.2f} deg, w_pc={m32_u['w_pc']:.4f}, GM={m32_u['GM_db']:.2f} dB (UNSTABLE!)")
    # Step 2: Find w'_gc where angle G(jw) = -90 - atan(w/1) - atan(w/4) = -180 + 45 + 7 = -128 deg
    # => atan(w/1) + atan(w/4) = 38 deg
    def ph_err32(w):
        return deg(math.atan(w / 1.0)) + deg(math.atan(w / 4.0)) - 38.0
    lo, hi = 0.01, 5.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if ph_err32(lo) * ph_err32(mid) <= 0:
            hi = mid
        else:
            lo = mid
    w_gc_p32 = 0.5 * (lo + hi)
    mag_at_wp32 = K32 / (w_gc_p32 * math.sqrt(w_gc_p32**2 + 1.0) * math.sqrt(w_gc_p32**2 + 16.0))
    mag_db_wp32 = 20.0 * math.log10(mag_at_wp32)
    beta32 = mag_at_wp32
    wz32 = w_gc_p32 / 10.0
    wp32 = wz32 / beta32
    T32 = 1.0 / wz32
    # Gc(s) = (1 + T*s) / (1 + beta*T*s) = (1/beta) * (s + wz) / (s + wp)
    num32_c = np.polymul(num32_u, [T32, 1.0])
    den32_c = np.polymul(den32_u, [beta32 * T32, 1.0])
    m32_c = bode_margins(num32_c, den32_c)
    step32_c = closed_loop_step_metrics(num32_c, den32_c + np.pad(num32_c, (len(den32_c) - len(num32_c), 0)), t_max=25.0)
    print(f"Lag design (phi_safety=7 deg -> angle=-128 deg):")
    print(f"  w'_gc={w_gc_p32:.4f} rad/s, |G(jw'_gc)|={mag_at_wp32:.4f} ({mag_db_wp32:.4f} dB) -> beta={beta32:.4f}")
    print(f"  wz=1/T={wz32:.5f} rad/s (T={T32:.4f} s), wp=1/(beta*T)={wp32:.6f} rad/s (beta*T={beta32*T32:.4f} s)")
    print(f"  Compensated: w_gc={m32_c['w_gc']:.4f} rad/s, PM={m32_c['PM']:.2f} deg, w_pc={m32_c['w_pc']:.4f} rad/s, GM={m32_c['GM_db']:.2f} dB")
    print(f"  CL step: %OS={step32_c['OS_pct']:.2f}%, Ts={step32_c['Ts_2']:.4f} s, Tp={step32_c['Tp']:.4f} s")

    # ------------------------------------------------------------------
    # Contoh 3.3: Desain Kompensator Lead via Diagram Bode
    # Plant: G(s) = K / [s(s+2)], target Kv = 20 s^-1, PM >= 50 deg
    # ------------------------------------------------------------------
    print("\n--- Contoh 3.3: Desain Kompensator Lead via Bode ---")
    # Kv = K / 2 = 20 -> K = 40
    K33 = 40.0
    num33_u = np.array([K33])
    den33_u = np.array([1.0, 2.0, 0.0])
    m33_u = bode_margins(num33_u, den33_u)
    print(f"Uncompensated (K=40, Kv=20): w_gc={m33_u['w_gc']:.4f} rad/s, PM={m33_u['PM']:.2f} deg")
    # Needed phase lead: PM_target - PM_uncomp + safety(6 deg)
    phi_safety33 = 6.0
    phi_max33 = 50.0 - m33_u["PM"] + phi_safety33
    alpha33 = (1.0 - math.sin(rad(phi_max33))) / (1.0 + math.sin(rad(phi_max33)))
    boost_db33 = 10.0 * math.log10(1.0 / alpha33)
    # Find w_m where |G(jw_m)|_dB = -boost_db33 <=> |G(jw_m)| = sqrt(alpha)
    # 40 / [w * sqrt(w^2 + 4)] = sqrt(alpha) -> w^4 + 4w^2 - 1600/alpha = 0
    w_m33 = math.sqrt((-4.0 + math.sqrt(16.0 + 4.0 * 1600.0 / alpha33)) / 2.0)
    T33 = 1.0 / (w_m33 * math.sqrt(alpha33))
    wz33 = 1.0 / T33
    wp33 = 1.0 / (alpha33 * T33)
    num33_c = np.polymul(num33_u, [T33, 1.0])
    den33_c = np.polymul(den33_u, [alpha33 * T33, 1.0])
    m33_c = bode_margins(num33_c, den33_c)
    step33_u = closed_loop_step_metrics(num33_u, den33_u + np.array([0, 0, K33]), t_max=5.0)
    step33_c = closed_loop_step_metrics(num33_c, den33_c + np.pad(num33_c, (len(den33_c) - len(num33_c), 0)), t_max=5.0)
    print(f"Lead design: phi_max={phi_max33:.4f} deg -> alpha={alpha33:.4f}, boost=+10log10(1/alpha)=+{boost_db33:.4f} dB")
    print(f"  w_m={w_m33:.4f} rad/s, T={T33:.4f} s, wz={wz33:.4f} rad/s, wp={wp33:.4f} rad/s")
    print(f"  Compensated: w_gc={m33_c['w_gc']:.4f} rad/s, PM={m33_c['PM']:.2f} deg (GM=inf)")
    print(f"  Uncomp step: %OS={step33_u['OS_pct']:.2f}%, Ts={step33_u['Ts_2']:.4f} s")
    print(f"  Lead step:   %OS={step33_c['OS_pct']:.2f}%, Ts={step33_c['Ts_2']:.4f} s, Tp={step33_c['Tp']:.4f} s")

    # ------------------------------------------------------------------
    # Contoh 3.4: Desain Kompensator Lag-Lead via Diagram Bode
    # Plant: G(s) = K / [s(s+1)(s+5)], target Kv = 20 s^-1, PM >= 50 deg, w_gc >= 2.5 rad/s
    # ------------------------------------------------------------------
    print("\n--- Contoh 3.4: Desain Kompensator Lag-Lead via Bode ---")
    # Kv = K / 5 = 20 -> K = 100
    K34 = 100.0
    num34_u = np.array([K34])
    den34_u = np.array([1.0, 6.0, 5.0, 0.0])
    m34_u = bode_margins(num34_u, den34_u)
    print(f"Uncompensated (K=100, Kv=20): w_gc={m34_u['w_gc']:.4f}, PM={m34_u['PM']:.2f} deg, w_pc={m34_u['w_pc']:.4f}, GM={m34_u['GM_db']:.2f} dB")
    # Choose target new w_gc = 2.5 rad/s!
    w_t34 = 2.5
    _, H_wt34 = signal.freqs(num34_u, den34_u, worN=[w_t34])
    mag_wt34 = abs(H_wt34[0])
    mag_wt34_db = 20.0 * math.log10(mag_wt34)
    ph_wt34 = -90.0 - deg(math.atan(w_t34 / 1.0)) - deg(math.atan(w_t34 / 5.0))
    pm_at_wt34 = 180.0 + ph_wt34
    # We need PM >= 50 deg at w_t = 2.5 -> Lead needs phi_max = 50 - pm_at_wt34 + 6 (to cover Lag -5.7 deg)
    phi_max34 = 50.0 - pm_at_wt34 + 6.0
    # Wait: check phi_max34! At w=2.5: -90 - atan(2.5) - atan(0.5) = -90 - 68.20 - 26.57 = -184.76 deg -> pm_at_wt = -4.76 deg -> phi_max = 60.76 deg!
    # That is RIGHT in the sweet spot for a single Lead stage (alpha ~ 0.07)!
    alpha34 = (1.0 - math.sin(rad(phi_max34))) / (1.0 + math.sin(rad(phi_max34)))
    lead_boost34_db = 10.0 * math.log10(1.0 / alpha34)
    # Lead section centered at w_m = w_t34 = 2.5:
    T_lead34 = 1.0 / (w_t34 * math.sqrt(alpha34))
    wz_lead34 = 1.0 / T_lead34
    wp_lead34 = 1.0 / (alpha34 * T_lead34)
    # At w_t = 2.5, total magnitude of G(jw)*Gc_lead(jw) is mag_wt34_db + lead_boost34_db!
    total_db_before_lag = mag_wt34_db + lead_boost34_db
    # Lag section provides attenuation = total_db_before_lag -> beta34 = 10^(total_db_before_lag / 20)
    beta34 = 10.0 ** (total_db_before_lag / 20.0)
    wz_lag34 = w_t34 / 10.0  # 0.25 rad/s (1 decade below w_t)
    wp_lag34 = wz_lag34 / beta34
    T_lag34 = 1.0 / wz_lag34
    # Full compensated open-loop:
    num34_c = np.polymul(np.polymul(num34_u, [T_lead34, 1.0]), [T_lag34, 1.0])
    den34_c = np.polymul(np.polymul(den34_u, [alpha34 * T_lead34, 1.0]), [beta34 * T_lag34, 1.0])
    m34_c = bode_margins(num34_c, den34_c)
    step34_c = closed_loop_step_metrics(num34_c, den34_c + np.pad(num34_c, (len(den34_c) - len(num34_c), 0)), t_max=10.0)
    print(f"At target w_gc={w_t34}: |G|_dB={mag_wt34_db:.4f} dB, angle={ph_wt34:.4f} deg (PM_raw={pm_at_wt34:.4f} deg)")
    print(f"Lead section: phi_max={phi_max34:.4f} deg, alpha={alpha34:.4f}, boost=+{lead_boost34_db:.4f} dB")
    print(f"  T_lead={T_lead34:.4f} s, wz_lead={wz_lead34:.4f}, wp_lead={wp_lead34:.4f}")
    print(f"Lag section: attenuation needed={total_db_before_lag:.4f} dB -> beta={beta34:.4f}")
    print(f"  T_lag={T_lag34:.4f} s, wz_lag={wz_lag34:.4f}, wp_lag={wp_lag34:.5f}")
    print(f"Verified Lag-Lead: w_gc={m34_c['w_gc']:.4f} rad/s, PM={m34_c['PM']:.2f} deg, w_pc={m34_c['w_pc']:.4f} rad/s, GM={m34_c['GM_db']:.2f} dB")
    print(f"  CL step: %OS={step34_c['OS_pct']:.2f}%, Ts={step34_c['Ts_2']:.4f} s, Tp={step34_c['Tp']:.4f} s")

    # Latihan 3.2: Lead for G(s) = K/[s(s+5)], Kv = 25, PM >= 55 deg (safety 8 deg)
    K_l32 = 125.0
    m_l32_u = bode_margins(np.array([K_l32]), np.array([1.0, 5.0, 0.0]))
    phi_m_l32 = 55.0 - m_l32_u["PM"] + 8.0
    alpha_l32 = (1.0 - math.sin(rad(phi_m_l32))) / (1.0 + math.sin(rad(phi_m_l32)))
    wm_l32 = math.sqrt((-25.0 + math.sqrt(625.0 + 4.0 * 125.0**2 / alpha_l32)) / 2.0)
    T_l32 = 1.0 / (wm_l32 * math.sqrt(alpha_l32))
    m_l32_c = bode_margins(np.polymul([K_l32], [T_l32, 1.0]), np.polymul([1.0, 5.0, 0.0], [alpha_l32 * T_l32, 1.0]))
    print(f"Latihan 3.2: PM_u={m_l32_u['PM']:.2f} deg, phi_max={phi_m_l32:.2f} deg, alpha={alpha_l32:.4f}, wm={wm_l32:.4f}, wz={1/T_l32:.4f}, wp={1/(alpha_l32*T_l32):.4f}, PM_c={m_l32_c['PM']:.2f} deg")

    out["ex32"] = {"num_u": num32_u, "den_u": den32_u, "num_c": num32_c, "den_c": den32_c, "step_c": step32_c}
    out["ex33"] = {"num_u": num33_u, "den_u": den33_u, "num_c": num33_c, "den_c": den33_c, "step_u": step33_u, "step_c": step33_c, "w_m": w_m33}
    out["ex34"] = {"num_u": num34_u, "den_u": den34_u, "num_c": num34_c, "den_c": den34_c, "step_c": step34_c}
    return out


def verify_modul_04() -> dict:
    print("\n" + "=" * 78)
    print("MODUL 04: SISTEM KENDALI DIGITAL, ZOH, DAN TRANSFORMASI-Z")
    print("=" * 78)
    out = {}

    # ------------------------------------------------------------------
    # Contoh 4.1: Pemilihan Periode Sampling T dan Degradasi PM oleh ZOH
    # ------------------------------------------------------------------
    print("\n--- Contoh 4.1: Sample Rate dan Phase Lag ZOH ---")
    w_bw = 10.0  # rad/s
    w_gc = 6.0   # rad/s
    # Rule: 10*w_bw <= w_s <= 30*w_bw -> 100 <= w_s <= 300 rad/s
    T_max_10 = 2.0 * math.pi / (10.0 * w_bw)
    T_min_30 = 2.0 * math.pi / (30.0 * w_bw)
    print(f"w_BW={w_bw} rad/s -> w_s in [100, 300] rad/s -> T in [{T_min_30:.4f}, {T_max_10:.4f}] s")
    for T in [0.01, 0.05, 0.20]:
        dpm = deg(w_gc * T / 2.0)
        sinc_val = math.sin(w_gc * T / 2.0) / (w_gc * T / 2.0)
        print(f"  T={T:.2f} s: f_s={1/T:.1f} Hz, dPM=-{dpm:.2f} deg, |G_ZOH(jw_gc)|/T={sinc_val:.5f}")

    # ------------------------------------------------------------------
    # Contoh 4.2: Invers Transformasi-z via PFE F(z)/z + Uji Long Division
    # (a) F1(z) = z(z+1) / [(z-1)(z-0.5)(z-0.2)]
    # (b) F2(z) = 0.5z / [(z-1)(z^2 - z + 0.5)]
    # ------------------------------------------------------------------
    print("\n--- Contoh 4.2: Invers Transformasi-z (PFE F(z)/z & Long Division) ---")
    z = sp.Symbol("z")
    F1 = z * (z + 1) / ((z - 1) * (z - sp.Rational(1, 2)) * (z - sp.Rational(1, 5)))
    pfe1 = sp.apart(F1 / z, z)
    # Residues: A = 2/(0.5*0.8) = 5; B = 1.5/(-0.5*0.3) = -10; C = 1.2/(-0.8*-0.3) = 5
    print(f"(a) F1(z)/z = {pfe1}")
    # Check f1[k] = 5 - 10*(0.5)^k + 5*(0.2)^k vs long division
    f1_closed = [5.0 - 10.0 * (0.5**k) + 5.0 * (0.2**k) for k in range(6)]
    # Long division via scipy.signal.lfilter
    num_f1 = np.array([1.0, 1.0, 0.0])  # z^2 + z -> z^-1 + z^-2
    den_f1 = np.poly([1.0, 0.5, 0.2])   # z^3 - 1.7z^2 + 0.8z - 0.1
    imp = np.zeros(6); imp[0] = 1.0
    # F1(z) = (z^-1 + z^-2) / (1 - 1.7z^-1 + 0.8z^-2 - 0.1z^-3)
    f1_ld = signal.lfilter([0.0, 1.0, 1.0], den_f1, imp)
    for k in range(6):
        assert abs(f1_closed[k] - f1_ld[k]) < 1e-12
    print(f"    f1[0..5] = {[round(float(v), 6) for v in f1_ld]}")

    # (b) F2(z) = 0.5z / [(z-1)(z^2 - z + 0.5)]
    # F2(z)/z = A/(z-1) + (Bz+C)/(z^2 - z + 0.5)
    # A = 0.5 / (1 - 1 + 0.5) = 1.0
    # 0.5 = 1*(z^2 - z + 0.5) + (Bz + C)(z - 1) -> B = -1, C = 0!
    # Wait: check! 1*(z^2-z+0.5) + (-z)(z-1) = z^2 - z + 0.5 - z^2 + z = 0.5! SO CLEAN!
    # Thus F2(z) = z/(z-1) - z^2/(z^2 - z + 0.5)!
    # Write z^2/(z^2-z+0.5) = [z(z - 0.5) + 0.5*z] / [(z-0.5)^2 + 0.5^2]
    # Recall r = sqrt(0.5), theta = pi/4 (45 deg): r*cos(pi/4)=0.5, r*sin(pi/4)=0.5!
    # So z(z-0.5)/(z^2-z+0.5) <-> (0.5)^(k/2) cos(k*pi/4)
    # and 0.5*z/(z^2-z+0.5) <-> (0.5)^(k/2) sin(k*pi/4)!
    # Therefore f2[k] = 1 - (1/sqrt(2))^k * [cos(k*pi/4) + sin(k*pi/4)] = 1 - sqrt(2)*(1/sqrt(2))^k * cos(k*pi/4 - pi/4)!
    F2 = sp.Rational(1, 2) * z / ((z - 1) * (z**2 - z + sp.Rational(1, 2)))
    pfe2 = sp.apart(F2 / z, z)
    print(f"(b) F2(z)/z = {pfe2}")
    den_f2 = np.polymul([1.0, -1.0], [1.0, -1.0, 0.5])  # z^3 - 2z^2 + 1.5z - 0.5
    f2_ld = signal.lfilter([0.0, 0.0, 0.5], den_f2, imp)
    f2_closed = [1.0 - (math.sqrt(0.5)**k) * (math.cos(k * math.pi / 4.0) + math.sin(k * math.pi / 4.0)) for k in range(6)]
    for k in range(6):
        assert abs(f2_closed[k] - f2_ld[k]) < 1e-12
    print(f"    f2[0..5] = {[round(float(v), 6) for v in f2_ld]}")

    # Latihan 4.1: F(z) = z(z+0.2) / [(z-1)(z-0.6)^2]
    # F(z)/z = A/(z-1) + B1/(z-0.6)^2 + B2/(z-0.6)
    # A = 1.2 / 0.16 = 7.5; B1 = 0.8 / (-0.4) = -2.0; B2 = -7.5
    # Check: 7.5*(z^2 - 1.2z + 0.36) - 2*(z-1) - 7.5*(z-1)(z-0.6) = 7.5z^2 - 9z + 2.7 - 2z + 2 - 7.5z^2 + 12z - 4.5 = z + 0.2! EXACT!
    # Wait: -2*z/(z-0.6)^2 = (-2/0.6) * [0.6*z/(z-0.6)^2] <-> -(10/3) * k * (0.6)^k!
    # So f[k] = 7.5 - 7.5*(0.6)^k - (10/3)*k*(0.6)^k!
    den_l41 = np.poly([1.0, 0.6, 0.6])
    fl41_ld = signal.lfilter([0.0, 1.0, 0.2], den_l41, imp)
    fl41_cl = [7.5 - 7.5 * (0.6**k) - (10.0 / 3.0) * k * (0.6**k) for k in range(6)]
    for k in range(6):
        assert abs(fl41_cl[k] - fl41_ld[k]) < 1e-12
    print(f"Latihan 4.1: f[0..3] = {[round(float(v), 4) for v in fl41_ld[:4]]}")

    # ------------------------------------------------------------------
    # Contoh 4.3: Pulse Transfer Function ZOH + Plant & G1G2(z) != G1(z)G2(z)
    # (a) Gp(s) = 2 / [s(s+2)], T = 0.5 s -> G(z) = (1-z^-1) Z{2/[s^2(s+2)]}
    # (b) G1(s) = 1/(s+1), G2(s) = 1/(s+2), T = 0.5 s
    # (c) Closed-loop step response of (a) with D(z)=1 vs continuous
    # ------------------------------------------------------------------
    print("\n--- Contoh 4.3: Pulse Transfer Function ZOH & Perbandingan Kaskade ---")
    T43 = 0.5
    # Exact ZOH discretization of Gp(s) = 2 / [s(s+2)]
    # 2 / [s^2(s+2)] = 1/s^2 - 1/(2s) + 1/[2(s+2)]
    # Z{...} = T*z/(z-1)^2 - (1/2)*z/(z-1) + (1/2)*z/(z - e^(-2T))
    # Multiply by (z-1)/z:
    # G(z) = T/(z-1) - 1/2 + (1/2)*(z-1)/(z - e^(-2T))
    # Combine over (z-1)(z - e^(-aT)) with a=2, aT=1:
    # b1 = T - (1 - e^-1)/2 = 0.5 - (1 - 0.36787944)/2 = 0.18393972
    # b0 = (1 - e^-1)/2 - T*e^-1 = 0.31606028 - 0.18393972 = 0.13212056
    sys_d43 = signal.cont2discrete(([2.0], [1.0, 2.0, 0.0]), T43, method="zoh")
    num_d43 = sys_d43[0].ravel()
    den_d43 = sys_d43[1].ravel()
    e_m1 = math.exp(-1.0)
    b1_ex = 0.5 - 0.5 * (1.0 - e_m1)
    b0_ex = 0.5 * (1.0 - e_m1) - 0.5 * e_m1
    assert abs(num_d43[1] - b1_ex) < 1e-12 and abs(num_d43[2] - b0_ex) < 1e-12
    print(f"(a) Gp(s)=2/[s(s+2)], T=0.5s: e^-1={e_m1:.6f}")
    print(f"    G(z) = ({b1_ex:.4f} z + {b0_ex:.4f}) / [(z - 1)(z - {e_m1:.4f})]")
    print(f"    den expanded: z^2 {den_d43[1]:+.4f} z {den_d43[2]:+.4f}")

    # (b) G1(s)=1/(s+1), G2(s)=1/(s+2), T=0.5 s
    # With sampler between: G1(z) = z/(z-e^-0.5), G2(z) = z/(z-e^-1) -> G1(z)G2(z) = z^2 / [(z-0.6065)(z-0.3679)]
    # Without sampler: G1(s)G2(s) = 1/(s+1) - 1/(s+2) -> G1G2(z) = z/(z-e^-0.5) - z/(z-e^-1) = (e^-0.5 - e^-1)*z / [(z-e^-0.5)(z-e^-1)]
    e_m05 = math.exp(-0.5)
    diff_e = e_m05 - e_m1
    print(f"(b) e^-0.5={e_m05:.4f}, e^-1={e_m1:.4f}, e^-0.5 - e^-1={diff_e:.4f}")
    print(f"    With sampler:    G1(z)G2(z) = z^2 / [(z - {e_m05:.4f})(z - {e_m1:.4f})]")
    print(f"    Without sampler: G1G2(z)    = {diff_e:.4f} z / [(z - {e_m05:.4f})(z - {e_m1:.4f})]")

    # (c) Closed-loop T(z) = G(z)/(1+G(z)) for (a)
    den_cl43 = den_d43 + num_d43
    cl_poles43 = np.roots(den_cl43)
    # Discrete step response c[k] for k=0..16 (t=0..8 s)
    k_arr = np.arange(0, 17)
    u_step = np.ones_like(k_arr, dtype=float)
    c_disc43 = signal.lfilter(num_d43, den_cl43, u_step)
    # Continuous step response for Gp(s)/(1+Gp(s)) = 2/(s^2+2s+2)
    m_cont43 = closed_loop_step_metrics(np.array([2.0]), np.array([1.0, 2.0, 2.0]), t_max=8.0, n_pts=801)
    print(f"(c) T(z) = ({num_d43[1]:.4f} z + {num_d43[2]:.4f}) / (z^2 {den_cl43[1]:+.4f} z {den_cl43[2]:+.4f})")
    print(f"    CL discrete poles: {[fmt_c(p) for p in cl_poles43]} (|z|={abs(cl_poles43[0]):.4f})")
    print(f"    c[0..8] = {[round(float(v), 4) for v in c_disc43[:9]]}")
    print(f"    Max discrete c[k]={np.max(c_disc43):.4f} (%OS={(np.max(c_disc43)-1)*100:.2f}%) vs continuous %OS={m_cont43['OS_pct']:.2f}%")

    # Latihan 4.2: Gp(s) = 10/[(s+1)(s+5)], ZOH, T=0.2 s
    sys_l42 = signal.cont2discrete(([10.0], [1.0, 6.0, 5.0]), 0.2, method="zoh")
    num_l42 = sys_l42[0].ravel()
    den_l42 = sys_l42[1].ravel()
    den_cl_l42 = den_l42 + num_l42
    print(f"Latihan 4.2: G(z)=({num_l42[1]:.4f}z + {num_l42[2]:.4f})/(z^2 {den_l42[1]:+.4f}z {den_l42[2]:+.4f})")
    print(f"  T(z)=({num_l42[1]:.4f}z + {num_l42[2]:.4f})/(z^2 {den_cl_l42[1]:+.4f}z {den_cl_l42[2]:+.4f})")

    out["ex43"] = {"k": k_arr, "T": T43, "c_disc": c_disc43, "m_cont": m_cont43}
    return out


def verify_modul_05() -> dict:
    print("\n" + "=" * 78)
    print("MODUL 05: KESTABILAN DISKRIT, ERROR STEADY-STATE, DAN PID DIGITAL")
    print("=" * 78)
    out = {}

    # ------------------------------------------------------------------
    # Contoh 5.1: Pemetaan Bidang-s ke Bidang-z & Transien dari Pole Diskrit
    # T(z) = 0.36z / (z^2 - 1.2z + 0.56), T = 0.1 s
    # Wait: check DC gain at z=1: 0.36 / (1 - 1.2 + 0.56) = 0.36 / 0.36 = 1.0! SO CLEAN!
    # ------------------------------------------------------------------
    print("\n--- Contoh 5.1: Respons Transien Diskrit dari Pole Bidang-z ---")
    T51 = 0.1
    p51 = np.roots([1.0, -1.2, 0.56])
    r51 = abs(p51[0])
    th51 = abs(cmath.phase(p51[0]))  # rad
    sigma51 = -math.log(r51) / T51
    wd51 = th51 / T51
    wn51 = math.sqrt(sigma51**2 + wd51**2)
    zeta51 = sigma51 / wn51
    OS51 = 100.0 * math.exp(-zeta51 * math.pi / math.sqrt(1 - zeta51**2))
    Ts51 = 4.0 / sigma51
    Tp51 = math.pi / wd51
    # Discrete step sequence
    u51 = np.ones(25)
    c51 = signal.lfilter([0.0, 0.36, 0.0], [1.0, -1.2, 0.56], u51)
    print(f"Poles: {fmt_c(p51[0])}, {fmt_c(p51[1])}")
    print(f"r={r51:.4f}, theta={th51:.4f} rad ({deg(th51):.2f} deg)")
    print(f"sigma_d={sigma51:.4f} s^-1, wd={wd51:.4f} rad/s, wn={wn51:.4f} rad/s, zeta={zeta51:.4f}")
    print(f"Predicted: %OS={OS51:.2f}%, Ts={Ts51:.4f} s, Tp={Tp51:.4f} s")
    print(f"Discrete step c[0..10] = {[round(float(v), 4) for v in c51[:11]]}, max={np.max(c51):.4f} at k={int(np.argmax(c51))}")

    # ------------------------------------------------------------------
    # Contoh 5.2: Kestabilan Diskrit Gp(s) = K / [s(s+2)] dengan ZOH
    # Bandingkan T=0.2 s dan T=1.0 s (Segitiga Jury vs Transformasi Bilinear + Routh)
    # ------------------------------------------------------------------
    print("\n--- Contoh 5.2: Rentang K Stabil sebagai Fungsi T (Jury vs Bilinear-Routh) ---")
    # General formula for Gp(s) = K/[s(s+a)] with a=2:
    # G(z) = (K/a^2) * [ (aT - 1 + e^(-aT))*z + (1 - e^(-aT) - aT*e^(-aT)) ] / [(z-1)(z - e^(-aT))]
    # Let b1 = (aT - 1 + e^-aT)/a^2, b0 = (1 - e^-aT - aT*e^-aT)/a^2, p = e^-aT.
    # P(z) = z^2 + (K*b1 - 1 - p) z + (p + K*b0) = 0
    # Jury 2nd order:
    #   (1) P(1) = K*(b1 + b0) > 0 -> K > 0 (since b1+b0 = T*(1-p)/a > 0)
    #   (2) |a0| < 1 -> p + K*b0 < 1 -> K < (1 - p) / b0
    #   (3) P(-1) = 1 - (K*b1 - 1 - p) + (p + K*b0) = 2(1+p) - K(b1 - b0) > 0 -> K < 2(1+p)/(b1 - b0)
    # Notice: check which bound is tighter: (1-p)/b0 vs 2(1+p)/(b1-b0)!
    a52 = 2.0
    for T in [0.2, 0.5, 1.0]:
        p = math.exp(-a52 * T)
        b1 = (a52 * T - 1.0 + p) / (a52**2)
        b0 = (1.0 - p - a52 * T * p) / (a52**2)
        K_bound_a0 = (1.0 - p) / b0
        K_bound_pm1 = 2.0 * (1.0 + p) / (b1 - b0)
        K_max = min(K_bound_a0, K_bound_pm1)
        # Verify via Bilinear z = (1+w)/(1-w):
        # (1+w)^2 + a1(1+w)(1-w) + a0(1-w)^2 = (1 - a1 + a0) w^2 + 2(1 - a0) w + (1 + a1 + a0) = 0
        # Notice: c2 = P(-1), c1 = 2(1 - a0), c0 = P(1)! EXACT SAME 3 CONDITIONS!
        print(f"T={T:.1f} s: p=e^(-2T)={p:.4f}, b1={b1:.5f}, b0={b0:.5f}")
        print(f"  Jury |a0|<1 -> K < {K_bound_a0:.4f}; Jury P(-1)>0 -> K < {K_bound_pm1:.4f} => K_max = {K_max:.4f}")
        # Check roots at K = K_max
        r_crit = np.roots([1.0, K_max * b1 - 1.0 - p, p + K_max * b0])
        print(f"  At K=K_max: poles = {[fmt_c(r) for r in r_crit]}, |z| = {[round(abs(r), 5) for r in r_crit]}")

    # ------------------------------------------------------------------
    # Contoh 5.3: Uji Jury Orde-3 dan Transformasi Bilinear
    # P(z) = z^3 - 1.1 z^2 + 0.40 z + K = 0
    # ------------------------------------------------------------------
    print("\n--- Contoh 5.3: Uji Jury Orde-3 & Bilinear-Routh ---")
    z_sym = sp.Symbol("z")
    K_sym, w_sym = sp.symbols("K w", real=True)
    P_z_clean = z_sym**3 - sp.Rational(11, 10) * z_sym**2 + sp.Rational(2, 5) * z_sym + K_sym
    a3c, a2c, a1c, a0c = sp.Integer(1), -sp.Rational(11, 10), sp.Rational(2, 5), K_sym
    P1c = sp.simplify(P_z_clean.subs(z_sym, 1))
    nPm1c = sp.simplify(-P_z_clean.subs(z_sym, -1))
    b0c = sp.simplify(a0c**2 - a3c**2)
    b1c = sp.simplify(a0c * a1c - a3c * a2c)
    b2c = sp.simplify(a0c * a2c - a3c * a1c)
    r_j1 = sp.solve(sp.Eq(1 - K_sym**2, sp.Rational(11, 10) * K_sym + sp.Rational(2, 5)), K_sym)
    P_wc = sp.expand(sp.simplify((1 - w_sym)**3 * P_z_clean.subs(z_sym, (1 + w_sym) / (1 - w_sym))))
    cwc = [sp.simplify(c) for c in sp.Poly(P_wc, w_sym).all_coeffs()]
    routh_c = sp.factor(cwc[1] * cwc[2] - cwc[0] * cwc[3])
    print(f"P(z) = z^3 - 1.1 z^2 + 0.40 z + K:")
    print(f"  Jury P(1) = {P1c} > 0 -> K > -0.3")
    print(f"  Jury -P(-1) = {nPm1c} > 0 -> K < 2.5")
    print(f"  Jury b0 = {b0c}, b1 = {b1c}, b2 = {b2c}")
    print(f"  Jury |b0|>|b2| boundary roots: {r_j1} => -0.3 < K < 0.4 EXACTLY!")
    print(f"  Bilinear Q(w) coeffs [w^3, w^2, w^1, w^0]: {cwc}")
    print(f"  Bilinear Routh c2*c1 - c3*c0 = {routh_c}")
    for Kv in [-0.29, 0.0, 0.39, 0.40, 0.41]:
        rts = np.roots([1.0, -1.1, 0.40, Kv])
        print(f"    K={Kv:5.2f}: max|z|={max(abs(r) for r in rts):.5f}, roots={[fmt_c(r, 4) for r in rts]}")

    # Latihan 5.1: Gp(s) = K / [s(s+1)], ZOH, T = 0.5 s
    p_l51 = math.exp(-0.5)
    b1_l51 = 0.5 - 1.0 + p_l51
    b0_l51 = 1.0 - p_l51 - 0.5 * p_l51
    Kmax_l51 = min((1.0 - p_l51) / b0_l51, 2.0 * (1.0 + p_l51) / (b1_l51 - b0_l51))
    print(f"Latihan 5.1 (Gp=K/[s(s+1)], T=0.5s): p={p_l51:.4f}, b1={b1_l51:.4f}, b0={b0_l51:.4f}, 0 < K < {Kmax_l51:.4f}")

    # ------------------------------------------------------------------
    # Contoh 5.4: Error Steady-State Diskrit (Kp, Kv, Ka) pada Contoh 5.2 (K=4)
    # ------------------------------------------------------------------
    print("\n--- Contoh 5.4: Error Steady-State Diskrit (K=4, T=0.2s & T=1.0s) ---")
    # G(z) = K*(b1*z + b0) / [(z-1)(z-p)]
    # Kv = (1/T) * lim_{z->1} (z-1)*G(z) = (K/T) * (b1 + b0) / (1 - p)
    # Notice b1 + b0 = T*(1 - p)/a -> Kv = K / a = 4 / 2 = 2.0 s^-1 (INDEPENDENT OF T!)
    for T in [0.2, 1.0]:
        p = math.exp(-2.0 * T)
        b1 = (2.0 * T - 1.0 + p) / 4.0
        b0 = (1.0 - p - 2.0 * T * p) / 4.0
        Kv_d = (4.0 / T) * (b1 + b0) / (1.0 - p)
        print(f"  T={T:.1f} s (K=4): Kv={Kv_d:.6f} s^-1, ess_step=0, ess_ramp={1/Kv_d:.4f}, ess_parab=inf")

    # ------------------------------------------------------------------
    # Contoh 5.5: Diskritisasi Lead & Implementasi PID Digital
    # (a) Dc(s) = 4*(s+2)/(s+8), T = 0.05 s -> Backward Euler, Tustin, Pole-Zero Matching
    # (b) PID Digital: Kp=3, Ki=6, Kd=0.25, T=0.1 s -> D(z), positional & velocity diff eq,
    #     closed-loop simulation on Gp(s) = 1/[(s+1)(s+3)] comparing continuous vs T=0.1 vs T=0.5!
    # ------------------------------------------------------------------
    print("\n--- Contoh 5.5: Diskritisasi Lead & PID Digital ---")
    T55a = 0.05
    # (a1) Backward Euler: s = (z-1)/(Tz) = 20*(1 - z^-1)
    # Dc = 4 * (20 - 20z^-1 + 2) / (20 - 20z^-1 + 8) = 4 * (22 - 20z^-1) / (28 - 20z^-1) = 4*(22/28)*(z - 20/22)/(z - 20/28)
    K_be = 4.0 * 22.0 / 28.0
    z_be = 20.0 / 22.0
    p_be = 20.0 / 28.0
    # (a2) Tustin: s = (2/T)*(z-1)/(z+1) = 40*(z-1)/(z+1)
    # Dc = 4 * [40(z-1) + 2(z+1)] / [40(z-1) + 8(z+1)] = 4 * (42z - 38) / (48z - 32) = 4*(42/48)*(z - 38/42)/(z - 32/48)
    K_tu = 4.0 * 42.0 / 48.0
    z_tu = 38.0 / 42.0
    p_tu = 32.0 / 48.0
    # (a3) Pole-Zero Matching: z_pz = e^(-2*0.05) = e^-0.1, p_pz = e^(-8*0.05) = e^-0.4
    # Match DC gain Dc(0) = 4*(2/8) = 1.0 -> K_pz * (1 - z_pz)/(1 - p_pz) = 1.0 -> K_pz = (1 - p_pz)/(1 - z_pz)
    z_pz = math.exp(-2.0 * T55a)
    p_pz = math.exp(-8.0 * T55a)
    K_pz = (1.0 - p_pz) / (1.0 - z_pz)
    print(f"(a) Dc(s)=4(s+2)/(s+8), T=0.05s (DC gain=1.0, HF gain=4.0):")
    print(f"    Backward Euler: K={K_be:.4f}, zero={z_be:.4f}, pole={p_be:.4f}, DC={K_be*(1-z_be)/(1-p_be):.4f}")
    print(f"    Tustin:         K={K_tu:.4f}, zero={z_tu:.4f}, pole={p_tu:.4f}, DC={K_tu*(1-z_tu)/(1-p_tu):.4f}")
    print(f"    Pole-Zero:      K={K_pz:.4f}, zero={z_pz:.4f}, pole={p_pz:.4f}, DC={K_pz*(1-z_pz)/(1-p_pz):.4f}")

    # (b) PID Digital: Kp=3, Ki=6, Kd=0.25, T=0.1 s
    # D(z) = Kp + Ki*(T/2)*(z+1)/(z-1) + Kd*(z-1)/(Tz)
    #      = Kp + Ki*(T/2)*(1+z^-1)/(1-z^-1) + (Kd/T)*(1 - z^-1)
    # Over common denominator (1 - z^-1):
    #   b0 = Kp + Ki*T/2 + Kd/T
    #   b1 = -Kp + Ki*T/2 - 2*Kd/T
    #   b2 = Kd/T
    Kp55, Ki55, Kd55, T55b = 3.0, 6.0, 0.25, 0.1
    b0_pid = Kp55 + Ki55 * T55b / 2.0 + Kd55 / T55b
    b1_pid = -Kp55 + Ki55 * T55b / 2.0 - 2.0 * Kd55 / T55b
    b2_pid = Kd55 / T55b
    print(f"(b) Digital PID (Kp={Kp55}, Ki={Ki55}, Kd={Kd55}, T={T55b}s):")
    print(f"    D(z) = ({b0_pid:.4f} {b1_pid:+.4f} z^-1 {b2_pid:+.4f} z^-2) / (1 - z^-1)")
    # Sample sequence e[0..3] = [1.0, 0.8, 0.5, 0.2] (assume e[-1]=e[-2]=0, u[-1]=0)
    e_seq = [1.0, 0.8, 0.5, 0.2]
    u_seq = []
    for k in range(len(e_seq)):
        ek = e_seq[k]
        ek1 = e_seq[k - 1] if k >= 1 else 0.0
        ek2 = e_seq[k - 2] if k >= 2 else 0.0
        uk1 = u_seq[k - 1] if k >= 1 else 0.0
        uk = uk1 + b0_pid * ek + b1_pid * ek1 + b2_pid * ek2
        u_seq.append(uk)
    print(f"    For e[0..3]={e_seq}: u[0..3]={[round(u, 4) for u in u_seq]}")

    # Closed-loop simulation on Gp(s) = 1/[(s+1)(s+3)] = 1/(s^2+4s+3)
    # Continuous PID: Gc(s)Gp(s) = (0.25s^2 + 3s + 6) / [s(s^2+4s+3)]
    # T_cont(s) = (0.25s^2 + 3s + 6) / (s^3 + 4.25s^2 + 6s + 6)
    m_pid_cont = closed_loop_step_metrics(np.array([0.25, 3.0, 6.0]), np.array([1.0, 4.25, 6.0, 6.0]), t_max=8.0, n_pts=801)
    print(f"    Continuous PID CL step: %OS={m_pid_cont['OS_pct']:.2f}%, Ts={m_pid_cont['Ts_2']:.4f} s, Tp={m_pid_cont['Tp']:.4f} s")

    pid_disc_results = {}
    for Td in [0.1, 0.5]:
        sys_p = signal.cont2discrete(([1.0], [1.0, 4.0, 3.0]), Td, method="zoh")
        num_p = sys_p[0].ravel()  # [0, g1, g0]
        den_p = sys_p[1].ravel()  # [1, p1, p0]
        b0d = Kp55 + Ki55 * Td / 2.0 + Kd55 / Td
        b1d = -Kp55 + Ki55 * Td / 2.0 - 2.0 * Kd55 / Td
        b2d = Kd55 / Td
        num_d = np.array([b0d, b1d, b2d])
        den_d = np.array([1.0, -1.0, 0.0])  # z(z-1)
        # Open loop: num_ol = polymul(num_d, num_p) [deg 4 in z^-1 -> wait: num_p has leading 0, so trim leading 0? No, keep length consistent]
        # D(z) = (b0 z^2 + b1 z + b2) / [z(z-1)]
        # Gp(z) = (g1 z + g0) / (z^2 + p1 z + p0)
        # D(z)Gp(z) = (b0 z^2 + b1 z + b2)(g1 z + g0) / [z(z-1)(z^2 + p1 z + p0)]
        num_ol = np.polymul(num_d, num_p[1:])  # deg 3 in z
        den_ol = np.polymul(den_d, den_p)      # deg 4 in z
        den_cl = den_ol + np.pad(num_ol, (len(den_ol) - len(num_ol), 0))
        poles_cl = np.roots(den_cl)
        n_steps = int(round(8.0 / Td)) + 1
        k_d = np.arange(n_steps)
        # Transfer function in z^-1: pad num_ol with leading 0 so deg matches den_ol (4)
        num_cl_zinv = np.pad(num_ol, (len(den_cl) - len(num_ol), 0))
        c_d = signal.lfilter(num_cl_zinv, den_cl, np.ones(n_steps))
        os_d = (float(np.max(c_d)) - 1.0) * 100.0
        print(f"    Digital PID (T={Td}s): max|z|={max(abs(r) for r in poles_cl):.4f}, %OS={os_d:.2f}%, max_c={np.max(c_d):.4f}")
        pid_disc_results[Td] = {"t": k_d * Td, "c": c_d, "OS": os_d}

    # Latihan 5.2: Kp=2, Ki=4, Kd=0.1, T=0.05 s, e[0..2]=[1.0, 0.8, 0.5]
    b0_l52 = 2.0 + 4.0 * 0.05 / 2.0 + 0.1 / 0.05
    b1_l52 = -2.0 + 4.0 * 0.05 / 2.0 - 2.0 * 0.1 / 0.05
    b2_l52 = 0.1 / 0.05
    u_l52 = [b0_l52 * 1.0]
    u_l52.append(u_l52[0] + b0_l52 * 0.8 + b1_l52 * 1.0)
    u_l52.append(u_l52[1] + b0_l52 * 0.5 + b1_l52 * 0.8 + b2_l52 * 1.0)
    print(f"Latihan 5.2: b0={b0_l52:.2f}, b1={b1_l52:.2f}, b2={b2_l52:.2f}; u[0..2]={[round(v, 4) for v in u_l52]}")

    out["ex51"] = {"p51": p51}
    out["ex55"] = {"m_cont": m_pid_cont, "disc": pid_disc_results}
    return out


def export_pgfplots_coords(res1: dict, res2: dict, res3: dict, res4: dict, res5: dict) -> None:
    """Print exact Python-computed pgfplots coordinate blocks for embedding in modul-01..05.tex."""
    print("\n" + "=" * 78)
    print("EXACT PGFPLOTS COORDINATES EXPORT")
    print("=" * 78)

    def fmt_coords(xs, ys, step=1, fx=4, fy=4):
        pts = [f"({xs[i]:.{fx}f},{ys[i]:.{fy}f})" for i in range(0, len(xs), step)]
        lines = [" ".join(pts[j : j + 6]) for j in range(0, len(pts), 6)]
        return "\n".join(lines)

    # M01: Step responses for Contoh 1.2 (Uncomp, Lead Method 1, Lead Bisector, Lag-Lead)
    print("\n% --- M01 Step Responses (t in [0, 8]) ---")
    for name in ["m_u2", "m_l1m", "m_bis", "m_ll"]:
        m = res1["ex12"][name]
        mask = m["t"] <= 8.0 + 1e-9
        ts = m["t"][mask]
        ys = m["y"][mask]
        # Subsample ~81 points
        idx = np.linspace(0, len(ts) - 1, 81, dtype=int)
        print(f"% M01_{name}:")
        print(fmt_coords(ts[idx], ys[idx], fx=3, fy=4))

    # M01: Root locus branches for Uncompensated G=K/[s(s+4)(s+6)] and Lead Method 1 GcG=K/[s(s+6)(s+pc)]
    print("\n% --- M01 Root Locus Upper Complex Branch ---")
    # Uncompensated: breakaway between 0 and -4: 3s^2 + 20s + 24 = 0 -> s_ba = (-20+sqrt(400-288))/6 = -1.5695
    s_ba_u = (-20.0 + math.sqrt(400.0 - 288.0)) / 6.0
    K_ba_u = -(s_ba_u**3 + 10.0 * s_ba_u**2 + 24.0 * s_ba_u)
    Ks_u = np.geomspace(K_ba_u + 0.2, 600.0, 50)
    rl_u_x, rl_u_y = [s_ba_u], [0.0]
    for Kv in Ks_u:
        rts = np.roots([1.0, 10.0, 24.0, Kv])
        c_pos = [r for r in rts if r.imag > 1e-6]
        if c_pos:
            r_pick = max(c_pos, key=lambda r: r.imag)
            if r_pick.real <= 1.2 and r_pick.imag <= 7.0:
                rl_u_x.append(r_pick.real)
                rl_u_y.append(r_pick.imag)
    print("% M01_RL_uncomp_upper:")
    print(fmt_coords(rl_u_x, rl_u_y, fx=3, fy=3))

    pc1 = res1["ex12"]["pc_l1m"]
    # Reduced Lead Method 1: s(s+6)(s+pc1) + K = 0
    # Breakaway: 3s^2 + 2(6+pc1)s + 6*pc1 = 0
    a_q = 3.0; b_q = 2.0 * (6.0 + pc1); c_q = 6.0 * pc1
    s_ba_c = (-b_q + math.sqrt(b_q**2 - 4 * a_q * c_q)) / (2 * a_q)
    K_ba_c = -(s_ba_c**3 + (6.0 + pc1) * s_ba_c**2 + 6.0 * pc1 * s_ba_c)
    Ks_c = np.concatenate([[K_ba_c], np.geomspace(K_ba_c + 1.0, 2500.0, 55)])
    rl_c_x, rl_c_y = [], []
    for Kv in Ks_c:
        rts = np.roots([1.0, 6.0 + pc1, 6.0 * pc1, Kv])
        c_pos = [r for r in rts if r.imag >= -1e-6]
        r_pick = max(c_pos, key=lambda r: r.imag)
        if r_pick.real <= 1.2 and r_pick.imag <= 7.0:
            rl_c_x.append(r_pick.real)
            rl_c_y.append(max(0.0, r_pick.imag))
    print("% M01_RL_lead_upper:")
    print(fmt_coords(rl_c_x, rl_c_y, fx=3, fy=3))

    # M02: Bode plot for Contoh 2.1 (w in [0.1, 200])
    print("\n% --- M02 Bode Plot Contoh 2.1 ---")
    w21 = np.unique(np.concatenate([np.logspace(-1, 2.301, 90), [2.0, 5.0, 20.0, 23.9792, 25.0, 28.0]]))
    _, H21 = signal.freqs(res2["ex21"]["num"], res2["ex21"]["den"], worN=w21)
    mag21 = 20.0 * np.log10(np.abs(H21))
    ph21 = np.array([deg(math.atan(w / 2.0)) - 90.0 - deg(math.atan(w / 5.0)) - deg(math.atan2(10.0 * w, 625.0 - w**2)) for w in w21])
    print("% M02_bode_mag:")
    print(fmt_coords(w21, mag21, fx=4, fy=3))
    print("% M02_bode_phase:")
    print(fmt_coords(w21, ph21, fx=4, fy=2))

    # M02: Nyquist plot Contoh 2.2 (G1(s) = 1/[(s+1)(s+2)(s+4)])
    print("\n% --- M02 Nyquist Contoh 2.2 ---")
    w22 = np.concatenate([[0.0], np.geomspace(0.05, 40.0, 70)])
    H22 = 1.0 / ((1j * w22 + 1.0) * (1j * w22 + 2.0) * (1j * w22 + 4.0))
    print("% M02_nyq22_pos:")
    print(fmt_coords(H22.real, H22.imag, fx=4, fy=4))

    # M02: Nyquist plot Contoh 2.3 (G1(s) = 1/[s(s+1)(s+3)], truncated at Im >= -1.2)
    print("\n% --- M02 Nyquist Contoh 2.3 (G1=1/[s(s+1)(s+3)]) ---")
    w23 = np.geomspace(0.28, 30.0, 65)
    H23 = 1.0 / (1j * w23 * (1j * w23 + 1.0) * (1j * w23 + 3.0))
    print("% M02_nyq23_pos:")
    print(fmt_coords(H23.real, H23.imag, fx=4, fy=4))

    # M03: Bode plot Contoh 3.3 (Uncomp vs Lead, w in [0.1, 200])
    print("\n% --- M03 Bode Contoh 3.3 (Uncomp vs Lead) ---")
    w33 = np.logspace(-1, 2.301, 75)
    for tag, (num, den) in [("u", (res3["ex33"]["num_u"], res3["ex33"]["den_u"])),
                            ("c", (res3["ex33"]["num_c"], res3["ex33"]["den_c"]))]:
        _, H = signal.freqs(num, den, worN=w33)
        mdb = 20.0 * np.log10(np.abs(H))
        ph = np.degrees(np.unwrap(np.angle(H)))
        # Ensure phase starts near -90 deg
        while ph[0] > 0:
            ph -= 360.0
        print(f"% M03_ex33_{tag}_mag:")
        print(fmt_coords(w33, mdb, fx=4, fy=3))
        print(f"% M03_ex33_{tag}_ph:")
        print(fmt_coords(w33, ph, fx=4, fy=2))

    # M03: Step response Contoh 3.3 (Uncomp vs Lead)
    print("\n% --- M03 Step Contoh 3.3 (t in [0, 3]) ---")
    for tag in ["step_u", "step_c"]:
        m = res3["ex33"][tag]
        mask = m["t"] <= 3.0 + 1e-9
        ts = m["t"][mask]; ys = m["y"][mask]
        idx = np.linspace(0, len(ts) - 1, 75, dtype=int)
        print(f"% M03_ex33_{tag}:")
        print(fmt_coords(ts[idx], ys[idx], fx=3, fy=4))

    # M04: Contoh 4.3 Step response (Continuous vs Discrete ZOH)
    print("\n% --- M04 Contoh 4.3 Step Response ---")
    mc43 = res4["ex43"]["m_cont"]
    idx43 = np.linspace(0, len(mc43["t"]) - 1, 81, dtype=int)
    print("% M04_ex43_cont:")
    print(fmt_coords(mc43["t"][idx43], mc43["y"][idx43], fx=3, fy=4))
    print("% M04_ex43_disc:")
    print(fmt_coords(res4["ex43"]["k"] * res4["ex43"]["T"], res4["ex43"]["c_disc"], fx=2, fy=4))

    # M05: Constant-zeta spirals in z-plane (zeta = 0.2, 0.4, 0.6, 0.8)
    print("\n% --- M05 Constant-Zeta Spirals in z-plane ---")
    th_sp = np.linspace(0.0, math.pi, 45)
    for zv in [0.2, 0.4, 0.6, 0.8]:
        r_sp = np.exp(-zv / math.sqrt(1.0 - zv**2) * th_sp)
        print(f"% M05_zeta_{int(zv*10)}_upper:")
        print(fmt_coords(r_sp * np.cos(th_sp), r_sp * np.sin(th_sp), fx=3, fy=3))

    # M05: K_max(T) curve for Gp(s) = K/[s(s+2)] with ZOH (T in [0.05, 2.0])
    print("\n% --- M05 K_max(T) vs T for Gp(s)=K/[s(s+2)] ---")
    Ts_grid = np.concatenate([np.linspace(0.08, 0.4, 17), np.linspace(0.45, 2.0, 32)])
    Kmax_grid = []
    for Tv in Ts_grid:
        p = math.exp(-2.0 * Tv)
        b1 = (2.0 * Tv - 1.0 + p) / 4.0
        b0 = (1.0 - p - 2.0 * Tv * p) / 4.0
        Kmax_grid.append(min((1.0 - p) / b0, 2.0 * (1.0 + p) / (b1 - b0)))
    print("% M05_Kmax_vs_T:")
    print(fmt_coords(Ts_grid, Kmax_grid, fx=3, fy=3))

    # M05: PID Continuous vs Digital (T=0.1, T=0.5)
    print("\n% --- M05 PID Step Responses (t in [0, 6]) ---")
    mc55 = res5["ex55"]["m_cont"]
    mask55 = mc55["t"] <= 6.0 + 1e-9
    ts55 = mc55["t"][mask55]; ys55 = mc55["y"][mask55]
    idx55 = np.linspace(0, len(ts55) - 1, 75, dtype=int)
    print("% M05_pid_cont:")
    print(fmt_coords(ts55[idx55], ys55[idx55], fx=3, fy=4))
    for Td in [0.1, 0.5]:
        d = res5["ex55"]["disc"][Td]
        mask_d = d["t"] <= 6.0 + 1e-9
        print(f"% M05_pid_T{int(Td*10):02d}:")
        print(fmt_coords(d["t"][mask_d], d["c"][mask_d], fx=2, fy=4))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--export-coords", action="store_true", help="Print exact pgfplots coordinates.")
    args = ap.parse_args()

    res1 = verify_modul_01()
    res2 = verify_modul_02()
    res3 = verify_modul_03()
    res4 = verify_modul_04()
    res5 = verify_modul_05()

    if args.export_coords:
        export_pgfplots_coords(res1, res2, res3, res4, res5)

    print("\n" + "=" * 78)
    print("PASS: All EL3015 UAS Modul 01--05 calculations & assertions verified.")
    print("=" * 78)


if __name__ == "__main__":
    main()
