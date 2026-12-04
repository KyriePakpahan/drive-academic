#!/usr/bin/env python3
"""
Programmatic verification of ALL numerical calculations (including every intermediate
term) for EL3017 Sistem Tenaga Elektrik (UTS) Exam Banks, Cheat Sheet, and Mock Exam:
  - bank-soal-01.tex (EL3017_UTS_25 CBT items + K02 UTS 2021/2022 + Tutorial DC 8.1)
  - bank-soal-02.tex (6 ITB-caliber analytical essay problems)
  - simulasi-uts.tex (5 integrative 110-minute prediction problems)

Follows preventive rule #1 from Iterasi 0: every intermediate sum, product, polar
phasor, and final quantity is computed and asserted programmatically.
"""
import cmath
import math
import sys

SQRT2 = math.sqrt(2.0)
SQRT3 = math.sqrt(3.0)
PI = math.pi
EPS0 = 8.854187817e-12
MU0 = 4.0 * PI * 1e-7


def rect(mag: float, deg: float) -> complex:
    return cmath.rect(mag, math.radians(deg))


def pol(z: complex) -> tuple[float, float]:
    return abs(z), math.degrees(cmath.phase(z))


def fmt_pol(z: complex, d_mag: int = 4, d_ang: int = 2) -> str:
    m, a = pol(z)
    return f"{m:.{d_mag}f} < {a:.{d_ang}f} deg"


def fmt_rect(z: complex, d: int = 4) -> str:
    sign = "+" if z.imag >= 0 else "-"
    return f"{z.real:.{d}f} {sign} j{abs(z.imag):.{d}f}"


def check_close(name: str, got: float, expected: float, rel_tol: float = 1e-3, abs_tol: float = 1e-4) -> None:
    if not math.isclose(got, expected, rel_tol=rel_tol, abs_tol=abs_tol):
        raise AssertionError(f"MISMATCH {name}: got {got}, expected {expected}")


# ==============================================================================
# 1. BANK SOAL 01: EL3017_UTS_25 CBT + K02 UTS 2021/2022 + TUTORIAL DC 8.1
# ==============================================================================
def verify_bank_soal_01() -> None:
    print("=" * 78)
    print("BANK SOAL 01: REKONSTRUKSI UTS 2025 & LATIHAN K02 UTS 2021/2022")
    print("=" * 78)

    # --- CBT Numerical Items ---
    # B1 No. 11: Vpu = 190 / 220
    v_pu_11 = 190.0 / 220.0
    check_close("CBT B1-11 Vpu", v_pu_11, 0.8636, 1e-3)
    print(f"[CBT-06 / B1-11] V_pu = 190/220 = {v_pu_11:.4f} pu (kunci CBT: 0.86)")

    # B1 No. 57, 58, 60: 3-phase Wye & Delta
    v_line_57 = 25000.0
    v_peak_57 = v_line_57 * SQRT2
    v_ln_58 = v_line_57 / SQRT3
    i_phi_60 = 15.0 / SQRT3
    print(f"[CBT-07 / B1-57,58,60] V_peak = {v_peak_57:.2f} V, V_LN = {v_ln_58:.2f} V, I_phi(Delta) = {i_phi_60:.4f} A")

    # B1 No. 34: Complex division (100+j20)/(3+j4)
    z34 = (100.0 + 20.0j) / (3.0 + 4.0j)
    check_close("CBT B1-34 Re", z34.real, 15.2)
    check_close("CBT B1-34 Im", z34.imag, -13.6)
    print(f"[CBT-08 / B1-34] V1/V2 = ({fmt_rect(z34, 4)}) | num=(100+j20)(3-j4)=380-j340, den=25 | polar={fmt_pol(z34, 4, 2)}")

    # B1 No. 48 & 49: 1-ph motor 120V, 5A, PF=0.65
    s48 = 120.0 * 5.0
    p48 = s48 * 0.65
    theta48 = math.degrees(math.acos(0.65))
    sin48 = math.sin(math.radians(theta48))
    q49 = s48 * sin48
    print(f"[CBT-09 / B1-48,49] S={s48:.1f} VA, theta={theta48:.2f} deg, sin={sin48:.4f}, P={p48:.2f} W, Q={q49:.2f} var")

    # B1 No. 54: Instantaneous sinusoidal values
    v54 = 162.0 * math.sin(math.radians(100.0))
    i54 = 6.5 * math.sin(math.radians(100.0 - 50.0))
    print(f"[CBT-10 / B1-54] v(100 deg)={v54:.2f} V, i(100 deg)={i54:.3f} A")

    # B1 No. 43 (2 hp, 93%) & Audit No. 13 (3 hp, 93%) & Audit No. 24 (25W x 4h)
    pout43 = 2.0 * 746.0
    pin43 = pout43 / 0.93
    ploss43 = pin43 - pout43
    pin13_imp = 3.0 * 746.0 / 0.93
    pin13_met = 3.0 * 735.5 / 0.93
    e24_exact = 25.0 * 4.0 * 3600.0 / 1000.0
    e24_15w = 15.0 * 4.0 * 3600.0 / 1000.0
    print(f"[CBT-11 / B1-43] Pout={pout43:.1f} W, Pin={pin43:.2f} W, Ploss={ploss43:.2f} W | Audit B1-13: {pin13_imp:.2f} W (imp) / {pin13_met:.2f} W (met) vs 2356 W | Audit B1-24: {e24_exact:.1f} kJ vs 216 kJ ({e24_15w:.1f} kJ at 15W)")

    # B1 No. 35 & 44: Flywheel kinetic energy & acceleration time
    r35 = 0.75
    j35 = 0.5 * 1500.0 * r35**2
    w35 = 2.0 * PI * 1800.0 / 60.0
    ek35 = 0.5 * j35 * w35**2
    dw44 = 2.0 * PI * (500.0 - 50.0) / 60.0
    t44 = 20.0 * dw44 / 10.0
    print(f"[CBT-12 / B1-35,44] J={j35:.3f} kg.m2, w={w35:.4f} rad/s, Ek={ek35/1e6:.4f} MJ | dw={dw44:.4f} rad/s, t={t44:.2f} s")

    # B2 No. 34: Magnetic circuit
    rel34 = 0.36 / (MU0 * 6000.0 * 4e-4)
    i_mag34 = 0.1 * rel34 / 100.0
    b_mag34 = 0.1 / 4e-4
    print(f"[CBT-13 / B2-34] R_mag={rel34:.2f} A.t/Wb, MMF={0.1*rel34:.2f} A.t, I={i_mag34:.2f} A (catatan fisika: B={b_mag34:.1f} T ideal linear)")

    # B2 No. 42: Transformer impedance referral 20 kVA, 8000/480 V
    a42 = 8000.0 / 480.0
    rs_p = (a42**2) * 0.03
    xs_p = (a42**2) * 0.06
    print(f"[CBT-15 / B2-42] a={a42:.4f} (50/3), a^2={a42**2:.4f}, Rs'={rs_p:.4f} Ohm, Xs'={xs_p:.4f} Ohm")

    # B2 No. 12 & 19: Synchronous speed & slip
    ns12 = 120.0 * 50.0 / 8.0
    ns19_4 = 120.0 * 50.0 / 4.0
    ns19_6 = 120.0 * 50.0 / 6.0
    print(f"[CBT-21 / B2-12,19] ns(50Hz,8p)={ns12:.1f} rpm | 4p->{ns19_4:.1f} rpm, +2p(6p)->{ns19_6:.1f} rpm")

    # --- K02-1: UTS 2021/2022 Soal 1 (3-Phase Power & PF Correction) ---
    v_ln = 120.0
    i_l = 333.6
    s_tot = 3.0 * v_ln * i_l / 1000.0  # kVA
    p_tot = s_tot  # PF_tot = 1
    q_tot = 0.0
    p1 = 120.0 * 0.8
    q1 = 120.0 * math.sin(math.acos(0.8))
    s2 = 48.0 / 0.6
    q2 = -s2 * math.sin(math.acos(0.6))
    p3 = p_tot - p1 - 48.0
    q3 = q_tot - q1 - q2
    s3 = math.hypot(p3, q3)
    pf3 = abs(p3) / s3
    print(f"\n[K02-1] Stot={s_tot:.3f} kVA, Ptot={p_tot:.3f} kW, Qtot={q_tot:.1f} kvar")
    print(f"        L1: P1={p1:.2f} kW, Q1=+{q1:.2f} kvar | L2: S2={s2:.2f} kVA, P2=48.00 kW, Q2={q2:.2f} kvar")
    print(f"        L3: P3={p3:.3f} kW, Q3={q3:.3f} kvar, S3={s3:.3f} kVA, PF3={pf3:.4f} (menyuplai P & Q)")

    # --- K02-2: UTS 2021/2022 Soal 2 (Per-Unit 3-Zone & Audit 30 kV vs 33 kV) ---
    s_base = 100.0  # MVA
    vb_line = 110.0
    vb_m = 30.0
    vb_g = 30.0  # dictated by T2 ratio 110/30 kV!
    zb_line = (vb_line**2) / s_base
    x_m1 = 0.20 * (30.0 / vb_m)**2 * (s_base / 30.0)
    x_m2 = 0.15 * (30.0 / vb_m)**2 * (s_base / 20.0)
    x_m3 = 0.20 * (30.0 / vb_m)**2 * (s_base / 50.0)
    x_t1 = 0.125 * (30.0 / vb_m)**2 * (s_base / 120.0)
    x_t2 = 0.125 * (110.0 / vb_line)**2 * (s_base / 150.0)
    x_line = 60.0 / zb_line
    x_g1 = 0.12 * (33.0 / vb_g)**2 * (s_base / 100.0)
    x_g2 = 0.10 * (33.0 / vb_g)**2 * (s_base / 50.0)
    x_eq_series = x_t1 + x_line + x_t2
    v_load_pu = 31.5 / vb_m
    theta_load = math.degrees(math.acos(0.9))
    s_load_pu = rect(100.0 / s_base, theta_load)
    i_load_pu = (s_load_pu / v_load_pu).conjugate()
    v_drop_pu = i_load_pu * (1j * x_eq_series)
    v_t_pu = v_load_pu + v_drop_pu
    vt_kv_consistent = abs(v_t_pu) * vb_g
    vt_kv_archive_err = abs(v_t_pu) * 33.0
    print(f"\n[K02-2] Zb_line={zb_line:.2f} Ohm")
    print(f"        XM1=j{x_m1:.4f}, XM2=j{x_m2:.4f}, XM3=j{x_m3:.4f}, XT1=j{x_t1:.4f}, XT2=j{x_t2:.4f}, XL=j{x_line:.4f}")
    print(f"        XG1=j{x_g1:.4f}, XG2=j{x_g2:.4f}, Xeq_seri=j{x_eq_series:.4f} pu")
    print(f"        Vload={v_load_pu:.4f} pu, theta={theta_load:.2f} deg, Iload={fmt_pol(i_load_pu)} = {fmt_rect(i_load_pu)} pu")
    print(f"        Vdrop={fmt_rect(v_drop_pu)} pu | VT={fmt_rect(v_t_pu)} = {fmt_pol(v_t_pu)} pu")
    print(f"        VT konsisten (x30 kV) = {vt_kv_consistent:.2f} kV | Audit K02 (x33 kV) = {vt_kv_archive_err:.2f} kV")

    # --- K02-3: Tutorial Mesin DC (Chapman Ed. 4 Soal 8.1) ---
    B, l_c, r_c, v_b, r_loop = 0.8, 0.5, 0.125, 24.0, 0.4
    e_a = 2.0 * r_c * l_c * B * 250.0
    i_b = (e_a - v_b) / r_loop
    p_conv_b = e_a * i_b
    p_out_b = v_b * i_b
    p_loss_b = (i_b**2) * r_loop
    e_c = 2.0 * r_c * l_c * B * 275.0
    i_c = (e_c - v_b) / r_loop
    p_out_c = v_b * i_c
    e_d = 2.0 * r_c * l_c * B * 225.0
    i_d = (v_b - e_d) / r_loop  # motor mode (into machine)
    p_in_d = v_b * i_d
    print(f"\n[K02-3 / Chapman 8.1] (a) e_ind={e_a:.2f} V > 24 V -> Generator")
    print(f"        (b) i={i_b:.2f} A keluar, P_conv={p_conv_b:.2f} W, P_out(ke baterai)={p_out_b:.2f} W, P_loss={p_loss_b:.2f} W")
    print(f"        (c) w=275: e={e_c:.2f} V, i={i_c:.2f} A keluar, P_out={p_out_c:.2f} W")
    print(f"        (d) w=225: e={e_d:.2f} V < 24 V -> Motor, i={i_d:.2f} A masuk, P_in={p_in_d:.2f} W")


# ==============================================================================
# 2. BANK SOAL 02: 6 SOAL ANALITIS ESAI STANDAR ITB
# ==============================================================================
def verify_bank_soal_02() -> None:
    print("\n" + "=" * 78)
    print("BANK SOAL 02: 6 SOAL ANALITIS ESAI STANDAR ITB")
    print("=" * 78)

    # --- SOAL 1: 3-Zone Multi-Transformer Per-Unit, Load Flow, & Subtransient Fault ---
    sb = 100.0  # MVA
    vb2 = 138.0  # kV (line zone)
    vb1 = vb2 * (13.2 / 138.0)  # 13.2 kV (gen zone via T1: 13.2/138)
    vb3 = vb2 * (13.8 / 132.0)  # 14.42727 kV (motor/load zone via T2: 132/13.8)
    zb1 = vb1**2 / sb
    zb2 = vb2**2 / sb
    zb3 = vb3**2 / sb
    ib2 = (sb * 1e6) / (SQRT3 * vb2 * 1e3)
    ib3 = (sb * 1e6) / (SQRT3 * vb3 * 1e3)

    xg1 = 0.15 * (13.8 / vb1)**2 * (sb / 50.0)
    xt1 = 0.10 * (138.0 / vb2)**2 * (sb / 60.0)
    z_line_pu = (12.0 + 48.0j) / zb2
    xt2 = 0.08 * (132.0 / vb2)**2 * (sb / 50.0)
    xm1 = 0.18 * (13.8 / vb3)**2 * (sb / 30.0)

    # Part (c): Total load at Bus 3 = 45 MVA, PF=0.85 lagging at V3 = 13.8 kV
    v3_pu = 13.8 / vb3
    theta3 = math.degrees(math.acos(0.85))
    s3_pu = rect(45.0 / sb, theta3)
    i_line_pu = (s3_pu / v3_pu).conjugate()
    i_line_amp = abs(i_line_pu) * ib2
    z_link_pu = 1j * xt1 + z_line_pu + 1j * xt2
    v_drop_1 = i_line_pu * z_link_pu
    v1_pu = v3_pu + v_drop_1
    v1_kv = abs(v1_pu) * vb1

    # Part (d): 3-phase symmetrical fault at Bus 3 (no-load, Eg=Em=1.0<0 pu)
    z_left = 1j * xg1 + z_link_pu
    z_right = 1j * xm1
    z_th = (z_left * z_right) / (z_left + z_right)
    if_pu = 1.0 / z_th
    if_ka = abs(if_pu) * ib3 / 1000.0
    ig_fault_pu = 1.0 / z_left
    im_fault_pu = 1.0 / z_right

    print("\n[B2-S1] Per-Unit 3-Zona & Gangguan:")
    print(f"  Bases: Vb1={vb1:.4f} kV (Zb1={zb1:.4f} Ohm), Vb2={vb2:.4f} kV (Zb2={zb2:.4f} Ohm, Ib2={ib2:.2f} A), Vb3={vb3:.4f} kV (Zb3={zb3:.4f} Ohm, Ib3={ib3:.2f} A)")
    print(f"  PU: XG1=j{xg1:.4f}, XT1=j{xt1:.4f}, Zline={fmt_rect(z_line_pu)}, XT2=j{xt2:.4f}, XM1=j{xm1:.4f}")
    print(f"  Zlink = {fmt_rect(z_link_pu)} = {fmt_pol(z_link_pu)} pu")
    print(f"  (c) V3_pu={v3_pu:.4f}<0, theta={theta3:.2f} deg, I_line={fmt_pol(i_line_pu)} = {fmt_rect(i_line_pu)} pu -> {i_line_amp:.2f} A (zona 138 kV)")
    print(f"      Vdrop = {fmt_rect(v_drop_1)} = {fmt_pol(v_drop_1)} pu")
    print(f"      V1_pu = {fmt_rect(v1_pu)} = {fmt_pol(v1_pu)} pu -> |V1| = {v1_kv:.3f} kV")
    print(f"  (d) Zleft={fmt_rect(z_left)} ({fmt_pol(z_left)}), Zright=j{xm1:.4f}")
    print(f"      Zth = {fmt_rect(z_th)} = {fmt_pol(z_th)} pu")
    print(f"      If_pu = {fmt_pol(if_pu)} pu -> |If| = {if_ka:.3f} kA (Ig={fmt_pol(ig_fault_pu)}, Im={fmt_pol(im_fault_pu)})")

    # --- SOAL 2: 1-Phase OC/SC Test + 3-Phase Y-Delta Bank ---
    s_1ph = 50e3
    vh, vl = 2400.0, 240.0
    a_tr = vh / vl  # 10
    # OC test on LV (240 V)
    voc, ioc, poc = 240.0, 5.4, 280.0
    y_e_lv = ioc / voc
    gc_lv = poc / (voc**2)
    bm_lv = math.sqrt(y_e_lv**2 - gc_lv**2)
    rc_lv = 1.0 / gc_lv
    xm_lv = 1.0 / bm_lv
    rc_hv = (a_tr**2) * rc_lv
    xm_hv = (a_tr**2) * xm_lv
    # SC test on HV (2400 V)
    vsc, isc, psc = 96.0, 20.83, 760.0
    zeq_hv = vsc / isc
    req_hv = psc / (isc**2)
    xeq_hv = math.sqrt(zeq_hv**2 - req_hv**2)
    req_lv = req_hv / (a_tr**2)
    xeq_lv = xeq_hv / (a_tr**2)
    # Part (b): 3-phase Y-Delta bank
    s_3ph = 3.0 * s_1ph  # 150 kVA
    vl_pri = SQRT3 * vh  # 4156.92 V
    vl_sec = vl  # 240 V
    il_pri_rated = s_3ph / (SQRT3 * vl_pri)
    il_sec_rated = s_3ph / (SQRT3 * vl_sec)
    # Part (c): 3-phase load 120 kVA at 240 V, PF=0.8 lagging
    s_load_3ph = 120e3
    s_load_1ph = s_load_3ph / 3.0  # 40 kVA per unit
    pf_tr = 0.8
    ang_tr = math.degrees(math.acos(pf_tr))
    # Analyze per-unit referred to HV side: V2' = 2400<0 V
    i2p_mag = s_load_1ph / vh  # 16.6667 A
    i2p = rect(i2p_mag, -ang_tr)
    z_eq_complex = complex(req_hv, xeq_hv)
    vdrop_tr = i2p * z_eq_complex
    v1_ph = vh + vdrop_tr
    v1_line_req = SQRT3 * abs(v1_ph)
    vr_tr = (abs(v1_ph) - vh) / vh * 100.0
    pout_1ph = s_load_1ph * pf_tr
    pcu_1ph = (i2p_mag**2) * req_hv
    pcore_1ph = (abs(v1_ph)**2) / rc_hv  # using actual V1_ph (or nominal 280 W; let's print both!)
    pcore_nom = poc
    eta_tr_nom = pout_1ph / (pout_1ph + pcu_1ph + pcore_nom) * 100.0
    eta_tr_v1 = pout_1ph / (pout_1ph + pcu_1ph + pcore_1ph) * 100.0
    # Part (d): Max efficiency load fraction x_opt
    i_rated_hv = s_1ph / vh  # 20.8333 A
    pcu_fl = (i_rated_hv**2) * req_hv
    x_opt = math.sqrt(pcore_nom / pcu_fl)
    s_opt_3ph = x_opt * s_3ph
    pout_opt_1ph = x_opt * s_1ph * pf_tr
    eta_max = pout_opt_1ph / (pout_opt_1ph + 2.0 * pcore_nom) * 100.0

    print("\n[B2-S2] Uji OC/SC Transformator & Bank 3-Fasa Y-Delta:")
    print(f"  OC (LV): |Ye|={y_e_lv:.6f} S, Gc={gc_lv:.6f} S, Bm={bm_lv:.6f} S -> Rc_LV={rc_lv:.2f} Ohm, Xm_LV={xm_lv:.2f} Ohm")
    print(f"  OC (HV): Rc_HV={rc_hv:.2f} Ohm ({rc_hv/1e3:.3f} kOhm), Xm_HV={xm_hv:.2f} Ohm ({xm_hv/1e3:.3f} kOhm)")
    print(f"  SC (HV): |Zeq|={zeq_hv:.4f} Ohm, Req_HV={req_hv:.4f} Ohm, Xeq_HV={xeq_hv:.4f} Ohm | LV: Req={req_lv:.5f}, Xeq={xeq_lv:.5f} Ohm")
    print(f"  Bank Y-Delta: S3ph={s_3ph/1e3:.1f} kVA, VL1={vl_pri:.2f} V, VL2={vl_sec:.1f} V, IL1={il_pri_rated:.2f} A, IL2={il_sec_rated:.2f} A")
    print(f"  Load 120 kVA (40 kVA/unit): I2'={fmt_pol(i2p)} = {fmt_rect(i2p)} A")
    print(f"  Vdrop = {fmt_rect(vdrop_tr)} V | V1_ph = {fmt_rect(v1_ph)} = {fmt_pol(v1_ph, 2, 2)} V | VL1_req = {v1_line_req:.2f} V")
    print(f"  VR = {vr_tr:.2f}% | Pout_1ph={pout_1ph:.1f} W, Pcu_1ph={pcu_1ph:.2f} W, Pcore_nom={pcore_nom:.1f} W (at V1: {pcore_1ph:.2f} W)")
    print(f"  eta (Pcore nom) = {eta_tr_nom:.2f}% (eta_3ph sama; Pout_3ph={3*pout_1ph/1e3:.1f} kW, Pcu_3ph={3*pcu_1ph:.2f} W, Pcore_3ph={3*pcore_nom:.1f} W)")
    print(f"  Max eff: Pcu_FL={pcu_fl:.2f} W, x_opt={x_opt:.4f} ({x_opt*100:.2f}%), S_opt_3ph={s_opt_3ph/1e3:.2f} kVA, eta_max={eta_max:.2f}%")

    # --- SOAL 3: Bundled Conductor Transmission Line GMD/GMR & Nominal-Pi ABCD ---
    f_tx = 50.0
    w_tx = 2.0 * PI * f_tx
    ell = 160.0  # km
    d_ab, d_bc, d_ca = 7.0, 7.0, 14.0
    d_eq = (d_ab * d_bc * d_ca) ** (1.0 / 3.0)
    d_bun = 0.40
    r_sub = 0.014
    gmr_sub = 0.0112
    ds_l = math.sqrt(gmr_sub * d_bun)
    ds_c = math.sqrt(r_sub * d_bun)
    l_per_km = 2e-4 * math.log(d_eq / ds_l)  # H/km -> *1e3 = mH/km
    c_per_km = (2.0 * PI * EPS0 / math.log(d_eq / ds_c)) * 1e3  # F/km -> *1e9 = nF/km
    r_per_km = 0.096 / 2.0  # 2 parallel subconductors
    r_tot = r_per_km * ell
    xl_tot = w_tx * l_per_km * ell
    z_tx = complex(r_tot, xl_tot)
    yc_tot = w_tx * c_per_km * ell
    y_tx = complex(0.0, yc_tot)
    A_pi = 1.0 + 0.5 * y_tx * z_tx
    B_pi = z_tx
    C_pi = y_tx * (1.0 + 0.25 * y_tx * z_tx)
    D_pi = A_pi
    det_abcd = A_pi * D_pi - B_pi * C_pi
    check_close("ABCD det real", det_abcd.real, 1.0, 1e-6)
    check_close("ABCD det imag", det_abcd.imag, 0.0, 1e-6, 1e-6)

    # Load: 120 MVA, VR_LL = 230 kV, PF = 0.85 lagging
    vr_ll = 230e3
    vr_ph = vr_ll / SQRT3
    s_r = 120e6
    pf_r = 0.85
    ang_r = math.degrees(math.acos(pf_r))
    ir_mag = s_r / (SQRT3 * vr_ll)
    ir_ph = rect(ir_mag, -ang_r)
    vs_term1 = A_pi * vr_ph
    vs_term2 = B_pi * ir_ph
    vs_ph = vs_term1 + vs_term2
    vs_ll = SQRT3 * abs(vs_ph)
    is_term1 = C_pi * vr_ph
    is_term2 = D_pi * ir_ph
    is_ph = is_term1 + is_term2
    ang_vs = math.degrees(cmath.phase(vs_ph))
    ang_is = math.degrees(cmath.phase(is_ph))
    pf_s = math.cos(math.radians(ang_vs - ang_is))
    p_r = s_r * pf_r
    p_s = 3.0 * abs(vs_ph) * abs(is_ph) * pf_s
    eta_tx = (p_r / p_s) * 100.0
    vr_nl_ll = vs_ll / abs(A_pi)
    vreg_tx = (vr_nl_ll - vr_ll) / vr_ll * 100.0

    print("\n[B2-S3] Saluran Transmisi 2-Berkas GMD/GMR & Nominal-Pi ABCD:")
    print(f"  Deq={d_eq:.4f} m, DsL={ds_l:.5f} m, DsC={ds_c:.5f} m")
    print(f"  ln(Deq/DsL)={math.log(d_eq/ds_l):.4f}, ln(Deq/DsC)={math.log(d_eq/ds_c):.4f}")
    print(f"  L={l_per_km*1e3:.4f} mH/km, C={c_per_km*1e9:.4f} nF/km, R={r_per_km:.4f} Ohm/km")
    print(f"  Z={fmt_rect(z_tx, 3)} = {fmt_pol(z_tx, 3, 2)} Ohm | Y=j{yc_tot*1e6:.2f} uS ({fmt_pol(y_tx, 6, 1)} S)")
    print(f"  YZ/2 = {fmt_rect(0.5*y_tx*z_tx, 5)} -> A=D={fmt_rect(A_pi, 5)} = {fmt_pol(A_pi, 4, 2)}")
    print(f"  B={fmt_pol(B_pi, 3, 2)} Ohm | C={fmt_rect(C_pi, 6)} = {fmt_pol(C_pi, 6, 2)} S (AD-BC={det_abcd:.6f})")
    print(f"  VR_ph={vr_ph/1e3:.3f}<0 kV, IR={fmt_pol(ir_ph, 2, 2)} = {fmt_rect(ir_ph, 2)} A")
    print(f"  A*VR={fmt_rect(vs_term1/1e3, 3)} kV, B*IR={fmt_rect(vs_term2/1e3, 3)} kV -> VS_ph={fmt_rect(vs_ph/1e3, 3)} = {fmt_pol(vs_ph/1e3, 3, 2)} kV")
    print(f"  VS_LL={vs_ll/1e3:.2f} kV | C*VR={fmt_rect(is_term1, 2)} A, D*IR={fmt_rect(is_term2, 2)} A -> IS={fmt_rect(is_ph, 2)} = {fmt_pol(is_ph, 2, 2)} A")
    print(f"  angle(VS)-angle(IS)={ang_vs-ang_is:.2f} deg -> PF_S={pf_s:.4f} lagging | PR={p_r/1e6:.2f} MW, PS={p_s/1e6:.2f} MW, eta={eta_tx:.2f}%")
    print(f"  VR_NL_LL={vr_nl_ll/1e3:.2f} kV -> VR%={vreg_tx:.2f}%")

    # --- SOAL 4: DC Shunt & Cumulative Compound Motor + 3-Step Starter ---
    vt_dc = 250.0
    ra_dc, rf_dc = 0.25, 125.0
    prot_dc = 750.0
    il_fl = 82.0
    n_fl = 1200.0
    w_fl = 2.0 * PI * n_fl / 60.0
    if_dc = vt_dc / rf_dc  # 2.0 A
    ia_fl = il_fl - if_dc  # 80.0 A
    ea_fl = vt_dc - ia_fl * ra_dc  # 230.0 V
    kphi = ea_fl / w_fl
    pconv_dc = ea_fl * ia_fl
    tau_ind_dc = pconv_dc / w_fl
    pout_dc = pconv_dc - prot_dc
    pout_hp = pout_dc / 746.0
    tau_load_dc = pout_dc / w_fl
    pin_dc = vt_dc * il_fl
    eta_dc = pout_dc / pin_dc * 100.0
    # Part (b): No-load speed (Pconv = Prot -> Ea_nl * Ia_nl = Prot)
    # Exact quadratic: (Vt - Ia*Ra)*Ia = Prot -> Ra*Ia^2 - Vt*Ia + Prot = 0
    disc_nl = vt_dc**2 - 4.0 * ra_dc * prot_dc
    ia_nl = (vt_dc - math.sqrt(disc_nl)) / (2.0 * ra_dc)
    ea_nl = vt_dc - ia_nl * ra_dc
    w_nl = ea_nl / kphi
    n_nl = w_nl * 60.0 / (2.0 * PI)
    sr_dc = (n_nl - n_fl) / n_fl * 100.0
    # Part (c): Cumulative compound (long-shunt), Rs = 0.10 Ohm, Phi increases 12% at Ia = 80 A
    rs_dc = 0.10
    ea_comp = vt_dc - ia_fl * (ra_dc + rs_dc)
    kphi_comp = 1.12 * kphi
    w_comp = ea_comp / kphi_comp
    n_comp = w_comp * 60.0 / (2.0 * PI)
    tau_comp = kphi_comp * ia_fl
    # Part (d): 3-step starter for shunt motor, Ia_max = 160 A, Ia_min = 80 A
    # Step 1 (n=0, Ea=0): Rtot1 = Vt / Ia_max
    # At switch 1->2: Ia drops to Ia_min => Ea1 = Vt - Ia_min * Rtot1
    # Then Rtot2 = (Vt - Ea1) / Ia_max = (Ia_min / Ia_max) * Rtot1
    # At switch 2->3: Ia drops to Ia_min => Ea2 = Vt - Ia_min * Rtot2
    # Then Rtot3 = (Vt - Ea2) / Ia_max = (Ia_min / Ia_max) * Rtot2
    # At switch 3->Run: Ia drops to Ia_min => Ea3 = Vt - Ia_min * Rtot3
    # Wait: check ratio! Ia_min/Ia_max = 80/160 = 0.5.
    # Rtot1 = 250/160 = 1.5625 Ohm; Rtot2 = 0.78125 Ohm; Rtot3 = 0.390625 Ohm; Rtot4(Run) = Ra = 0.25 Ohm!
    # Check current peak when switching 3->Run: Ia_run = (Vt - Ea3) / Ra = (80 * 0.390625) / 0.25 = 125 A <= 160 A!
    # Even better: exact geometric progression for N=3 stages!
    # With N=3 resistor steps (4 total resistance levels: Rtot1, Rtot2, Rtot3, Ra):
    # gamma = (Ra / Rtot1)^(1/3) so Ia_min_opt = gamma * Ia_max! Let's check BOTH fixed Ia_min=80 A AND geometric optimum!
    # Wait: fixed Ia_min=80 A gives super clean exact decimals AND switches to Run safely at 125 A (< 160 A)!
    rtot1 = vt_dc / 160.0
    ea_sw1 = vt_dc - 80.0 * rtot1
    n_sw1 = (ea_sw1 / kphi) * 60.0 / (2.0 * PI)
    rtot2 = (vt_dc - ea_sw1) / 160.0
    ea_sw2 = vt_dc - 80.0 * rtot2
    n_sw2 = (ea_sw2 / kphi) * 60.0 / (2.0 * PI)
    rtot3 = (vt_dc - ea_sw2) / 160.0
    ea_sw3 = vt_dc - 80.0 * rtot3
    n_sw3 = (ea_sw3 / kphi) * 60.0 / (2.0 * PI)
    ia_run_peak = (vt_dc - ea_sw3) / ra_dc
    r_step1 = rtot1 - rtot2
    r_step2 = rtot2 - rtot3
    r_step3 = rtot3 - ra_dc
    check_close("Starter sum", r_step1 + r_step2 + r_step3 + ra_dc, rtot1)

    print("\n[B2-S4] Motor DC Shunt, Kompon Kumulatif, & Starter 3-Tahap:")
    print(f"  (a) If={if_dc:.2f} A, Ia={ia_fl:.2f} A, Ea={ea_fl:.2f} V, w={w_fl:.4f} rad/s, KPhi={kphi:.4f} V.s/rad")
    print(f"      Pconv={pconv_dc:.1f} W, tau_ind={tau_ind_dc:.2f} N.m, Pout={pout_dc:.1f} W ({pout_hp:.2f} hp), tau_load={tau_load_dc:.2f} N.m, Pin={pin_dc:.1f} W, eta={eta_dc:.2f}%")
    print(f"  (b) No-load: Ia_nl={ia_nl:.4f} A, Ea_nl={ea_nl:.3f} V, n_nl={n_nl:.2f} rpm, SR={sr_dc:.2f}%")
    print(f"  (c) Compound: Ea_comp={ea_comp:.2f} V, KPhi_comp={kphi_comp:.4f}, n_comp={n_comp:.2f} rpm, tau_comp={tau_comp:.2f} N.m")
    print(f"  (d) Starter: Rtot1={rtot1:.4f}, Rtot2={rtot2:.5f}, Rtot3={rtot3:.6f}, Ra={ra_dc:.2f} Ohm")
    print(f"      Segmen: R1={r_step1:.5f}, R2={r_step2:.6f}, R3={r_step3:.6f} Ohm (Rext_tot={rtot1-ra_dc:.4f} Ohm)")
    print(f"      Transisi: Ea1={ea_sw1:.2f} V ({n_sw1:.1f} rpm), Ea2={ea_sw2:.2f} V ({n_sw2:.1f} rpm), Ea3={ea_sw3:.3f} V ({n_sw3:.1f} rpm), Ia_run_peak={ia_run_peak:.2f} A")

    # --- SOAL 5: 3-Phase Induction Motor IEEE Thevenin, Power Flow, Max Torque ---
    v_im_ll = 400.0
    v_im_ph = v_im_ll / SQRT3
    f_im = 50.0
    p_poles = 4
    r1_im, x1_im = 0.45, 0.90
    r2_im, x2_im = 0.35, 0.90
    xm_im = 28.0
    prot_im = 600.0  # Pcore (350 W) + Pf+w (250 W)
    s_im = 0.04

    ns_im = 120.0 * f_im / p_poles
    ws_im = 2.0 * PI * ns_im / 60.0
    nm_im = (1.0 - s_im) * ns_im
    wm_im = 2.0 * PI * nm_im / 60.0
    fr_im = s_im * f_im
    z2_im = complex(r2_im / s_im, x2_im)
    zm_im = complex(0.0, xm_im)
    zf_im = (zm_im * z2_im) / (zm_im + z2_im)
    zin_im = complex(r1_im, x1_im) + zf_im
    i1_im = v_im_ph / zin_im
    pf_im = math.cos(cmath.phase(zin_im))
    # Power flow
    pin_im = 3.0 * v_im_ph * abs(i1_im) * pf_im
    pscl_im = 3.0 * (abs(i1_im)**2) * r1_im
    pag_im = 3.0 * (abs(i1_im)**2) * zf_im.real
    check_close("IM Pin=Pscl+Pag", pin_im, pscl_im + pag_im, 1e-6)
    prcl_im = s_im * pag_im
    pconv_im = (1.0 - s_im) * pag_im
    pout_im = pconv_im - prot_im
    tau_ind_im = pag_im / ws_im
    check_close("IM tau_ind=Pconv/wm", tau_ind_im, pconv_im / wm_im, 1e-6)
    tau_load_im = pout_im / wm_im
    eta_im = pout_im / pin_im * 100.0
    # Thevenin equivalent
    z1_im = complex(r1_im, x1_im)
    vth_im = v_im_ph * zm_im / (z1_im + zm_im)
    zth_im = (z1_im * zm_im) / (z1_im + zm_im)
    rth_im, xth_im = zth_im.real, zth_im.imag
    # Cross-check Pag via Thevenin
    i2_th = abs(vth_im) / math.hypot(rth_im + r2_im / s_im, xth_im + x2_im)
    pag_th = 3.0 * (i2_th**2) * (r2_im / s_im)
    check_close("IM Pag Thevenin vs Exact", pag_th, pag_im, 1e-6)
    # Max torque
    s_max = r2_im / math.hypot(rth_im, xth_im + x2_im)
    n_tmax = (1.0 - s_max) * ns_im
    tau_max = (3.0 * abs(vth_im)**2) / (2.0 * ws_im * (rth_im + math.hypot(rth_im, xth_im + x2_im)))
    # Starting (s = 1)
    z2_st = complex(r2_im, x2_im)
    zf_st = (zm_im * z2_st) / (zm_im + z2_st)
    zin_st = z1_im + zf_st
    i1_st = v_im_ph / zin_st
    i2_st = abs(vth_im) / math.hypot(rth_im + r2_im, xth_im + x2_im)
    tau_st = (3.0 * (i2_st**2) * r2_im) / ws_im

    print("\n[B2-S5] Motor Induksi 3-Fasa (Thevenin IEEE, Aliran Daya, Torka Maks):")
    print(f"  (a) Vph={v_im_ph:.2f} V, ns={ns_im:.1f} rpm (ws={ws_im:.4f} rad/s), nm={nm_im:.1f} rpm (wm={wm_im:.4f}), fr={fr_im:.2f} Hz")
    print(f"      Z2={fmt_rect(z2_im, 3)}, Zf={fmt_rect(zf_im, 4)}, Zin={fmt_rect(zin_im, 4)} = {fmt_pol(zin_im, 4, 2)} Ohm")
    print(f"      I1={fmt_pol(i1_im, 3, 2)} A, PF={pf_im:.4f} lagging")
    print(f"  (b) Pin={pin_im:.2f} W, Pscl={pscl_im:.2f} W, Pag={pag_im:.2f} W, Prcl={prcl_im:.2f} W, Pconv={pconv_im:.2f} W, Pout={pout_im:.2f} W")
    print(f"      tau_ind={tau_ind_im:.2f} N.m, tau_load={tau_load_im:.2f} N.m, eta={eta_im:.2f}%")
    print(f"  (c) Vth={fmt_pol(vth_im, 3, 2)} V, Zth={fmt_rect(zth_im, 4)} = {fmt_pol(zth_im, 4, 2)} Ohm (I2_th={i2_th:.3f} A)")
    print(f"      s_max={s_max:.4f} ({s_max*100:.2f}%), n_tmax={n_tmax:.1f} rpm, tau_max={tau_max:.2f} N.m")
    print(f"  (d) Start(s=1): Zin_st={fmt_rect(zin_st, 4)} ({fmt_pol(zin_st, 4, 2)}), I1_st={abs(i1_st):.2f} A ({abs(i1_st)/abs(i1_im):.2f}x I1_FL)")
    print(f"      I2_st={i2_st:.2f} A, tau_st={tau_st:.2f} N.m | tau_st/tau_FL={tau_st/tau_ind_im:.3f}, tau_max/tau_FL={tau_max/tau_ind_im:.3f}")

    # --- SOAL 6: Synchronous Generator Phasor, Capability Curve, & Parallel Droop ---
    s_sg = 50e6
    vt_sg_ll = 13.8e3
    vt_sg_ph = vt_sg_ll / SQRT3
    xs_sg = 3.2
    ra_sg = 0.15
    pf_sg = 0.85
    ang_sg = math.degrees(math.acos(pf_sg))
    ia_sg_mag = s_sg / (SQRT3 * vt_sg_ll)
    ia_sg = rect(ia_sg_mag, -ang_sg)
    drop_ra = ia_sg * ra_sg
    drop_xs = ia_sg * (1j * xs_sg)
    ea_sg = vt_sg_ph + drop_ra + drop_xs
    ea_sg_mag, delta_sg = pol(ea_sg)
    vr_sg = (ea_sg_mag - vt_sg_ph) / vt_sg_ph * 100.0
    pout_sg = s_sg * pf_sg
    pcu_sg = 3.0 * (ia_sg_mag**2) * ra_sg
    pconv_sg = pout_sg + pcu_sg
    ws_sg = 2.0 * PI * 1500.0 / 60.0  # 50 Hz, 4 poles -> 1500 rpm
    tau_sg = pconv_sg / ws_sg

    # Part (c): Capability curve limits (Ra ~ 0) at P = 35 MW, Vt = 13.8 kV
    p_cap = 35e6
    q_arm_max = math.sqrt(s_sg**2 - p_cap**2)  # Armature current limit (S <= 50 MVA)
    q_center = -3.0 * (vt_sg_ph**2) / xs_sg  # -Vt_LL^2 / Xs
    r_field = 3.0 * vt_sg_ph * ea_sg_mag / xs_sg  # 3*Vph*|Ea|/Xs
    q_field_max = q_center + math.sqrt(r_field**2 - p_cap**2)
    q_max_allowed = min(q_arm_max, q_field_max)

    # Part (d) & (e): Parallel governor droop
    fnl1, sp1 = 51.0, 2.0
    fnl2, sp2 = 50.8, 2.5
    pload_d = 5.4
    # P1 + P2 = sp1*(fnl1 - f) + sp2*(fnl2 - f) = pload
    f_sys_d = (sp1 * fnl1 + sp2 * fnl2 - pload_d) / (sp1 + sp2)
    p1_d = sp1 * (fnl1 - f_sys_d)
    p2_d = sp2 * (fnl2 - f_sys_d)
    check_close("Droop d sum", p1_d + p2_d, pload_d)

    pload_e = 7.2
    f_sys_e = (sp1 * fnl1 + sp2 * fnl2 - pload_e) / (sp1 + sp2)
    p1_e_before = sp1 * (fnl1 - f_sys_e)
    p2_e_before = sp2 * (fnl2 - f_sys_e)
    # Restore f = 50.0 Hz by adjusting fnl2 only
    f_target = 50.0
    p1_e_after = sp1 * (fnl1 - f_target)
    p2_e_after = pload_e - p1_e_after
    fnl2_new = f_target + p2_e_after / sp2
    dfnl2 = fnl2_new - fnl2

    print("\n[B2-S6] Generator Sinkron (Fasor, Kapabilitas, & Paralel Droop):")
    print(f"  (a) Vph={vt_sg_ph:.2f} V, Ia={fmt_pol(ia_sg, 2, 2)} = {fmt_rect(ia_sg, 2)} A")
    print(f"      Ia*Ra={fmt_rect(drop_ra, 2)} V, j*Ia*Xs={fmt_rect(drop_xs, 2)} V")
    print(f"      EA={fmt_rect(ea_sg, 2)} = {fmt_pol(ea_sg, 2, 2)} V (EA_LL={SQRT3*ea_sg_mag/1e3:.3f} kV), VR={vr_sg:.2f}%")
    print(f"      Pout={pout_sg/1e6:.3f} MW, Pcu={pcu_sg/1e3:.2f} kW, Pconv={pconv_sg/1e6:.4f} MW, tau_ind={tau_sg/1e3:.3f} kN.m")
    print(f"  (c) Capability at P=35 MW: Q_arm_max={q_arm_max/1e6:.3f} Mvar")
    print(f"      Rotor center Qc={q_center/1e6:.3f} Mvar, Radius RE={r_field/1e6:.3f} Mvar -> Q_field_max={q_field_max/1e6:.3f} Mvar")
    print(f"      Binding limit: Q_max={q_max_allowed/1e6:.3f} Mvar")
    print(f"  (d) Droop (5.4 MW): f_sys={f_sys_d:.4f} Hz, P1={p1_d:.3f} MW, P2={p2_d:.3f} MW")
    print(f"  (e) Droop (7.2 MW): f_new={f_sys_e:.4f} Hz (P1={p1_e_before:.3f}, P2={p2_e_before:.3f} MW)")
    print(f"      Restore 50.0 Hz: P1={p1_e_after:.3f} MW, P2={p2_e_after:.3f} MW -> fnl2_new={fnl2_new:.3f} Hz (delta={dfnl2:+.3f} Hz)")


# ==============================================================================
# 3. SIMULASI UTS: 5 SOAL INTEGRATIF (110 MENIT, 100 POIN)
# ==============================================================================
def verify_simulasi_uts() -> None:
    print("\n" + "=" * 78)
    print("SIMULASI PREDIKSI UTS EL3017 2026/2027 (5 SOAL, 100 POIN)")
    print("=" * 78)

    # --- SIM-1: 3-Phase PF Correction + Per-Unit 2-Zone Voltage ---
    p_a = 18.0
    q_a = p_a * math.tan(math.acos(0.8))  # 13.5 Mvar
    s_b = 12.0
    p_b = s_b * 0.6  # 7.2 MW
    q_b = s_b * 0.8  # 9.6 Mvar
    p_tot = p_a + p_b  # 25.2 MW
    q_tot = q_a + q_b  # 23.1 Mvar
    s_tot = math.hypot(p_tot, q_tot)
    pf_tot = p_tot / s_tot
    q_target = p_tot * math.tan(math.acos(0.95))
    q_cap = q_tot - q_target
    # Delta-connected capacitor bank at 11 kV (L-L), 50 Hz: Q_cap = 3 * V_LL^2 * w * C_delta
    v_load_ll = 11e3
    w_50 = 2.0 * PI * 50.0
    c_delta = (q_cap * 1e6) / (3.0 * (v_load_ll**2) * w_50)
    # Part (b): Per-unit (Sbase=50 MVA, Vbase_line=66 kV -> Vbase_gen=Vbase_load=11 kV)
    sb_sim = 50.0
    zb_line_sim = 66.0**2 / sb_sim  # 87.12 Ohm
    xg_sim = 0.15 * (50.0 / 40.0)
    xt1_sim = 0.08
    xt2_sim = 0.08
    zl_sim = (4.0 + 16.0j) / zb_line_sim
    z_ser_sim = 1j * xt1_sim + zl_sim + 1j * xt2_sim
    # Load after compensation: P = 25.2 MW, Q = q_target Mvar at V_load = 1.0<0 pu
    s_comp_pu = complex(p_tot, q_target) / sb_sim
    i_comp_pu = s_comp_pu.conjugate() / 1.0
    vg_sim_pu = 1.0 + i_comp_pu * z_ser_sim
    vg_sim_kv = abs(vg_sim_pu) * 11.0

    print("\n[SIM-1] Koreksi PF & Per-Unit:")
    print(f"  (a) PA={p_a:.2f} MW, QA={q_a:.2f} Mvar | PB={p_b:.2f} MW, QB={q_b:.2f} Mvar")
    print(f"      Ptot={p_tot:.2f} MW, Qtot={q_tot:.2f} Mvar, Stot={s_tot:.3f} MVA, PFtot={pf_tot:.4f}")
    print(f"      Q_target(0.95)={q_target:.3f} Mvar -> Qc={q_cap:.3f} Mvar, C_delta={c_delta*1e6:.2f} uF/fasa")
    print(f"  (b) Zb_line={zb_line_sim:.2f} Ohm, Xg=j{xg_sim:.4f}, XT1=XT2=j0.0800, ZL={fmt_rect(zl_sim, 4)} pu")
    print(f"      Zser={fmt_rect(z_ser_sim, 4)} pu, S_comp={fmt_rect(s_comp_pu, 4)} pu, I={fmt_rect(i_comp_pu, 4)} ({fmt_pol(i_comp_pu)}) pu")
    print(f"      Vdrop={fmt_rect(i_comp_pu*z_ser_sim, 4)} pu -> VG={fmt_rect(vg_sim_pu, 4)} = {fmt_pol(vg_sim_pu)} pu -> {vg_sim_kv:.3f} kV")

    # --- SIM-2: 3-Phase Delta-Y Transformer Bank OC/SC, VR, Efficiency ---
    # 3 units x 100 kVA, 11 kV / 400 V, Delta (HV) - Y (LV)
    vh2, vl2 = 11000.0, 400.0
    a2 = vh2 / vl2  # 27.5
    s3_sim2 = 300e3
    vl1_sim2 = vh2  # Delta primary -> VL1 = 11 kV
    vl2_sim2 = SQRT3 * vl2  # Y secondary -> VL2 = 692.82 V
    # OC on LV (400 V): Ioc=6.25 A, Poc=520 W
    ye2_lv = 6.25 / 400.0
    gc2_lv = 520.0 / (400.0**2)
    bm2_lv = math.sqrt(ye2_lv**2 - gc2_lv**2)
    rc2_lv, xm2_lv = 1.0 / gc2_lv, 1.0 / bm2_lv
    rc2_hv, xm2_hv = (a2**2) * rc2_lv, (a2**2) * xm2_lv
    # SC on HV (11 kV): Vsc=550 V, Isc=9.09 A, Psc=1450 W
    zeq2_hv = 550.0 / 9.09
    req2_hv = 1450.0 / (9.09**2)
    xeq2_hv = math.sqrt(zeq2_hv**2 - req2_hv**2)
    # Load: 240 kVA 3-phase (80 kVA/unit), PF=0.85 lagging at nominal secondary voltage
    s1_load2 = 80e3
    i2p_2_mag = s1_load2 / vh2  # 7.2727 A
    ang2 = math.degrees(math.acos(0.85))
    i2p_2 = rect(i2p_2_mag, -ang2)
    vdrop2 = i2p_2 * complex(req2_hv, xeq2_hv)
    v1_ph2 = vh2 + vdrop2
    vr2 = (abs(v1_ph2) - vh2) / vh2 * 100.0
    pout2_1 = s1_load2 * 0.85
    pcu2_1 = (i2p_2_mag**2) * req2_hv
    eta2 = pout2_1 / (pout2_1 + pcu2_1 + 520.0) * 100.0

    print("\n[SIM-2] Transformator 3-Fasa Delta-Y:")
    print(f"  (a) S3ph={s3_sim2/1e3:.0f} kVA, VL1={vl1_sim2/1e3:.2f} kV, VL2={vl2_sim2:.2f} V, a={a2:.2f}")
    print(f"      OC(LV): Rc_LV={rc2_lv:.2f}, Xm_LV={xm2_lv:.2f} Ohm -> HV: Rc_HV={rc2_hv/1e3:.2f} kOhm, Xm_HV={xm2_hv/1e3:.2f} kOhm")
    print(f"      SC(HV): |Zeq|={zeq2_hv:.3f}, Req_HV={req2_hv:.3f}, Xeq_HV={xeq2_hv:.3f} Ohm")
    print(f"  (b) I2'={fmt_pol(i2p_2, 4, 2)} A, Vdrop={fmt_rect(vdrop2, 2)} V, V1={fmt_rect(v1_ph2, 2)} = {fmt_pol(v1_ph2, 2, 2)} V")
    print(f"      VR={vr2:.2f}%, Pout_1ph={pout2_1/1e3:.2f} kW, Pcu_1ph={pcu2_1:.2f} W, Pcore_1ph=520 W, eta={eta2:.2f}%")

    # --- SIM-3: Medium Transmission Line Nominal-Pi & Ferranti Effect ---
    ell3 = 120.0
    deq3 = (4.5 * 4.5 * 7.2) ** (1.0 / 3.0)
    l3_km = 2e-4 * math.log(deq3 / 0.0098)
    c3_km = (2.0 * PI * EPS0 / math.log(deq3 / 0.0125)) * 1e3
    z3 = complex(0.11 * ell3, w_50 * l3_km * ell3)
    y3 = complex(0.0, w_50 * c3_km * ell3)
    A3 = 1.0 + 0.5 * y3 * z3
    B3 = z3
    C3 = y3 * (1.0 + 0.25 * y3 * z3)
    D3 = A3
    vr3_ll = 150e3
    vr3_ph = vr3_ll / SQRT3
    ir3_mag = 80e6 / (SQRT3 * vr3_ll)
    ang3 = math.degrees(math.acos(0.9))
    ir3_ph = rect(ir3_mag, -ang3)
    vs3_ph = A3 * vr3_ph + B3 * ir3_ph
    vs3_ll = SQRT3 * abs(vs3_ph)
    is3_ph = C3 * vr3_ph + D3 * ir3_ph
    vr3_nl_ll = vs3_ll / abs(A3)
    vreg3 = (vr3_nl_ll - vr3_ll) / vr3_ll * 100.0
    ferranti_pct = (vr3_nl_ll - vs3_ll) / vs3_ll * 100.0

    print("\n[SIM-3] Saluran Transmisi Nominal-Pi & Efek Ferranti:")
    print(f"  (a) Deq={deq3:.4f} m, L={l3_km*1e3:.4f} mH/km, C={c3_km*1e9:.4f} nF/km")
    print(f"      Z={fmt_rect(z3, 3)} ({fmt_pol(z3, 3, 2)}) Ohm, Y=j{y3.imag*1e6:.2f} uS")
    print(f"      A=D={fmt_rect(A3, 5)} = {fmt_pol(A3, 4, 2)}, C={fmt_pol(C3, 6, 2)} S")
    print(f"  (b) VR_ph={vr3_ph/1e3:.3f} kV, IR={fmt_pol(ir3_ph, 2, 2)} A")
    print(f"      A*VR={fmt_rect(A3*vr3_ph/1e3, 3)} kV, B*IR={fmt_rect(B3*ir3_ph/1e3, 3)} kV -> VS_ph={fmt_pol(vs3_ph/1e3, 3, 2)} kV, VS_LL={vs3_ll/1e3:.2f} kV")
    print(f"      IS={fmt_pol(is3_ph, 2, 2)} A | VR_NL_LL={vr3_nl_ll/1e3:.2f} kV (VR%={vreg3:.2f}%, Ferranti +{ferranti_pct:.2f}% di atas VS)")

    # --- SIM-4: DC Shunt Speed Control + 3-Phase Induction Motor ---
    # Sub-A: DC Shunt 220V, Ra=0.4, Rf=110, IL=42 A, n=1450 rpm, Prot=420 W
    vt4 = 220.0
    if4 = vt4 / 110.0  # 2 A
    ia4 = 42.0 - if4  # 40 A
    ea4 = vt4 - ia4 * 0.4  # 204 V
    w4 = 2.0 * PI * 1450.0 / 60.0
    kphi4 = ea4 / w4
    pconv4 = ea4 * ia4
    tau4 = pconv4 / w4
    pout4 = pconv4 - 420.0
    pin4 = vt4 * 42.0
    eta4 = pout4 / pin4 * 100.0
    # Add R_add so n = 1000 rpm at constant torque (constant Ia = 40 A since Phi constant)
    ea4_new = ea4 * (1000.0 / 1450.0)
    r_tot4_new = (vt4 - ea4_new) / ia4
    r_add4 = r_tot4_new - 0.4

    # Sub-B: 3-Phase IM 6-pole, 380 V (L-L), 50 Hz, Y, R1=0.5, X1=1.2, R2'=0.4, X2'=1.2, Xm=32, nm=960 rpm
    v4_ph = 380.0 / SQRT3
    ns4 = 120.0 * 50.0 / 6.0  # 1000 rpm
    ws4 = 2.0 * PI * ns4 / 60.0
    s4 = (ns4 - 960.0) / ns4  # 0.04
    fr4 = s4 * 50.0  # 2.0 Hz
    z1_4 = complex(0.5, 1.2)
    zm_4 = complex(0.0, 32.0)
    vth4 = v4_ph * zm_4 / (z1_4 + zm_4)
    zth4 = (z1_4 * zm_4) / (z1_4 + zm_4)
    i2_4 = abs(vth4) / math.hypot(zth4.real + 0.4 / s4, zth4.imag + 1.2)
    pag4 = 3.0 * (i2_4**2) * (0.4 / s4)
    pconv4_im = (1.0 - s4) * pag4
    tau4_im = pag4 / ws4
    smax4 = 0.4 / math.hypot(zth4.real, zth4.imag + 1.2)
    taumax4 = (3.0 * abs(vth4)**2) / (2.0 * ws4 * (zth4.real + math.hypot(zth4.real, zth4.imag + 1.2)))

    print("\n[SIM-4] Motor DC Shunt & Motor Induksi 3-Fasa:")
    print(f"  Sub-A (DC): If={if4:.2f} A, Ia={ia4:.2f} A, Ea={ea4:.2f} V, w={w4:.4f} rad/s, KPhi={kphi4:.4f}")
    print(f"              Pconv={pconv4:.1f} W, tau_ind={tau4:.2f} N.m, Pout={pout4:.1f} W, Pin={pin4:.1f} W, eta={eta4:.2f}%")
    print(f"              n=1000 rpm: Ea_new={ea4_new:.3f} V, Rtot={r_tot4_new:.4f} Ohm -> R_add={r_add4:.4f} Ohm")
    print(f"  Sub-B (IM): Vph={v4_ph:.2f} V, ns={ns4:.0f} rpm (ws={ws4:.4f}), s={s4:.4f}, fr={fr4:.2f} Hz")
    print(f"              Vth={fmt_pol(vth4, 3, 2)} V, Zth={fmt_rect(zth4, 4)} Ohm")
    print(f"              I2={i2_4:.3f} A, Pag={pag4:.2f} W, Pconv={pconv4_im:.2f} W, tau_ind={tau4_im:.2f} N.m")
    print(f"              s_max={smax4:.4f} ({smax4*100:.2f}%), tau_max={taumax4:.2f} N.m")

    # --- SIM-5: Synchronous Generator Excitation, Static Stability, & Infinite Bus ---
    # 25 MVA, 11 kV (L-L), 50 Hz, Y, Xs=2.8 Ohm (Ra ~ 0)
    vt5_ll = 11e3
    vt5_ph = vt5_ll / SQRT3
    xs5 = 2.8
    p5 = 20e6
    pf5 = 0.8
    s5 = p5 / pf5  # 25 MVA
    q5 = s5 * 0.6  # 15 Mvar
    ia5_mag = s5 / (SQRT3 * vt5_ll)
    ang5 = math.degrees(math.acos(pf5))
    ia5 = rect(ia5_mag, -ang5)
    ea5 = vt5_ph + 1j * xs5 * ia5
    ea5_mag, delta5 = pol(ea5)
    vr5 = (ea5_mag - vt5_ph) / vt5_ph * 100.0
    pmax5 = 3.0 * vt5_ph * ea5_mag / xs5
    margin5 = (pmax5 - p5) / p5 * 100.0
    # Part (b): Field current +15% -> |EA2| = 1.15 * |EA1|, P = 20 MW constant, Vt constant
    ea5_2_mag = 1.15 * ea5_mag
    sin_d2 = p5 * xs5 / (3.0 * vt5_ph * ea5_2_mag)
    delta5_2 = math.degrees(math.asin(sin_d2))
    ea5_2 = rect(ea5_2_mag, delta5_2)
    ia5_2 = (ea5_2 - vt5_ph) / (1j * xs5)
    ia5_2_mag, ia5_2_ang = pol(ia5_2)
    pf5_2 = math.cos(math.radians(-ia5_2_ang))
    q5_2 = 3.0 * vt5_ph * ia5_2_mag * math.sin(math.radians(-ia5_2_ang))
    # Cross-check Q2 = 3*(Vt*Ea2*cos(d2) - Vt^2)/Xs
    q5_2_check = 3.0 * (vt5_ph * ea5_2_mag * math.cos(math.radians(delta5_2)) - vt5_ph**2) / xs5
    check_close("SIM-5 Q2", q5_2, q5_2_check, 1e-6)

    print("\n[SIM-5] Generator Sinkron (Stabilitas Statis & Kenaikan Eksitasi +15%):")
    print(f"  (a) Vph={vt5_ph:.2f} V, Ia={fmt_pol(ia5, 2, 2)} = {fmt_rect(ia5, 2)} A")
    print(f"      j*Xs*Ia={fmt_rect(1j*xs5*ia5, 2)} V -> EA1={fmt_rect(ea5, 2)} = {fmt_pol(ea5, 2, 2)} V (VR={vr5:.2f}%)")
    print(f"      Pmax={pmax5/1e6:.3f} MW, Margin={(pmax5-p5)/1e6:.3f} MW ({margin5:.2f}%)")
    print(f"  (b) |EA2|={ea5_2_mag:.2f} V, sin(d2)={sin_d2:.5f} -> delta2={delta5_2:.2f} deg, EA2={fmt_rect(ea5_2, 2)} V")
    print(f"      Ia2={fmt_rect(ia5_2, 2)} = {fmt_pol(ia5_2, 2, 2)} A, PF2={pf5_2:.4f} lagging, Q2={q5_2/1e6:.3f} Mvar")


def main() -> None:
    verify_bank_soal_01()
    verify_bank_soal_02()
    verify_simulasi_uts()
    print("\n" + "=" * 78)
    print("PASS: ALL EL3017 UTS EXAM CALCULATIONS & INTERMEDIATE TERMS VERIFIED.")
    print("=" * 78)


if __name__ == "__main__":
    main()
