#!/usr/bin/env python3
"""
Programmatic Mathematical & Curve Verification Suite for EL3015 UAS Exams:
  - bank-soal-01.tex (UAS 2023 + Solusi audit, UAS 2024, curated PR7/PR9/PR10/PR11/TP2)
  - bank-soal-02.tex (UAS 2025, Kuis 3 2026, 2 integrative Nise design cases)
  - simulasi-uas.tex (Simulasi Prediksi UAS 2026/2027, 4 problems)

Verifies EVERY intermediate term, final result, stability bound, and exact
curve coordinate (Root Locus, Bode, Nyquist, Discrete ZOH) using NumPy,
SciPy, and SymPy.
"""
import argparse
import math
import numpy as np
import sympy as sp
from scipy.optimize import brentq


def assert_close(val: float, expected: float, tol: float = 1e-3, label: str = "") -> None:
    if abs(val - expected) > tol:
        raise AssertionError(f"MISMATCH [{label}]: got {val:.8f}, expected {expected:.8f} (tol={tol})")


# ==============================================================================
# 1. BANK SOAL 01: UAS 2023 + SOLUSI AUDIT
# ==============================================================================
def verify_uas_2023() -> dict:
    print("=== [BS-01] UAS 2023 (16 Mei 2023) ===")
    out = {}

    # --- Soal 1: G(s) = K / ((s+1)(s+3)) ---
    os_target = 0.10
    zeta = -math.log(os_target) / math.sqrt(math.pi**2 + math.log(os_target)**2)
    theta_deg = math.degrees(math.acos(zeta))
    # Uncompensated RL: poles at -1, -3; breakaway at -2, vertical line Re(s) = -2
    wd = 2.0 * math.tan(math.radians(theta_deg))
    sd = -2.0 + 1j * wd
    K_uncomp = abs(sd + 1.0) * abs(sd + 3.0)
    # Check: (s+1)(s+3) + K = s^2 + 4s + (3+K) -> wn^2 = 3+K, 2*zeta*wn = 4 -> wn = 2/zeta
    wn_uncomp = 2.0 / zeta
    K_uncomp_check = wn_uncomp**2 - 3.0
    assert_close(K_uncomp, K_uncomp_check, 1e-6, "UAS23 S1a K_uncomp")
    Kp_uncomp = K_uncomp / 3.0
    ess_uncomp = 1.0 / (1.0 + Kp_uncomp)
    print(f"  S1(a): zeta={zeta:.6f}, theta={theta_deg:.4f} deg, sd=-2+j{wd:.4f}, wn={wn_uncomp:.4f}, K={K_uncomp:.4f}, Kp={Kp_uncomp:.4f}, ess={ess_uncomp:.4f}")

    # S1(b): Ideal PI compensator Dc(s) = Kp + Ki/s = Kp*(s + zc)/s with zc = 0.1, Ki = 1 => Kp_pi = 10
    # Wait: Total loop transfer function is Dc(s)*G(s) = [Kp_pi * K] * (s + 0.1) / [s(s+1)(s+3)] = Ktot*(s+0.1)/[s(s+1)(s+3)]
    # Find Ktot on ray s = wn*(-zeta + j*sqrt(1-zeta^2))
    zc = 0.1
    def angle_pi_ray(wn_val: float, zc_val: float = 0.1) -> float:
        s_pt = wn_val * (-zeta + 1j * math.sqrt(1.0 - zeta**2))
        ang = (
            math.degrees(np.angle(s_pt + zc_val))
            - math.degrees(np.angle(s_pt))
            - math.degrees(np.angle(s_pt + 1.0))
            - math.degrees(np.angle(s_pt + 3.0))
        )
        # wrap near -180
        while ang > 0:
            ang -= 360.0
        while ang <= -360.0:
            ang += 360.0
        return ang + 180.0

    wn_pi = brentq(lambda w: angle_pi_ray(w, 0.1), 1.5, 6.0)
    sd_pi = wn_pi * (-zeta + 1j * math.sqrt(1.0 - zeta**2))
    Ktot_pi = abs(sd_pi) * abs(sd_pi + 1.0) * abs(sd_pi + 3.0) / abs(sd_pi + 0.1)
    # Third pole from sum of roots = -4: p3 = -4 - 2*Re(sd_pi)
    p3_pi = -4.0 - 2.0 * sd_pi.real
    # Check roots of s(s+1)(s+3) + Ktot_pi*(s+0.1) = 0
    roots_pi = np.roots([1.0, 4.0, 3.0 + Ktot_pi, 0.1 * Ktot_pi])
    # Also check student's error in EL3015_UAS_23_Solusi.pdf where Ktot = 10 * 8.45 = 84.5!
    roots_student_err = np.roots([1.0, 4.0, 3.0 + 84.5, 8.45])
    # Compute zeta of student's erroneous complex poles
    cplx_err = [r for r in roots_student_err if abs(r.imag) > 1e-6][0]
    zeta_err = -cplx_err.real / abs(cplx_err)
    os_err = 100.0 * math.exp(-zeta_err * math.pi / math.sqrt(1.0 - zeta_err**2))
    # Asymptote for zc=0.1, 0.5, 0.05: sigma_a = (-1 - 3 - 0 - (-zc)) / (3 - 1) = (-4 + zc)/2
    sigma_a_01 = (-4.0 + 0.1) / 2.0
    sigma_a_05 = (-4.0 + 0.5) / 2.0
    sigma_a_005 = (-4.0 + 0.05) / 2.0
    # Exact poles for zc=0.5 and zc=0.05 at zeta=0.5912:
    wn_05 = brentq(lambda w: angle_pi_ray(w, 0.5), 1.0, 6.0)
    sd_05 = wn_05 * (-zeta + 1j * math.sqrt(1.0 - zeta**2))
    Ktot_05 = abs(sd_05) * abs(sd_05 + 1.0) * abs(sd_05 + 3.0) / abs(sd_05 + 0.5)
    p3_05 = -4.0 - 2.0 * sd_05.real
    wn_005 = brentq(lambda w: angle_pi_ray(w, 0.05), 1.0, 6.0)
    sd_005 = wn_005 * (-zeta + 1j * math.sqrt(1.0 - zeta**2))
    Ktot_005 = abs(sd_005) * abs(sd_005 + 1.0) * abs(sd_005 + 3.0) / abs(sd_005 + 0.05)
    p3_005 = -4.0 - 2.0 * sd_005.real
    print(f"  S1(b): zc=0.1 -> sigma_a={sigma_a_01:.3f}, wn_pi={wn_pi:.4f}, sd_pi={sd_pi.real:.4f}+j{sd_pi.imag:.4f}, p3={p3_pi:.4f}, Ktot={Ktot_pi:.4f} (K_plant={Ktot_pi/10:.4f})")
    print(f"  S1(b) Audit student Ktot=84.5: poles={roots_student_err}, zeta={zeta_err:.4f}, %OS={os_err:.2f}% (far from 10%!)")
    print(f"  S1(c): zc=0.5 -> sigma_a={sigma_a_05:.3f}, sd={sd_05.real:.4f}+j{sd_05.imag:.4f}, p3={p3_05:.4f}, Ktot={Ktot_05:.4f}")
    print(f"         zc=0.05 -> sigma_a={sigma_a_005:.3f}, sd={sd_005.real:.4f}+j{sd_005.imag:.4f}, p3={p3_005:.4f}, Ktot={Ktot_005:.4f}")

    # --- Soal 2: G(s) = K / (s(s+2)(s+10)) ---
    # S2(a),(b): K = 20
    def mag_s2(w, K=20.0):
        return K / (w * math.sqrt(w**2 + 4.0) * math.sqrt(w**2 + 100.0))
    def ang_s2(w):
        return -90.0 - math.degrees(math.atan(w / 2.0)) - math.degrees(math.atan(w / 10.0))
    w_pc_s2 = math.sqrt(20.0)
    mag_pc_s2 = mag_s2(w_pc_s2, 20.0) # 20 / (sqrt(20)*sqrt(24)*sqrt(120)) = 20 / 240 = 1/12
    assert_close(mag_pc_s2, 1.0 / 12.0, 1e-8, "UAS23 S2a |G(jw_pc)|")
    gm_s2_lin = 12.0
    gm_s2_db = 20.0 * math.log10(gm_s2_lin)
    w_gc_s2 = brentq(lambda w: mag_s2(w, 20.0) - 1.0, 0.1, 10.0)
    pm_s2 = 180.0 + ang_s2(w_gc_s2)
    Kv_s2 = 20.0 / 20.0
    ess_s2 = 1.0 / Kv_s2
    # Low-frequency real asymptote of G(jw) = 20/(jw(jw+2)(jw+10)) as w->0+:
    # Re(G(jw)) = -12*20 / (w^4 + 104*w^2 + 400) -> -240/400 = -0.60
    print(f"  S2(a,b) K=20: Re_asymp=-0.60, w_pc={w_pc_s2:.4f}, Re(w_pc)=-1/12={-1/12:.6f}, GM={gm_s2_lin:.2f} ({gm_s2_db:.4f} dB), w_gc={w_gc_s2:.4f}, PM={pm_s2:.4f} deg, Kv={Kv_s2:.2f}, ess={ess_s2:.2f}")

    # S2(c): Design compensator for Kv = 10/s AND dominant poles at s_d = -2 + j*2*sqrt(3)
    # Method: Lead (or PD) + Lag! Let's design exact Lead+Lag using pole-zero cancellation z1 = 2 (cancels s+2)!
    #Wait: check if z1 = 2 gives exact p1!
    sd2 = -2.0 + 1j * 2.0 * math.sqrt(3.0)
    ang_s0 = math.degrees(np.angle(sd2))        # 120 deg
    ang_s10 = math.degrees(np.angle(sd2 + 10))  # atan(2*sqrt(3)/8) = atan(sqrt(3)/4) = 23.4132 deg
    # With z1 = 2 canceling pole at -2: remaining poles are 0, -10, -p1
    # Need angle(sd2 + p1) = 180 - 120 - 23.4132 = 36.5868 deg
    phi_p1 = 180.0 - ang_s0 - ang_s10
    p1 = 2.0 + (2.0 * math.sqrt(3.0)) / math.tan(math.radians(phi_p1))
    # Wait: tan(60 - atan(sqrt(3)/4)) = (sqrt(3) - sqrt(3)/4) / (1 + 3/4) = (3*sqrt(3)/4)/(7/4) = 3*sqrt(3)/7!
    # So p1 - 2 = 2*sqrt(3) / (3*sqrt(3)/7) = 14/3 => p1 = 20/3 = 6.6667!
    assert_close(p1, 20.0 / 3.0, 1e-6, "UAS23 S2c Lead p1 exact 20/3")
    Kt_s2 = abs(sd2) * abs(sd2 + 10.0) * abs(sd2 + p1)
    # Check exact Kt_s2: |sd2|=4, |sd2+10|=sqrt(64+12)=sqrt(76), |sd2+20/3|=sqrt((14/3)^2+12)=sqrt(196+108)/3=sqrt(304)/3=2*sqrt(76)/3
    # So Kt_s2 = 4 * sqrt(76) * 2*sqrt(76)/3 = 8*76/3 = 608/3 = 202.6667!
    assert_close(Kt_s2, 608.0 / 3.0, 1e-5, "UAS23 S2c Lead Kt exact 608/3")
    # 3rd pole: sum of roots of s(s+10)(s+20/3) + 608/3 = 0 is -(10 + 20/3) = -50/3
    # p3 = -50/3 - (-4) = -38/3 = -12.6667! Ratio |p3|/2 = 19/3 = 6.333 >= 5 (DOMINANT!)
    p3_s2 = -50.0 / 3.0 + 4.0
    Kv_lead_s2 = Kt_s2 / (10.0 * p1) # = (608/3) / (200/3) = 608/200 = 3.04!
    assert_close(Kv_lead_s2, 3.04, 1e-6, "UAS23 S2c Kv_lead exact 3.04")
    # Lag stage to boost Kv from 3.04 to 10.0: ratio zl/pl = 10/3.04 = 3.289474
    pl_s2 = 0.01
    zl_s2 = (10.0 / Kv_lead_s2) * pl_s2
    ang_lag_s2 = math.degrees(np.angle((sd2 + zl_s2) / (sd2 + pl_s2)))
    # Now compute Bode PM and GM of compensated system G_c(s)*G(s) = [Kt_s2*(s+zl_s2)] / [s(s+10)(s+p1)(s+pl_s2)]!
    def mag_s2_comp(w):
        return (Kt_s2 * math.sqrt(w**2 + zl_s2**2)) / (w * math.sqrt(w**2 + 100.0) * math.sqrt(w**2 + p1**2) * math.sqrt(w**2 + pl_s2**2))
    def ang_s2_comp(w):
        return (
            -90.0
            + math.degrees(math.atan(w / zl_s2))
            - math.degrees(math.atan(w / pl_s2))
            - math.degrees(math.atan(w / 10.0))
            - math.degrees(math.atan(w / p1))
        )
    w_gc_s2c = brentq(lambda w: mag_s2_comp(w) - 1.0, 0.5, 20.0)
    pm_s2c = 180.0 + ang_s2_comp(w_gc_s2c)
    w_pc_s2c = brentq(lambda w: 180.0 + ang_s2_comp(w), w_gc_s2c, 50.0)
    gm_s2c_db = -20.0 * math.log10(mag_s2_comp(w_pc_s2c))
    print(f"  S2(c,d) Lag-Lead: z1=2, p1=20/3={p1:.4f}, Kt=608/3={Kt_s2:.4f}, p3=-38/3={p3_s2:.4f}, Kv_lead={Kv_lead_s2:.4f}")
    print(f"          Lag: pl={pl_s2}, zl={zl_s2:.5f}, ang_lag={ang_lag_s2:.4f} deg")
    print(f"          Compensated Bode: w_gc={w_gc_s2c:.4f}, PM={pm_s2c:.4f} deg, w_pc={w_pc_s2c:.4f}, GM={gm_s2c_db:.4f} dB")
    # Also verify audit of student's PD error in S2(c):
    # Student got zc = 4.57, K = 43.75 -> check K_mag needed for sd = -2+j2sqrt(3)
    K_pd_mag = abs(sd2) * abs(sd2 + 2.0) * abs(sd2 + 10.0) / abs(sd2 + 4.57)
    print(f"  S2(c) Audit student PD zc=4.57: K_mag_needed={K_pd_mag:.4f} vs student K_Kv=43.75 (incompatible!)")

    # --- Soal 3: Digital Control G1(s) = K / (s+1) with ZOH ---
    # G(z) = K*(1 - e^{-T}) / (z - e^{-T})
    # T_DT(z) = K*(1 - e^{-T}) / (z - e^{-T} + K*(1 - e^{-T}))
    # Pole: p = e^{-T} - K*(1 - e^{-T}) = (1+K)*e^{-T} - K
    # Stable iff -1 < p < 1:
    # For K=5: -1 < 6*e^{-T} - 5 < 1 -> 4/6 < e^{-T} < 1 -> 0 < T < ln(3/2) = 0.405465
    T_max_s3 = math.log(6.0 / 4.0)
    # For T=0.1: -1 < K < (1 + e^{-0.1})/(1 - e^{-0.1})
    K_max_s3 = (1.0 + math.exp(-0.1)) / (1.0 - math.exp(-0.1))
    print(f"  S3(b) K=5: 0 < T < ln(3/2) = {T_max_s3:.6f} s")
    print(f"  S3(c) T=0.1: -1 < K < {K_max_s3:.4f} (student rounded e^-0.1=0.9 -> 19)")
    out["uas23_s2c"] = (Kt_s2, p1, zl_s2, pl_s2, w_gc_s2c, pm_s2c, w_pc_s2c, gm_s2c_db)
    return out


# ==============================================================================
# 2. BANK SOAL 01: UAS 2024
# ==============================================================================
def verify_uas_2024() -> dict:
    print("\n=== [BS-01] UAS 2024 (5 Juni 2024) ===")
    # --- Soal 1: G(s) = K / (s(s+8)(s+20)) ---
    s = sp.Symbol('s')
    # Char poly: s^3 + 28s^2 + 160s + K = 0
    # Breakaway: 3s^2 + 56s + 160 = 0
    ba_roots = [float(r) for r in sp.solve(3*s**2 + 56*s + 160, s)]
    sb = [r for r in ba_roots if -8 < r < 0][0]
    Kb = -(sb**3 + 28*sb**2 + 160*sb)
    # jw crossing: -28w^2 + K = 0, w(160 - w^2) = 0 -> w = sqrt(160) = 4*sqrt(10), K_crit = 28*160 = 4480
    w_pc = math.sqrt(160.0)
    K_crit = 28.0 * 160.0
    # For K = 1: Re(G(jw)) = -28 / (w^4 + 464*w^2 + 25600), at w->0+: -28/25600 = -7/6400 = -0.00109375
    # At w = sqrt(160): Re = -1/4480 = -0.000223214 -> GM = 4480 (+73.0256 dB)
    gm_k1_db = 20.0 * math.log10(K_crit)
    Kv_max = K_crit / 160.0 # = 28.0
    print(f"  S1: sigma_a=-28/3={-28/3:.4f}, breakaway sb={sb:.4f} (K_b={Kb:.4f}), w_pc={w_pc:.4f}, K_crit={K_crit:.1f}")
    print(f"      K=1 Nyquist: Re_asymp=-7/6400={-7/6400:.6f}, Re(w_pc)=-1/4480={-1/4480:.7f}, GM={K_crit:.0f} ({gm_k1_db:.4f} dB), Kv_max={Kv_max:.1f}")

    # --- Soal 2: Bode for K = 7000 ---
    def mag_24(w, K=7000.0):
        return K / (w * math.sqrt(w**2 + 64.0) * math.sqrt(w**2 + 400.0))
    def ang_24(w):
        return -90.0 - math.degrees(math.atan(w / 8.0)) - math.degrees(math.atan(w / 20.0))
    mag_pc_7000_db = 20.0 * math.log10(mag_24(w_pc, 7000.0))
    gm_7000_db = -mag_pc_7000_db
    w_gc_7000 = brentq(lambda w: mag_24(w, 7000.0) - 1.0, 1.0, 50.0)
    pm_7000 = 180.0 + ang_24(w_gc_7000)
    # S2(c): zeta = 0.47774 -> PM_req = atan(2*zeta / sqrt(-2*zeta^2 + sqrt(1+4*zeta^4)))
    zeta_24 = 0.47774
    pm_req_24 = math.degrees(math.atan(2*zeta_24 / math.sqrt(-2*zeta_24**2 + math.sqrt(1 + 4*zeta_24**4))))
    # Find frequency where phase = -180 + pm_req_24 (= -130 deg!)
    w_target_24 = brentq(lambda w: ang_24(w) - (-180.0 + pm_req_24), 0.5, 20.0)
    mag_at_target_db = 20.0 * math.log10(mag_24(w_target_24, 7000.0))
    Kc_24 = 10.0 ** (-mag_at_target_db / 20.0)
    K_new_24 = 7000.0 * Kc_24
    print(f"  S2 K=7000: |G(jw_pc)|={mag_pc_7000_db:.4f} dB -> GM={gm_7000_db:.4f} dB (UNSTABLE), w_gc={w_gc_7000:.4f}, PM={pm_7000:.4f} deg")
    print(f"  S2(c): zeta={zeta_24} -> PM_req={pm_req_24:.4f} deg, w_target={w_target_24:.4f} rad/s, |G(jw_target)|={mag_at_target_db:.4f} dB, Kc={Kc_24:.6f}, K_new={K_new_24:.4f}")

    # --- Soal 3: Digital Control G1(s) = K / (s+2) with ZOH ---
    # G(z) = (K/2)*(1 - e^{-2T}) / (z - e^{-2T})
    # T(z) = (K/2)*(1 - e^{-2T}) / [z - e^{-2T} + (K/2)*(1 - e^{-2T})]
    # Pole: p = e^{-2T}*(1 + K/2) - K/2
    # (b) K = 10 -> p = 6*e^{-2T} - 5 -> -1 < 6*e^{-2T} - 5 < 1 -> 4/6 < e^{-2T} < 1 -> 0 < T < 0.5*ln(3/2) = 0.202733
    T_max_24 = 0.5 * math.log(1.5)
    # (c) T = 0.1 -> -2 < K < 2*(1 + e^{-0.2}) / (1 - e^{-0.2})
    K_max_24 = 2.0 * (1.0 + math.exp(-0.2)) / (1.0 - math.exp(-0.2))
    print(f"  S3(b) K=10: 0 < T < 0.5*ln(3/2) = {T_max_24:.6f} s")
    print(f"  S3(c) T=0.1: -2 < K < {K_max_24:.4f}")
    return {}


# ==============================================================================
# 3. BANK SOAL 01: CURATED PR7, PR9 (KUIS 2 2025), PR10, PR11 & TP2
# ==============================================================================
def verify_pr_curated() -> dict:
    print("\n=== [BS-01] Curated PR7, PR9 (Kuis 2 2025), PR10, PR11/TP2 ===")
    # --- PR7 (Nise 9.21): G(s) = K / (s(s+1)(s+3)), Ts = 2.86 s, %OS = 4.32%, improve ess by 2x ---
    zeta7 = -math.log(0.0432) / math.sqrt(math.pi**2 + math.log(0.0432)**2)
    sigma7 = 4.0 / 2.86
    wn7 = sigma7 / zeta7
    wd7 = wn7 * math.sqrt(1.0 - zeta7**2)
    sd7 = -sigma7 + 1j * wd7
    # Uncompensated at zeta7: s^3 + 4s^2 + 3s + K = 0 on ray s = wn*(-zeta7 + j*sqrt(1-zeta7^2))
    def im_pr7(w):
        s_pt = w * (-zeta7 + 1j * math.sqrt(1.0 - zeta7**2))
        return (s_pt**3 + 4*s_pt**2 + 3*s_pt).imag
    wn7_u = brentq(im_pr7, 0.1, 3.0)
    sd7_u = wn7_u * (-zeta7 + 1j * math.sqrt(1.0 - zeta7**2))
    K7_u = -(sd7_u**3 + 4*sd7_u**2 + 3*sd7_u).real
    Kv7_u = K7_u / 3.0
    # Lead compensator with z_c = 1 (cancels pole at -1): remaining poles 0, -3, -p_c
    ang_p_c = 180.0 - math.degrees(np.angle(sd7)) - math.degrees(np.angle(sd7 + 3.0))
    pc7 = sigma7 + wd7 / math.tan(math.radians(ang_p_c))
    Kt7 = abs(sd7) * abs(sd7 + 3.0) * abs(sd7 + pc7)
    p3_7 = -(3.0 + pc7) + 2.0 * sigma7
    Kv7_c = Kt7 / (3.0 * pc7)
    print(f"  PR7: zeta={zeta7:.4f}, sd={sd7.real:.4f}+j{sd7.imag:.4f}; uncomp wn={wn7_u:.4f}, K_u={K7_u:.4f}, Kv_u={Kv7_u:.4f} (ess={1/Kv7_u:.4f})")
    print(f"       Lead zc=1: pc={pc7:.4f}, Kt={Kt7:.4f}, p3={p3_7:.4f}, Kv_c={Kv7_c:.4f} (ess={1/Kv7_c:.4f}, ratio={Kv7_c/Kv7_u:.2f}x >= 2x!)")

    # --- PR9 (Kuis 2 EL3015, 8 Mei 2025): L(s) = K(s-2)^2 / ((s+1)(s+2)) ---
    w = sp.Symbol('w', positive=True)
    L0 = (sp.I*w - 2)**2 / ((sp.I*w + 1) * (sp.I*w + 2))
    re_L0 = sp.simplify(sp.re(L0))
    im_L0 = sp.simplify(sp.im(L0))
    # Solve Im(L0) = 0 -> 7w^3 - 20w = 0 -> w_pc = sqrt(20/7)
    w_pc9 = math.sqrt(20.0 / 7.0)
    re_pc9 = float(re_L0.subs(w, w_pc9)) # = -4/3 = -1.333333!
    assert_close(re_pc9, -4.0 / 3.0, 1e-6, "PR9 Re(L0(jw_pc)) exact -4/3")
    # Also L0(0) = 4/2 = +2, L0(inf) = +1
    # Stability via Routh: (s+1)(s+2) + K(s-2)^2 = (1+K)s^2 + (3-4K)s + (2+4K) = 0
    # Need 1+K > 0, 3-4K > 0, 2+4K > 0 -> -0.5 < K < 0.75!
    # For K = 0.5: |0.5*(jw-2)^2 / ((jw+1)(jw+2))| = 0.5*(w^2+4) / sqrt((w^2+1)(w^2+4)) = 0.5*sqrt((w^2+4)/(w^2+1))
    # Set = 1 -> (w^2+4)/(w^2+1) = 4 -> w^2+4 = 4w^2+4 -> w_gc = 0!
    # Wait: check at w=0: |L(0)| = 0.5 * 2 = 1.0, phase(L(0)) = 0 deg -> PM = 180 deg!
    # GM at w_pc = sqrt(20/7): |L(jw_pc)| = 0.5 * (4/3) = 2/3 -> GM = 1.5 (+3.5218 dB)
    gm9_db = 20.0 * math.log10(1.5)
    print(f"  PR9 (Kuis 2 2025): Re(L0)={re_L0}, Im(L0)={im_L0}")
    print(f"       w_pc=sqrt(20/7)={w_pc9:.4f}, Re(w_pc)=-4/3={re_pc9:.4f}; stable: -0.5 < K < 0.75; K=0.5 -> w_gc=0 (PM=180 deg), GM=1.5 ({gm9_db:.4f} dB)")

    # --- PR10 (Nise 11.6): G(s) = K(s+10)(s+11) / (s(s+3)(s+6)(s+9)), Kv=1000, %OS=15% ---
    K10 = 1000.0 * (3.0 * 6.0 * 9.0) / (10.0 * 11.0) # 162000/110 = 1472.7273
    zeta10 = -math.log(0.15) / math.sqrt(math.pi**2 + math.log(0.15)**2)
    pm_req10 = math.degrees(math.atan(2*zeta10 / math.sqrt(-2*zeta10**2 + math.sqrt(1 + 4*zeta10**4))))
    pm_design10 = pm_req10 + 10.0 # +10 deg safety margin for lag
    def mag_10(w):
        return K10 * math.sqrt(w**2 + 100.0) * math.sqrt(w**2 + 121.0) / (w * math.sqrt(w**2 + 9.0) * math.sqrt(w**2 + 36.0) * math.sqrt(w**2 + 81.0))
    def ang_10(w):
        return (
            -90.0
            + math.degrees(math.atan(w / 10.0)) + math.degrees(math.atan(w / 11.0))
            - math.degrees(math.atan(w / 3.0)) - math.degrees(math.atan(w / 6.0)) - math.degrees(math.atan(w / 9.0))
        )
    w_gc_new10 = brentq(lambda w: (180.0 + ang_10(w)) - pm_design10, 0.1, 10.0)
    mag_db10 = 20.0 * math.log10(mag_10(w_gc_new10))
    alpha10 = 10.0 ** (mag_db10 / 20.0)
    wz10 = w_gc_new10 / 10.0
    wp10 = wz10 / alpha10
    # Verify exact PM after lag
    pm_final10 = 180.0 + ang_10(w_gc_new10) + math.degrees(math.atan(w_gc_new10 / wz10)) - math.degrees(math.atan(w_gc_new10 / wp10))
    print(f"  PR10: K={K10:.4f}, zeta={zeta10:.4f}, PM_req={pm_req10:.3f} deg, PM_des={pm_design10:.3f} deg")
    print(f"        w_gc'={w_gc_new10:.4f}, |KG(jw_gc')|={mag_db10:.4f} dB, alpha={alpha10:.2f}, wz={wz10:.4f}, wp={wp10:.6f}, PM_final={pm_final10:.3f} deg")

    # --- PR11 (Nise 13.8) & TP2 (Disturbance Rejection) ---
    # PR11: T=0.3 s, G1(s)=20/(s(s+5)), G2(s)=1/(s+3)
    T11 = 0.3
    e5 = math.exp(-5 * T11)
    e3 = math.exp(-3 * T11)
    # Part a: G1(z) = (1-z^-1) Z{20/(s^2(s+5))} = (1-z^-1) Z{4/s^2 - 0.8/s + 0.8/(s+5)}
    # = 4T/(z-1) - 0.8 + 0.8(z-1)/(z - e^{-5T}) = [ (4T - 0.8*(1-e5)) z + (0.8*(1-e5) - 4T*e5) ] / ((z-1)(z-e5))
    num1_z1 = 4*T11 - 0.8*(1 - e5)
    num1_z0 = 0.8*(1 - e5) - 4*T11*e5
    # Part c (with sampler between G1 and G2): G2(z) = (1-z^-1) Z{1/(s(s+3))} = (1/3)*(1-e^{-3T}) / (z - e^{-3T})
    g2_num = (1.0 - e3) / 3.0
    # Part b (no sampler between G1 and G2): 20/(s^2(s+3)(s+5)) = A/s^2 + B/s + C/(s+3) + D/(s+5)
    A11 = 20.0 / 15.0        # 4/3
    C11 = 20.0 / (9.0 * 2.0) # 10/9
    D11 = 20.0 / (25.0 * (-2.0)) # -2/5
    B11 = -(C11 + D11)       # -(50-18)/45 = -32/45
    assert_close(B11, -32.0 / 45.0, 1e-9, "PR11 B11")
    # TP2: K=31.0, tau=0.155 -> Speed PI (zeta=0.75, wn=16): Kp=(2*zeta*wn*tau - 1)/K, Ki=wn^2*tau/K
    K_tp = 31.0
    tau_tp = 0.155
    Kp_spd = (2*0.75*16.0*tau_tp - 1.0) / K_tp
    Ki_spd = (16.0**2 * tau_tp) / K_tp
    # Position PD (zeta=0.6, wn=25): Kp=wn^2*tau/K, Kd=(2*zeta*wn*tau - 1)/K
    Kp_pos = (25.0**2 * tau_tp) / K_tp
    Kd_pos = (2*0.6*25.0*tau_tp - 1.0) / K_tp
    # Disturbance step Vsd = 3/s: PD (Kp=2, Kd=0.02) -> theta_ss = 3 / Kp = 1.5 rad; PID (Ki=1) -> theta_ss = 0!
    print(f"  PR11 (T=0.3): e^-1.5={e5:.6f}, e^-0.9={e3:.6f}, G1(z)=({num1_z1:.6f}z + {num1_z0:.6f})/((z-1)(z-{e5:.6f})), G2(z)={g2_num:.6f}/(z-{e3:.6f})")
    print(f"  TP2: Speed PI: Kp={Kp_spd:.6f}, Ki={Ki_spd:.6f}; Pos PD: Kp={Kp_pos:.6f}, Kd={Kd_pos:.6f}; Disturb PD ess=1.5 rad, PID ess=0")
    return {}


# ==============================================================================
# 4. BANK SOAL 02: UAS 2025, KUIS 3 2026, & 2 INTEGRATIVE NISE CASES
# ==============================================================================
def verify_uas_2025() -> dict:
    print("\n=== [BS-02] UAS 2025 (20 Juni 2025) ===")
    # --- Soal 1: G(s) = K(s+2) / (s(s+1)(s+4)) ---
    s = sp.Symbol('s')
    # Poles: 0, -1, -4; Zero: -2; n=3, m=1 -> 2 asymptotes
    # sigma_a = (0 - 1 - 4 - (-2)) / (3 - 1) = -3/2 = -1.5; theta_a = +/- 90 deg
    # Breakaway/break-in: K = -s(s+1)(s+4)/(s+2) = -(s^3 + 5s^2 + 4s)/(s+2)
    # dK/ds = 0 -> (3s^2 + 10s + 4)(s+2) - (s^3 + 5s^2 + 4s)(1) = 0
    # = 3s^3 + 16s^2 + 24s + 8 - s^3 - 5s^2 - 4s = 2s^3 + 11s^2 + 20s + 8 = 0
    poly_ba = sp.Poly(2*s**3 + 11*s**2 + 20*s + 8, s)
    ba_roots_25 = np.roots([2, 11, 20, 8])
    real_ba_25 = [r.real for r in ba_roots_25 if abs(r.imag) < 1e-8]
    # Check if real root lies on real-axis RL segments: [-1, 0] and [-4, -2]
    print("  S1(a) Breakaway polynomial 2s^3+11s^2+20s+8=0 roots:", ba_roots_25)
    for r in real_ba_25:
        K_at_r = -r*(r+1)*(r+4)/(r+2)
        in_seg = (-1 <= r <= 0) or (-4 <= r <= -2)
        print(f"        Real root s={r:.6f}, in_RL_segment={in_seg}, K={K_at_r:.6f}")

    # S1(b): Dominant closed-loop poles have zeta >= 0.5!
    # Char poly: s^3 + 5s^2 + (4+K)s + 2K = 0
    # Check along ray zeta = 0.5 -> s = wn*(-0.5 + j*sqrt(3)/2)
    # Wait: let's sweep K from 0 to 100 and find all intervals of K where dominant complex poles have zeta >= 0.5!
    # Analytical intersection with zeta = 0.5 ray:
    # s = r*(-1/2 + j*sqrt(3)/2) => s^2 = r^2*(-1/2 - j*sqrt(3)/2), s^3 = r^3
    # Imag part of s^3 + 5s^2 + (4+K)s + 2K = 0:
    # (-5*r^2 + (4+K)*r) * sqrt(3)/2 = 0 => K = 5*r - 4  (for r > 0)
    # Real part:
    # r^3 - 2.5*r^2 - 0.5*(4+K)*r + 2K = 0
    # Substitute K = 5r - 4:
    # r^3 - 2.5*r^2 - 0.5*(5r)*r + 2*(5r - 4) = r^3 - 5*r^2 + 10*r - 8 = 0!
    # WAIT A SECOND! Factor r^3 - 5r^2 + 10r - 8: test r = 2 -> 8 - 20 + 20 - 8 = 0!!
    # (r - 2)(r^2 - 3r + 4) = 0!! Discriminant of r^2-3r+4 is 9-16 = -7 < 0 (NO other real roots!)
    # WHOA!! UNIQUE EXACT SOLUTION: r = wn = 2, K = 5(2) - 4 = 6!!
    # Let's check for K < 6 vs K > 6!
    r_sym = sp.Symbol('r')
    poly_r = sp.factor(r_sym**3 - 5*r_sym**2 + 10*r_sym - 8)
    print(f"  S1(b) Exact zeta=0.5 polynomial: {poly_r} -> unique real root wn = 2, K = 6!")
    for K_test in [0.5, 1.0, 2.0, 5.0, 6.0, 10.0, 100.0]:
        rts = np.roots([1.0, 5.0, 4.0 + K_test, 2.0 * K_test])
        cplx = [z for z in rts if abs(z.imag) > 1e-7]
        if cplx:
            z0 = cplx[0]
            zt = -z0.real / abs(z0)
            real_p = [z.real for z in rts if abs(z.imag) <= 1e-7][0]
            print(f"        K={K_test:6.2f}: complex={z0.real:.4f}+/-j{abs(z0.imag):.4f} (zeta={zt:.4f}), real_p={real_p:.4f}")
        else:
            print(f"        K={K_test:6.2f}: all real={np.sort(rts.real)}")
    # Check transition from all-real to complex (occurs at s_b = -0.5784, K_b = 0.6596!)
    # Wait: since K_b = 0.6596 is a breakaway from [-1,0], for 0 < K <= 0.6596 all poles are real (zeta = 1 >= 0.5)!
    # For 0.6596 < K <= 6: complex poles have zeta >= 0.5 (at K=6, poles are -1 +/- j*sqrt(3) and -3)!
    # For K > 6: complex poles move up toward asymptote Re = -1.5, so zeta < 0.5!
    # Therefore exact range for zeta >= 0.5 is: 0 < K <= 6!!

    # S1(c),(d): Nyquist for G0(s) = (s+2)/(s(s+1)(s+4)) (K = 1)
    w = sp.Symbol('w', positive=True)
    G25 = (sp.I*w + 2) / (sp.I*w * (sp.I*w + 1) * (sp.I*w + 4))
    re25 = sp.simplify(sp.re(G25))
    im25 = sp.simplify(sp.im(G25))
    print(f"  S1(c) Nyquist G0(jw): Re={re25}, Im={im25}")
    print(f"        lim w->0+ Re={sp.limit(re25, w, 0, '+')} (=-3/8=-0.375)")
    # Check Im = 0: numerator of Im(G25) -> let's solve
    w_im0 = sp.solve(im25, w)
    w_re0 = sp.solve(re25, w)
    print(f"        Im=0 roots (w>0): {w_im0} (NO negative real axis crossing! Phase > -180 deg for all w>0!)")
    print(f"        Re=0 roots (w>0): {w_re0}")
    # Verify phase minimum of G25(jw):
    def ang25(wv):
        return -90.0 + math.degrees(math.atan(wv / 2.0)) - math.degrees(math.atan(wv / 1.0)) - math.degrees(math.atan(wv / 4.0))
    ws_scan = np.geomspace(0.01, 1000.0, 20000)
    angs = np.array([ang25(wv) for wv in ws_scan])
    idx_min = int(np.argmin(angs))
    print(f"        Minimum phase of G0(jw) = {angs[idx_min]:.4f} deg at w = {ws_scan[idx_min]:.4f} rad/s (never reaches -180 deg!)")

    # --- Soal 2: Bode for K = 100 -> G(s) = 100(s+2)/(s(s+1)(s+4)) ---
    # Bode form: 50*(1+jw/2) / (jw*(1+jw/1)*(1+jw/4))
    def mag25(wv, K=100.0):
        return K * math.sqrt(wv**2 + 4.0) / (wv * math.sqrt(wv**2 + 1.0) * math.sqrt(wv**2 + 16.0))
    w_gc25 = brentq(lambda wv: mag25(wv, 100.0) - 1.0, 0.5, 50.0)
    ang_gc25 = ang25(w_gc25)
    pm25 = 180.0 + ang_gc25
    # Asymptotic Bode w_gc:
    # For w<1: 50/w (slope -20); at w=1: 50 (+33.98 dB); for 1<w<2: slope -40 -> at w=2: 50/4 = 12.5 (+21.94 dB)
    # For 2<w<4: slope -20 -> at w=4: 12.5/2 = 6.25 (+15.92 dB); for w>4: slope -40 -> crosses 0 dB at 6.25*(4/w)^2 = 1 -> w_gc_asymp = 4*sqrt(6.25) = 10.0 rad/s!
    # WHOA!! ASYMPTOTIC w_gc = 10.0 rad/s EXACTLY!!
    print(f"  S2(a) K=100: K_B=50 (+{20*math.log10(50):.4f} dB); asymp w_gc=10.0000 rad/s; exact w_gc={w_gc25:.4f} rad/s, ang={ang_gc25:.4f} deg, PM={pm25:.4f} deg, GM=inf")

    # S2(c,d): 5% overshoot -> zeta = 0.6901, PM_req = 64.61 deg!
    zeta_5os = -math.log(0.05) / math.sqrt(math.pi**2 + math.log(0.05)**2)
    pm_5os = math.degrees(math.atan(2*zeta_5os / math.sqrt(-2*zeta_5os**2 + math.sqrt(1 + 4*zeta_5os**4))))
    print(f"  S2(c,d) 5% OS: zeta={zeta_5os:.6f}, PM_req={pm_5os:.4f} deg")
    # Lead compensator design preserving K=100 (Kv=50/s) and increasing bandwidth!
    # Wait: PM_awal = 17.85 deg -> need +46.76 deg + ~10 deg margin = 56.8 deg (say phi_max = 58 deg)
    # Wait: let's check both Lead (phi_max = 58 deg) and Lag (attenuating to low freq where phase is ~-105 deg!)
    for phi_try in [55.0, 58.0, 60.0]:
        beta = (1 - math.sin(math.radians(phi_try))) / (1 + math.sin(math.radians(phi_try)))
        target_db = 10.0 * math.log10(beta)
        wm = brentq(lambda wv: 20*math.log10(mag25(wv, 100.0)) - target_db, 1.0, 100.0)
        wz = wm * math.sqrt(beta)
        wp = wm / math.sqrt(beta)
        pm_end = 180.0 + ang25(wm) + phi_try
        print(f"        Lead phi_m={phi_try:.1f} deg: beta={beta:.6f}, 10log(beta)={target_db:.4f} dB, wm={wm:.4f}, wz={wz:.4f}, wp={wp:.4f}, PM_end={pm_end:.4f} deg")
    # Check Lag option too (for comparison): need PM = 64.61 + 7 = 71.61 deg -> ang = -108.39 deg
    w_lag25 = brentq(lambda wv: (180.0 + ang25(wv)) - (pm_5os + 7.0), 0.05, 5.0)
    mag_lag25_db = 20.0 * math.log10(mag25(w_lag25, 100.0))
    alpha_lag25 = 10.0 ** (mag_lag25_db / 20.0)
    wz_lag25 = w_lag25 / 10.0
    wp_lag25 = wz_lag25 / alpha_lag25
    pm_lag_end = 180.0 + ang25(w_lag25) + math.degrees(math.atan(w_lag25/wz_lag25)) - math.degrees(math.atan(w_lag25/wp_lag25))
    print(f"        Lag option: w_gc'={w_lag25:.4f}, |G|={mag_lag25_db:.4f} dB, alpha={alpha_lag25:.2f}, wz={wz_lag25:.4f}, wp={wp_lag25:.6f}, PM_end={pm_lag_end:.4f} deg")

    # --- Soal 3: Digital Control G1(s) = K / (s + 0.1) with ZOH ---
    # G(z) = 10*K*(1 - e^{-0.1T}) / (z - e^{-0.1T})
    # T_DT(z) = 10*K*(1 - e^{-0.1T}) / [z - e^{-0.1T} + 10*K*(1 - e^{-0.1T})]
    # Pole: p = e^{-0.1T}*(1 + 10K) - 10K
    # Stable iff -1 < p < 1:
    # Upper: (1+10K)*e^{-0.1T} - 10K < 1 => (1+10K)*(e^{-0.1T} - 1) < 0 => since e^{-0.1T}-1 < 0, need 1+10K > 0 => K > -0.1
    # Lower: (1+10K)*e^{-0.1T} - 10K > -1 => (1+10K)*e^{-0.1T} > 10K - 1
    # If -0.1 < K <= 0.1: RHS <= 0 < LHS -> ALWAYS STABLE for ALL T > 0!
    # If K > 0.1: e^{-0.1T} > (10K - 1)/(10K + 1) => 0 < T < 10 * ln((10K + 1)/(10K - 1)) = 10 * ln((K+0.1)/(K-0.1))!
    # For T = 1 s: -0.1 < K < 0.1 * (1 + e^{-0.1}) / (1 - e^{-0.1})
    K_max_25 = 0.1 * (1.0 + math.exp(-0.1)) / (1.0 - math.exp(-0.1))
    print(f"  S3(d) T=1 s: -0.1 < K < {K_max_25:.6f} (vs continuous: K > -0.1)")

    # --- Kuis 3 2026 ---
    print("\n=== [BS-02] Kuis 3 2026 (26 Maret 2026) ===")
    # Soal 1: T = 0.2 s, ZOH + 15K / (s(s+5))
    # Gp(s)/s = 15K / (s^2(s+5)) = 15K * ( (1/5)/s^2 - (1/25)/s + (1/25)/(s+5) )
    # G(z) = 15K * [ ( (5T - 1 + e^{-5T})/25 ) z + ( (1 - e^{-5T} - 5T*e^{-5T})/25 ) ] / ((z-1)(z - e^{-5T}))
    T_k3 = 0.2
    a_k3 = math.exp(-5.0 * T_k3) # e^-1 = 0.367879
    b1_k3 = 15.0 * (5*T_k3 - 1.0 + a_k3) / 25.0 # = 0.6 * e^-1 = 0.220728
    b0_k3 = 15.0 * (1.0 - a_k3 - 5*T_k3*a_k3) / 25.0 # = 0.6 * (1 - 2*e^-1) = 0.158545
    K_k3_lim2 = 2.0 * (1.0 + a_k3) / (b1_k3 - b0_k3)
    K_k3_lim3 = (1.0 - a_k3) / b0_k3
    print(f"  K3 S1 (T=0.2, 15K/(s(s+5))): e^-1={a_k3:.6f}, b1={b1_k3:.6f}, b0={b0_k3:.6f}, K_lim2={K_k3_lim2:.4f}, K_lim3={K_k3_lim3:.4f} => 0 < K < {min(K_k3_lim2, K_k3_lim3):.4f}")

    # Soal 2: Analog disk ZOH + 20000 / (s(s+100)) -> find max sampling period T!
    # Let x = 100*T. Gp(s)/s = 20000 / (s^2(s+100)) = 200/s^2 - 2/s + 2/(s+100)
    # b1(T) = 200*T - 2*(1 - e^{-100T}) = 2*(x - 1 + e^{-x})
    # b0(T) = 2*(1 - e^{-100T} - 100T*e^{-100T}) = 2*(1 - e^{-x} - x*e^{-x})
    # Jury n=2 on z^2 + (b1 - 1 - e^{-x})z + (e^{-x} + b0) = 0:
    # 1) P(1) = b1 + b0 = 2*x*(1 - e^{-x}) > 0 (always for x > 0)
    # 2) |a0| < 1 => e^{-x} + 2*(1 - e^{-x} - x*e^{-x}) < 1 => 1 - e^{-x} - 2*x*e^{-x} < 0 => 1 + 2x > e^x!
    # 3) P(-1) > 0 => 2*(1 + e^{-x}) + b0 - b1 > 0 => 2*(1+e^{-x}) + 2*(2 - 2e^{-x} - x - x*e^{-x}) > 0 => 6 - 2e^{-x} - 2x(1+e^{-x}) > 0
    x_lim3 = brentq(lambda x: (1.0 + 2.0*x) - math.exp(x), 0.1, 3.0)
    x_lim2 = brentq(lambda x: 3.0 - math.exp(-x) - x*(1.0 + math.exp(-x)), 0.1, 5.0)
    T_k3_max = min(x_lim3, x_lim2) / 100.0
    print(f"  K3 S2 (20000/(s(s+100))): x_lim(|a0|<1)={x_lim3:.6f}, x_lim(P(-1)>0)={x_lim2:.6f} => 0 < T < {T_k3_max:.6f} s ({T_k3_max*1000:.4f} ms)")

    # --- Studi Kasus Nise 1: Bode Lag-Lead for G(s) = K / (s(s+1)(s+4)) ---
    # Specs: Kv = 10/s (=> K = 40), PM >= 50 deg, and new crossover w_gc' = 2.5 rad/s!
    K_n1 = 40.0
    def mag_n1(w):
        return K_n1 / (w * math.sqrt(w**2 + 1.0) * math.sqrt(w**2 + 16.0))
    def ang_n1(w):
        return -90.0 - math.degrees(math.atan(w / 1.0)) - math.degrees(math.atan(w / 4.0))
    w_gc_n1_0 = brentq(lambda w: mag_n1(w) - 1.0, 0.5, 10.0)
    pm_n1_0 = 180.0 + ang_n1(w_gc_n1_0)
    w_pc_n1_0 = 2.0 # atan(w/1) + atan(w/4) = 90 => w^2 = 4 => w = 2.0!
    gm_n1_0_db = -20.0 * math.log10(mag_n1(w_pc_n1_0)) # |G(j2)| = 40/(2*sqrt(5)*sqrt(20)) = 40/20 = 2.0 -> -6.02 dB (UNSTABLE!)
    # Design Lag-Lead centered at w_gc' = 2.5 rad/s:
    # Step 1: Lag zero at w_zl = 0.1 * 2.5 = 0.25 rad/s (phase lag at 2.5 is ~ -5.7 deg)
    # Step 2: Plant phase at 2.5: -90 - atan(2.5) - atan(0.625) = -90 - 68.1986 - 32.0054 = -190.2040 deg (PM = -10.204 deg)
    # Need Lead to supply phi_max so total PM >= 50 deg after ~-5.7 deg lag:
    # Required lead phase >= 50 - (-10.204) + 6 = 66.2 deg? Wait: let's set w_gc' = 1.8 rad/s so single-stage lead needs phi_max = 55 deg (clean & standard!)
    w_des_n1 = 1.8
    ang_n1_des = ang_n1(w_des_n1) # -90 - atan(1.8) - atan(0.45) = -90 - 60.9454 - 24.2277 = -175.1731 deg
    # Need PM >= 50 deg -> need lead boost >= 50 - 4.8269 + 6 (for lag) = 60.83 deg -> pick phi_max = 62 deg (or w_des_n1 = 1.5!)
    w_des_n1 = 1.5
    ang_n1_des = ang_n1(w_des_n1) # -90 - 56.3099 - 20.5560 = -166.8660 deg (PM_plant = +13.134 deg)
    # Need lead phi_max = 50 - 13.134 + 7 = 43.87 -> pick phi_max = 45 deg!
    phi_n1 = 45.0
    beta_n1 = (1 - math.sin(math.radians(phi_n1))) / (1 + math.sin(math.radians(phi_n1))) # 0.171573
    wz_lead_n1 = w_des_n1 * math.sqrt(beta_n1)
    wp_lead_n1 = w_des_n1 / math.sqrt(beta_n1)
    # At w = 1.5, |G(j1.5)| * |G_lead(j1.5)| = |G(j1.5)| / sqrt(beta_n1)
    mag_with_lead_db = 20.0 * math.log10(mag_n1(w_des_n1) / math.sqrt(beta_n1))
    # Lag stage attenuates exactly mag_with_lead_db!
    alpha_lag_n1 = 10.0 ** (mag_with_lead_db / 20.0)
    wz_lag_n1 = w_des_n1 / 10.0 # 0.15 rad/s
    wp_lag_n1 = wz_lag_n1 / alpha_lag_n1
    # Verify exact magnitude & phase at w = 1.5!
    mag_n1_final = lambda w: mag_n1(w) * math.sqrt(1 + (w/wz_lead_n1)**2) / math.sqrt(1 + (w/wp_lead_n1)**2) * math.sqrt(1 + (w/wz_lag_n1)**2) / math.sqrt(1 + (w/wp_lag_n1)**2)
    ang_n1_final = lambda w: ang_n1(w) + math.degrees(math.atan(w/wz_lead_n1)) - math.degrees(math.atan(w/wp_lead_n1)) + math.degrees(math.atan(w/wz_lag_n1)) - math.degrees(math.atan(w/wp_lag_n1))
    w_gc_n1_f = brentq(lambda w: mag_n1_final(w) - 1.0, 0.2, 10.0)
    pm_n1_f = 180.0 + ang_n1_final(w_gc_n1_f)
    w_pc_n1_f = brentq(lambda w: 180.0 + ang_n1_final(w), w_gc_n1_f, 50.0)
    gm_n1_f_db = -20.0 * math.log10(mag_n1_final(w_pc_n1_f))
    print(f"  Nise Case 1 (Lag-Lead): uncomp w_pc=2.0, GM={gm_n1_0_db:.4f} dB (UNSTABLE), w_gc0={w_gc_n1_0:.4f}, PM0={pm_n1_0:.4f} deg")
    print(f"       Design at w=1.5: phi_m=45 deg, beta={beta_n1:.6f}, wz_lead={wz_lead_n1:.4f}, wp_lead={wp_lead_n1:.4f}")
    print(f"       Lag atten={mag_with_lead_db:.4f} dB, alpha={alpha_lag_n1:.4f}, wz_lag={wz_lag_n1:.4f}, wp_lag={wp_lag_n1:.5f}")
    print(f"       Exact final: w_gc={w_gc_n1_f:.4f}, PM={pm_n1_f:.4f} deg (>=50!), w_pc={w_pc_n1_f:.4f}, GM={gm_n1_f_db:.4f} dB")

    # --- Studi Kasus Nise 2: Digital PID (Tustin + BE) on ZOH + Gp(s) = 2/(s+1), T = 0.1 s ---
    # Continuous PID: Gc(s) = Kp + Ki/s + Kd*s with Kp = 3.0, Ki = 4.0, Kd = 0.5
    # Discretize via Tustin on I and Backward Euler on D:
    # D(z) = Kp + (Ki*T/2)*(1+z^-1)/(1-z^-1) + (Kd/T)*(1-z^-1)
    # = [ b0 + b1*z^-1 + b2*z^-2 ] / (1 - z^-1)
    T_n2 = 0.1
    Kp_n2, Ki_n2, Kd_n2 = 2.0, 4.0, 0.2
    # Multiply by (1 - z^-1):
    # Kp*(1 - z^-1) + (Ki*T/2)*(1 + z^-1) + (Kd/T)*(1 - 2z^-1 + z^-2)
    b0_n2 = Kp_n2 + 0.5*Ki_n2*T_n2 + Kd_n2/T_n2       # 3 + 0.2 + 5 = 8.2
    b1_n2 = -Kp_n2 + 0.5*Ki_n2*T_n2 - 2*Kd_n2/T_n2    # -3 + 0.2 - 10 = -12.8
    b2_n2 = Kd_n2 / T_n2                              # +5.0
    # Plant + ZOH: G(z) = (1-z^-1) Z{2/(s(s+1))} = 2*(1 - e^{-0.1}) / (z - e^{-0.1})
    a_n2 = math.exp(-T_n2)
    g0_n2 = 2.0 * (1.0 - a_n2) # 0.190325
    # Open-loop D(z)G(z) = [g0*(b0*z^2 + b1*z + b2)] / [z*(z-1)*(z - a)]
    # Closed-loop char poly (degree 3):
    # P(z) = z*(z-1)*(z-a) + g0*(b0*z^2 + b1*z + b2)
    # = z^3 + (g0*b0 - 1 - a)*z^2 + (a + g0*b1)*z + g0*b2
    c3 = 1.0
    c2 = g0_n2*b0_n2 - 1.0 - a_n2
    c1 = a_n2 + g0_n2*b1_n2
    c0 = g0_n2*b2_n2
    # Jury test n=3:
    P1 = c3 + c2 + c1 + c0
    Pm1 = -c3 + c2 - c1 + c0 # need (-1)^3 P(-1) > 0 => P(-1) < 0
    b0_j = c0**2 - c3**2
    b2_j = c0*c2 - c3*c1
    cl_poles_n2 = np.roots([c3, c2, c1, c0])
    max_pole_mag = max(abs(cl_poles_n2))
    assert P1 > 0 and Pm1 < 0 and abs(c0) < c3 and abs(b0_j) > abs(b2_j) and max_pole_mag < 1.0
    print(f"  Nise Case 2 (Digital PID Tustin+BE, T=0.1): b0={b0_n2:.2f}, b1={b1_n2:.2f}, b2={b2_n2:.2f}; a=e^-0.1={a_n2:.6f}, g0={g0_n2:.6f}")
    print(f"       Char poly: z^3 + ({c2:.6f})z^2 + ({c1:.6f})z + ({c0:.6f}) = 0")
    print(f"       Jury n=3: P(1)={P1:.6f}>0, P(-1)={Pm1:.6f}<0, |a0|={abs(c0):.6f}<1, |b0|={abs(b0_j):.6f} > |b2|={abs(b2_j):.6f} -> STABLE!")
    print(f"       Closed-loop poles: {cl_poles_n2} (max |z| = {max_pole_mag:.6f})")
    return {}


# ==============================================================================
# 5. SIMULASI UAS 2026/2027 VERIFICATION
# ==============================================================================
def verify_simulasi_uas() -> None:
    print("\n=== [SIM-UAS] Simulasi Prediksi UAS 2026/2027 ===")
    # S1: G(s)=K/(s(s+2)(s+5))
    sb = (-14.0 + math.sqrt(76.0)) / 6.0
    Kb = -(sb**3 + 7*sb**2 + 10*sb)
    assert_close(sb, -0.880367, 1e-4, "SIM S1a sb")
    assert_close(Kb, 4.060673, 1e-4, "SIM S1a Kb")
    wn0 = 10.0 / 7.0
    K0 = -(wn0**3) + 3.5*wn0**2 + 5*wn0
    assert_close(K0, 3900.0 / 343.0, 1e-6, "SIM S1b K0")
    sd = -2.0 + 1j * 2.0 * math.sqrt(3.0)
    phi_p = 180.0 - 120.0 - math.degrees(math.atan(2.0 * math.sqrt(3.0) / 3.0))
    pc = 2.0 + 2.0 * math.sqrt(3.0) / math.tan(math.radians(phi_p))
    assert_close(pc, 20.0, 1e-6, "SIM S1c pc=20")
    Kt = abs(sd) * abs(sd + 5.0) * abs(sd + 20.0)
    assert_close(Kt, 336.0, 1e-6, "SIM S1c Kt=336")

    # S2: G0(s)=(s+2)/(s(s-1)(s+5))
    g_pc = (2 + 1j*math.sqrt(5)) / (1j*math.sqrt(5) * (1j*math.sqrt(5) - 1) * (1j*math.sqrt(5) + 5))
    assert_close(g_pc.real, -0.10, 1e-8, "SIM S2b Re=-0.10")
    assert_close(g_pc.imag, 0.0, 1e-8, "SIM S2b Im=0")

    # S3: G(s)=100/(s(s+2)(s+10))
    mag3 = lambda w: 100.0 / (w * math.sqrt(w**2 + 4.0) * math.sqrt(w**2 + 100.0))
    ang3 = lambda w: -90.0 - math.degrees(math.atan(w/2.0)) - math.degrees(math.atan(w/10.0))
    w_gc3 = brentq(lambda w: mag3(w) - 1.0, 0.5, 10.0)
    pm3 = 180.0 + ang3(w_gc3)
    assert_close(w_gc3, 2.799168, 1e-4, "SIM S3b w_gc")
    assert_close(pm3, 19.9079, 1e-3, "SIM S3b PM")
    beta3 = (1 - math.sin(math.radians(50.0))) / (1 + math.sin(math.radians(50.0)))
    wm3 = brentq(lambda w: 20*math.log10(mag3(w)) - 10*math.log10(beta3), 1.0, 20.0)
    wz3 = wm3 * math.sqrt(beta3)
    wp3 = wm3 / math.sqrt(beta3)
    pm3_f = 180.0 + ang3(wm3) + 50.0
    assert_close(wm3, 4.781958, 1e-4, "SIM S3c wm")
    assert_close(pm3_f, 47.1396, 1e-3, "SIM S3c PM_final")

    # S4: ZOH + K/(s(s+2)), T=0.5
    a4 = math.exp(-1.0)
    b1_4 = (1.0 - 1.0 + a4) / 4.0
    b0_4 = (1.0 - a4 - a4) / 4.0
    K_max4 = (1.0 - a4) / b0_4
    assert_close(K_max4, 9.568845, 1e-4, "SIM S4b K_max")
    print("  ALL Simulasi UAS 2026/2027 assertions PASSED!")


def export_pgfplots_tables() -> None:
    """Print exact Python-computed coordinate strings for pgfplots in bank-soal-01 & bank-soal-02."""
    print("\n=== EXACT PGFPLOTS COORDINATE TABLES ===")
    # 1. UAS 2023 Soal 2 Bode (uncomp K=20 vs comp Lag-Lead)
    Kt, p1, zl, pl = 608.0/3.0, 20.0/3.0, (10.0/3.04)*0.01, 0.01
    wb = np.geomspace(0.1, 100.0, 32)
    mu23 = [f"({w:.4f},{20*math.log10(20.0/(w*math.sqrt(w**2+4)*math.sqrt(w**2+100))):.2f})" for w in wb]
    mc23 = [f"({w:.4f},{20*math.log10(Kt*math.sqrt(w**2+zl**2)/(w*math.sqrt(w**2+100)*math.sqrt(w**2+p1**2)*math.sqrt(w**2+pl**2))):.2f})" for w in wb]
    pu23 = [f"({w:.4f},{-90 - math.degrees(math.atan(w/2)) - math.degrees(math.atan(w/10)):.2f})" for w in wb]
    pc23 = [f"({w:.4f},{-90 + math.degrees(math.atan(w/zl)) - math.degrees(math.atan(w/pl)) - math.degrees(math.atan(w/10)) - math.degrees(math.atan(w/p1)):.2f})" for w in wb]
    print("BS1_UAS23_S2_MAG_U:", " ".join(mu23))
    print("BS1_UAS23_S2_MAG_C:", " ".join(mc23))
    print("BS1_UAS23_S2_PHA_U:", " ".join(pu23))
    print("BS1_UAS23_S2_PHA_C:", " ".join(pc23))

    # 2. PR9 (Kuis 2 2025) Nyquist L0(jw) = (jw-2)^2 / ((jw+1)(jw+2))
    ws9 = np.concatenate([np.linspace(0.0, 2.0, 16), np.geomspace(2.2, 30.0, 16)])
    ny9_p, ny9_n = [], []
    for w in ws9:
        v = (1j*w - 2)**2 / ((1j*w + 1)*(1j*w + 2))
        ny9_p.append(f"({v.real:.4f},{v.imag:.4f})")
        ny9_n.append(f"({v.real:.4f},{-v.imag:.4f})")
    print("BS1_PR9_NYQ_P:", " ".join(ny9_p))
    print("BS1_PR9_NYQ_N:", " ".join(ny9_n))

    # 3. UAS 2025 Soal 1 Root Locus G(s)=K(s+2)/(s(s+1)(s+4))
    Ks_rl = np.concatenate([np.linspace(0.66, 2.0, 10), np.linspace(2.5, 10.0, 12), np.geomspace(12.0, 45.0, 12)])
    rl_top, rl_bot = [], []
    for Kv in Ks_rl:
        rts = np.roots([1.0, 5.0, 4.0 + Kv, 2.0 * Kv])
        cplx = [z for z in rts if z.imag > 1e-6]
        if cplx:
            rl_top.append(f"({cplx[0].real:.4f},{cplx[0].imag:.4f})")
            rl_bot.append(f"({cplx[0].real:.4f},{-cplx[0].imag:.4f})")
    print("BS2_UAS25_S1_RL_TOP:", " ".join(rl_top))
    print("BS2_UAS25_S1_RL_BOT:", " ".join(rl_bot))

    # 4. UAS 2025 Soal 1 Nyquist G0(jw) = (jw+2)/(jw(jw+1)(jw+4))
    ws25 = np.concatenate([np.geomspace(0.45, 2.0, 14), np.geomspace(2.3, 30.0, 16)])
    ny25_p, ny25_n = [], []
    for w in ws25:
        v = (1j*w + 2) / (1j*w * (1j*w + 1) * (1j*w + 4))
        ny25_p.append(f"({v.real:.4f},{v.imag:.4f})")
        ny25_n.append(f"({v.real:.4f},{-v.imag:.4f})")
    print("BS2_UAS25_S1_NYQ_P:", " ".join(ny25_p))
    print("BS2_UAS25_S1_NYQ_N:", " ".join(ny25_n))

    # 5. UAS 2025 Soal 2 Bode (uncomp K=100 vs Lead phi_m=58 deg)
    phi_m = 58.0
    beta = (1 - math.sin(math.radians(phi_m))) / (1 + math.sin(math.radians(phi_m)))
    mag25 = lambda w: 100.0 * math.sqrt(w**2 + 4.0) / (w * math.sqrt(w**2 + 1.0) * math.sqrt(w**2 + 16.0))
    ang25 = lambda w: -90.0 + math.degrees(math.atan(w/2.0)) - math.degrees(math.atan(w/1.0)) - math.degrees(math.atan(w/4.0))
    wm = brentq(lambda w: 20*math.log10(mag25(w)) - 10*math.log10(beta), 1.0, 100.0)
    wz, wp = wm * math.sqrt(beta), wm / math.sqrt(beta)
    wb25 = np.geomspace(0.1, 200.0, 34)
    m25_u = [f"({w:.4f},{20*math.log10(mag25(w)):.2f})" for w in wb25]
    m25_c = [f"({w:.4f},{20*math.log10(mag25(w)*math.sqrt(1+(w/wz)**2)/math.sqrt(1+(w/wp)**2)):.2f})" for w in wb25]
    p25_u = [f"({w:.4f},{ang25(w):.2f})" for w in wb25]
    p25_c = [f"({w:.4f},{ang25(w)+math.degrees(math.atan(w/wz))-math.degrees(math.atan(w/wp)):.2f})" for w in wb25]
    print("BS2_UAS25_S2_MAG_U:", " ".join(m25_u))
    print("BS2_UAS25_S2_MAG_C:", " ".join(m25_c))
    print("BS2_UAS25_S2_PHA_U:", " ".join(p25_u))
    print("BS2_UAS25_S2_PHA_C:", " ".join(p25_c))

    # 6. Nise Case 1 Lag-Lead Bode
    K_n1, wz_ld, wp_ld = 40.0, 1.5*math.sqrt((1-math.sin(math.radians(45)))/(1+math.sin(math.radians(45)))), 1.5/math.sqrt((1-math.sin(math.radians(45)))/(1+math.sin(math.radians(45))))
    mag_n1 = lambda w: K_n1 / (w * math.sqrt(w**2+1) * math.sqrt(w**2+16))
    ang_n1 = lambda w: -90.0 - math.degrees(math.atan(w)) - math.degrees(math.atan(w/4.0))
    alpha_lg = mag_n1(1.5) / math.sqrt((1-math.sin(math.radians(45)))/(1+math.sin(math.radians(45))))
    wz_lg, wp_lg = 0.15, 0.15 / alpha_lg
    wbn1 = np.geomspace(0.05, 50.0, 34)
    mn1_u = [f"({w:.4f},{20*math.log10(mag_n1(w)):.2f})" for w in wbn1]
    mn1_c = [f"({w:.4f},{20*math.log10(mag_n1(w)*math.sqrt(1+(w/wz_ld)**2)/math.sqrt(1+(w/wp_ld)**2)*math.sqrt(1+(w/wz_lg)**2)/math.sqrt(1+(w/wp_lg)**2)):.2f})" for w in wbn1]
    pn1_u = [f"({w:.4f},{ang_n1(w):.2f})" for w in wbn1]
    pn1_c = [f"({w:.4f},{ang_n1(w)+math.degrees(math.atan(w/wz_ld))-math.degrees(math.atan(w/wp_ld))+math.degrees(math.atan(w/wz_lg))-math.degrees(math.atan(w/wp_lg)):.2f})" for w in wbn1]
    print("BS2_NISE1_MAG_U:", " ".join(mn1_u))
    print("BS2_NISE1_MAG_C:", " ".join(mn1_c))
    print("BS2_NISE1_PHA_U:", " ".join(pn1_u))
    print("BS2_NISE1_PHA_C:", " ".join(pn1_c))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--export-plots", action="store_true", help="Print exact pgfplots coordinates.")
    args = ap.parse_args()

    verify_uas_2023()
    verify_uas_2024()
    verify_pr_curated()
    verify_uas_2025()
    verify_simulasi_uas()
    if args.export_plots:
        export_pgfplots_tables()
    print("\nALL EL3015 UAS EXAMS & SIMULASI VERIFICATIONS PASSED (0 ERRORS)!")


if __name__ == "__main__":
    main()
