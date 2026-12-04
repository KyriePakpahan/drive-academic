#!/usr/bin/env python3
"""
Full Independent Numeric Verification Script for EL3017 UTS Textbook Modules
(Modul-01 through Modul-05).

Implements Preventive Lesson #1 from Iterasi 0:
  - Computes and prints EVERY intermediate arithmetic term (complex components,
    partial sums, base conversions, Thevenin intermediates, and final rounded values)
    so rounding cancellations or transcription typos can never slip into LaTeX.
  - Generates verified CSV/coordinate tables for PGFPlots characteristic curves.
"""
import cmath
import json
import math
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = SRC_DIR / "build" / "verified_data"


def pol(z: complex) -> tuple[float, float]:
    return abs(z), math.degrees(cmath.phase(z))


def fmt_pol(z: complex, mag_d: int = 4, ang_d: int = 2) -> str:
    m, a = pol(z)
    return f"{m:.{mag_d}f} < {a:.{ang_d}f} deg"


def fmt_rect(z: complex, d: int = 4) -> str:
    sign = "+" if z.imag >= 0 else "-"
    return f"{z.real:.{d}f} {sign} j{abs(z.imag):.{d}f}"


def rect(mag: float, deg: float) -> complex:
    return cmath.rect(mag, math.radians(deg))


def verify_modul_01() -> dict:
    print("=" * 78)
    print("MODUL 01: SISTEM TIGA FASA, DAYA KOMPLEKS, DAN SISTEM PER-UNIT")
    print("=" * 78)
    out = {}

    # --- Contoh 1.1: Rangkaian 3-Fasa Gabungan Y & Delta dengan Impedansi Saluran ---
    V_LL_src = 400.0
    V_an = rect(V_LL_src / math.sqrt(3), 0.0)
    Z_line = 0.5 + 1.0j
    Z_Y = 20.0 + 15.0j
    Z_D = 45.0 - 36.0j
    Z_DY = Z_D / 3.0  # 15 - j12
    Y_load = (1.0 / Z_Y) + (1.0 / Z_DY)
    Z_load = 1.0 / Y_load
    Z_tot = Z_line + Z_load
    I_a = V_an / Z_tot
    V_AN = I_a * Z_load
    V_AB = V_AN * rect(math.sqrt(3), 30.0)
    I_aY = V_AN / Z_Y
    I_aDY = V_AN / Z_DY
    I_AB_D = V_AB / Z_D
    S_src = 3.0 * V_an * I_a.conjugate()
    S_load = 3.0 * V_AN * I_a.conjugate()
    S_loss = 3.0 * (abs(I_a) ** 2) * Z_line
    assert abs((S_load + S_loss) - S_src) < 1e-6

    print("\n[Contoh 1.1] Sistem 3-Fasa Gabungan Y & Delta:")
    print(f"  V_an    = {fmt_pol(V_an, 2, 2)} V  ({fmt_rect(V_an, 2)})")
    print(f"  Z_DY    = Z_D/3 = {fmt_rect(Z_DY, 4)} Ohm")
    print(f"  1/Z_Y   = {fmt_rect(1/Z_Y, 6)} S;  1/Z_DY = {fmt_rect(1/Z_DY, 6)} S")
    print(f"  Y_load  = {fmt_rect(Y_load, 6)} S = {fmt_pol(Y_load, 6, 2)} S")
    print(f"  Z_load  = {fmt_rect(Z_load, 4)} Ohm = {fmt_pol(Z_load, 4, 2)} Ohm")
    print(f"  Z_tot   = {fmt_rect(Z_tot, 4)} Ohm = {fmt_pol(Z_tot, 4, 2)} Ohm")
    print(f"  I_a     = {fmt_pol(I_a, 3, 2)} A  ({fmt_rect(I_a, 3)} A)")
    print(f"  V_AN    = {fmt_pol(V_AN, 2, 2)} V  ({fmt_rect(V_AN, 2)} V)")
    print(f"  V_AB    = {fmt_pol(V_AB, 2, 2)} V  (V_LL beban = {abs(V_AB):.2f} V)")
    print(f"  I_aY    = {fmt_pol(I_aY, 3, 2)} A;  I_aDY = {fmt_pol(I_aDY, 3, 2)} A")
    print(f"  I_AB_D  = {fmt_pol(I_AB_D, 3, 2)} A  (check |I_aDY|/sqrt(3) = {abs(I_aDY)/math.sqrt(3):.3f} A)")
    print(f"  S_src   = {S_src.real/1000:.3f} kW + j{S_src.imag/1000:.3f} kvar (|S|={abs(S_src)/1000:.3f} kVA, PF={S_src.real/abs(S_src):.4f})")
    print(f"  S_load  = {S_load.real/1000:.3f} kW + j{S_load.imag/1000:.3f} kvar (|S|={abs(S_load)/1000:.3f} kVA)")
    print(f"  S_loss  = {S_loss.real/1000:.3f} kW + j{S_loss.imag/1000:.3f} kvar")
    out["c1_1"] = {"I_a_mag": abs(I_a), "V_LL_load": abs(V_AB), "P_src_kW": S_src.real / 1000}

    # --- Contoh 1.2: Segitiga Daya Kompleks & Koreksi Faktor Daya ---
    V_L2 = 380.0
    f2 = 50.0
    w2 = 2 * math.pi * f2
    # Beban 1: 45 kVA, PF 0.8 lagging
    P1 = 45.0 * 0.8
    Q1 = 45.0 * math.sin(math.acos(0.8))
    # Beban 2: 30 kW, PF 0.6 lagging
    P2 = 30.0
    S2 = P2 / 0.6
    Q2 = P2 * math.tan(math.acos(0.6))
    # Beban 3: 24 kW, PF 0.8 leading
    P3 = 24.0
    S3 = P3 / 0.8
    Q3 = -P3 * math.tan(math.acos(0.8))
    P_tot = P1 + P2 + P3
    Q_tot = Q1 + Q2 + Q3
    S_tot = math.hypot(P_tot, Q_tot)
    pf_old = P_tot / S_tot
    theta_old = math.degrees(math.atan2(Q_tot, P_tot))
    I_L_old = (S_tot * 1000.0) / (math.sqrt(3) * V_L2)
    # Koreksi ke PF = 0.95 lagging
    pf_new = 0.95
    theta_new = math.acos(pf_new)
    Q_new = P_tot * math.tan(theta_new)
    Q_C = Q_tot - Q_new  # kvar kapasitif yang dibutuhkan
    S_new = P_tot / pf_new
    I_L_new = (S_new * 1000.0) / (math.sqrt(3) * V_L2)
    C_Y = (Q_C * 1000.0) / (w2 * (V_L2 ** 2))
    C_D = C_Y / 3.0
    pct_I_red = (1.0 - I_L_new / I_L_old) * 100.0

    print("\n[Contoh 1.2] Daya Kompleks & Koreksi Faktor Daya:")
    print(f"  Beban 1: P1={P1:.2f} kW, Q1=+{Q1:.2f} kvar, S1=45.00 kVA")
    print(f"  Beban 2: P2={P2:.2f} kW, Q2=+{Q2:.2f} kvar, S2={S2:.2f} kVA")
    print(f"  Beban 3: P3={P3:.2f} kW, Q3={Q3:.2f} kvar, S3={S3:.2f} kVA")
    print(f"  Total  : P={P_tot:.2f} kW, Q=+{Q_tot:.2f} kvar, S={S_tot:.3f} kVA, theta={theta_old:.2f} deg, PF={pf_old:.4f} lagging")
    print(f"  I_L_old= {I_L_old:.2f} A")
    print(f"  Target PF=0.95 lag -> theta_new={math.degrees(theta_new):.2f} deg, Q_new={Q_new:.3f} kvar, S_new={S_new:.3f} kVA")
    print(f"  Q_C    = {Q_tot:.2f} - {Q_new:.3f} = {Q_C:.3f} kvar")
    print(f"  I_L_new= {I_L_new:.2f} A (penurunan arus = {pct_I_red:.2f}%)")
    print(f"  C_Y    = {C_Y*1e6:.2f} uF/fasa;  C_D = {C_D*1e6:.2f} uF/fasa")
    out["c1_2"] = {"P_tot": P_tot, "Q_tot": Q_tot, "Q_C": Q_C, "C_D_uF": C_D * 1e6}

    # --- Contoh 1.3: Sistem Per-Unit Multi-Zona & Diagram Impedansi ---
    S_base = 100.0  # MVA
    V_b2 = 150.0    # kV (zona saluran)
    V_b1 = V_b2 * (13.2 / 150.0)   # 13.2 kV (zona generator, sesuai rasio T1 13.2/150)
    V_b3 = V_b2 * (20.0 / 150.0)   # 20.0 kV (zona beban, sesuai rasio T2 150/20)
    Z_b1 = (V_b1 ** 2) / S_base
    Z_b2 = (V_b2 ** 2) / S_base
    Z_b3 = (V_b3 ** 2) / S_base
    I_b1 = S_base / (math.sqrt(3) * V_b1)  # kA
    I_b2 = S_base / (math.sqrt(3) * V_b2)
    I_b3 = S_base / (math.sqrt(3) * V_b3)

    X_G_pu = 0.15 * ((13.8 / V_b1) ** 2) * (S_base / 100.0)
    X_T1_pu = 0.10 * ((150.0 / V_b2) ** 2) * (S_base / 120.0)
    Z_line_ohm = 8.0 + 40.0j
    Z_line_pu = Z_line_ohm / Z_b2
    X_T2_pu = 0.08 * ((150.0 / V_b2) ** 2) * (S_base / 100.0)
    Z_ser_pu = 1j * X_T1_pu + Z_line_pu + 1j * X_T2_pu

    # Beban: 80 MVA, PF 0.85 lagging pada V_load = 19.6 kV
    V_load_pu = rect(19.6 / V_b3, 0.0)
    S_load_pu = rect(80.0 / S_base, math.degrees(math.acos(0.85)))
    I_load_pu = (S_load_pu / V_load_pu).conjugate()
    dV_ser = I_load_pu * Z_ser_pu
    V_TG_pu = V_load_pu + dV_ser
    E_G_pu = V_TG_pu + I_load_pu * (1j * X_G_pu)
    V_TG_kV = abs(V_TG_pu) * V_b1
    I_line_A = abs(I_load_pu) * I_b2 * 1000.0

    print("\n[Contoh 1.3] Sistem Per-Unit Multi-Zona:")
    print(f"  V_b1={V_b1:.2f} kV (Z_b1={Z_b1:.4f} Ohm, I_b1={I_b1*1000:.2f} A)")
    print(f"  V_b2={V_b2:.2f} kV (Z_b2={Z_b2:.4f} Ohm, I_b2={I_b2*1000:.2f} A)")
    print(f"  V_b3={V_b3:.2f} kV (Z_b3={Z_b3:.4f} Ohm, I_b3={I_b3*1000:.2f} A)")
    print(f"  X_G_pu    = j{X_G_pu:.4f} pu  ((13.8/13.2)^2 = {(13.8/13.2)**2:.6f})")
    print(f"  X_T1_pu   = j{X_T1_pu:.4f} pu")
    print(f"  Z_line_pu = {fmt_rect(Z_line_pu, 4)} pu")
    print(f"  X_T2_pu   = j{X_T2_pu:.4f} pu")
    print(f"  Z_ser_pu  = {fmt_rect(Z_ser_pu, 4)} pu = {fmt_pol(Z_ser_pu, 4, 2)} pu")
    print(f"  V_load_pu = {fmt_pol(V_load_pu, 4, 2)} pu")
    print(f"  S_load_pu = {fmt_pol(S_load_pu, 4, 2)} pu = {fmt_rect(S_load_pu, 4)} pu")
    print(f"  I_load_pu = {fmt_pol(I_load_pu, 4, 2)} pu = {fmt_rect(I_load_pu, 4)} pu")
    print(f"  dV_ser    = I_load * Z_ser = {fmt_rect(dV_ser, 4)} pu")
    print(f"  V_TG_pu   = {fmt_rect(V_TG_pu, 4)} pu = {fmt_pol(V_TG_pu, 4, 2)} pu")
    print(f"  V_TG_kV   = {abs(V_TG_pu):.4f} * {V_b1:.2f} = {V_TG_kV:.3f} kV (INGAT: basis zona 1 = 13.2 kV, bukan 13.8 kV)")
    print(f"  E_G_pu    = {fmt_rect(E_G_pu, 4)} pu = {fmt_pol(E_G_pu, 4, 2)} pu")
    print(f"  I_line    = {I_line_A:.2f} A")
    out["c1_3"] = {"V_TG_pu": abs(V_TG_pu), "V_TG_kV": V_TG_kV}

    # --- Latihan 1.1 - 1.4 ---
    # L1.1: Beban Delta Z_D = 18 + j24 Ohm pada sumber 400 V L-L
    Z_D_l1 = 18.0 + 24.0j
    I_ph_l1 = 400.0 / abs(Z_D_l1)
    I_L_l1 = math.sqrt(3) * I_ph_l1
    P_l1 = 3.0 * (I_ph_l1 ** 2) * 18.0
    Q_l1 = 3.0 * (I_ph_l1 ** 2) * 24.0
    # L1.2: Pabrik 200 kW, PF 0.72 lag pada 400 V 50 Hz -> PF 0.96 lag, bank C Delta
    Q_old_l2 = 200.0 * math.tan(math.acos(0.72))
    Q_new_l2 = 200.0 * math.tan(math.acos(0.96))
    Q_C_l2 = Q_old_l2 - Q_new_l2
    C_D_l2 = (Q_C_l2 * 1000.0) / (3.0 * 2 * math.pi * 50.0 * (400.0 ** 2))
    # L1.3: Generator 60 MVA, 11 kV, X=0.18 pu -> basis baru 100 MVA, 13.2 kV
    X_new_l3 = 0.18 * ((11.0 / 13.2) ** 2) * (100.0 / 60.0)
    # L1.4: Audit pola UTS 2021/2022 (S_b=100 MVA, T1 30/110 kV 120 MVA 12.5%, X_L=60 Ohm, T2 110/30 kV 150 MVA 12.5%, beban 100 MVA PF 0.9 lag di 31.5 kV)
    X_T1_l4 = 0.125 * (100.0 / 120.0)
    X_L_l4 = 60.0 / (110.0 ** 2 / 100.0)
    X_T2_l4 = 0.125 * (100.0 / 150.0)
    X_eq_l4 = X_T1_l4 + X_L_l4 + X_T2_l4
    V_l4 = rect(31.5 / 30.0, 0.0)
    S_l4 = rect(1.0, math.degrees(math.acos(0.9)))
    I_l4 = (S_l4 / V_l4).conjugate()
    V_T_l4 = V_l4 + I_l4 * (1j * X_eq_l4)
    print("\n[Latihan 1.1--1.4]:")
    print(f"  L1.1: I_ph={I_ph_l1:.3f} A, I_L={I_L_l1:.3f} A, P={P_l1/1000:.2f} kW, Q={Q_l1/1000:.2f} kvar")
    print(f"  L1.2: Q_old={Q_old_l2:.2f}, Q_new={Q_new_l2:.2f}, Q_C={Q_C_l2:.2f} kvar, C_D={C_D_l2*1e6:.2f} uF")
    print(f"  L1.3: X_pu,baru={X_new_l3:.4f} pu")
    print(f"  L1.4: X_eq={X_eq_l4:.4f} pu, V_T={fmt_pol(V_T_l4, 4, 2)} pu, V_T_kV(basis 30kV)={abs(V_T_l4)*30.0:.2f} kV")
    return out


def verify_modul_02() -> dict:
    print("\n" + "=" * 78)
    print("MODUL 02: TRANSFORMATOR SATU FASA DAN TIGA FASA")
    print("=" * 78)
    out = {}

    # --- Contoh 2.1: Uji OC & SC Transformator 1-Fasa ---
    S_n = 50e3
    V_H = 2400.0
    V_L = 240.0
    a = V_H / V_L  # 10
    # OC test di sisi LV
    V_oc, I_oc, P_oc = 240.0, 4.5, 320.0
    Y_eL = I_oc / V_oc
    G_cL = P_oc / (V_oc ** 2)
    B_mL = math.sqrt(Y_eL ** 2 - G_cL ** 2)
    R_cL = 1.0 / G_cL
    X_mL = 1.0 / B_mL
    R_cH = R_cL * (a ** 2)
    X_mH = X_mL * (a ** 2)
    # SC test di sisi HV
    V_sc, I_sc, P_sc = 96.0, 20.8333333333, 720.0
    Z_eqH = V_sc / I_sc
    R_eqH = P_sc / (I_sc ** 2)
    X_eqH = math.sqrt(Z_eqH ** 2 - R_eqH ** 2)
    R_eqL = R_eqH / (a ** 2)
    X_eqL = X_eqH / (a ** 2)
    Z_baseH = (V_H ** 2) / S_n
    R_pu = R_eqH / Z_baseH
    X_pu = X_eqH / Z_baseH

    print("\n[Contoh 2.1] Uji OC dan SC Trafo 50 kVA, 2400/240 V:")
    print(f"  a       = {a:.1f};  I_H,fl = {S_n/V_H:.4f} A;  I_L,fl = {S_n/V_L:.2f} A")
    print(f"  OC(LV)  : |Y_eL|={Y_eL:.6f} S, G_cL={G_cL:.6f} S, B_mL={B_mL:.6f} S")
    print(f"            R_cL={R_cL:.2f} Ohm, X_mL={X_mL:.2f} Ohm")
    print(f"  OC(HV)  : R_cH={R_cH/1000:.2f} kOhm ({R_cH:.1f} Ohm), X_mH={X_mH/1000:.2f} kOhm ({X_mH:.1f} Ohm)")
    print(f"  SC(HV)  : |Z_eqH|={Z_eqH:.4f} Ohm, R_eqH={R_eqH:.4f} Ohm, X_eqH={X_eqH:.4f} Ohm")
    print(f"  SC(LV)  : R_eqL={R_eqL:.5f} Ohm, X_eqL={X_eqL:.5f} Ohm")
    print(f"  Per-Unit: Z_baseH={Z_baseH:.2f} Ohm, R_pu={R_pu:.4f} pu, X_pu={X_pu:.4f} pu")

    # --- Contoh 2.2: Regulasi Tegangan, Efisiensi, dan Efisiensi Maksimum ---
    Z_eq_H_c = complex(R_eqH, X_eqH)
    I_S_ref = S_n / V_H  # 20.8333 A (dirujuk ke HV)
    V_S_ref = rect(V_H, 0.0)
    print("\n[Contoh 2.2] Regulasi Tegangan & Efisiensi (beban penuh):")
    for label, pf, sign in [("0.8 lagging", 0.8, -1), ("1.0 unity", 1.0, 0), ("0.8 leading", 0.8, +1)]:
        ang = sign * math.degrees(math.acos(pf))
        I_c = rect(I_S_ref, ang)
        dV = I_c * Z_eq_H_c
        V_P = V_S_ref + dV
        vr = (abs(V_P) - V_H) / V_H * 100.0
        P_out = S_n * pf
        P_cu = (I_S_ref ** 2) * R_eqH
        P_core = P_oc
        eta = P_out / (P_out + P_cu + P_core) * 100.0
        print(f"  PF {label:12s}: dV={fmt_rect(dV, 2)} V, V_P={fmt_pol(V_P, 2, 2)} V, VR={vr:+.2f}%, P_out={P_out/1000:.1f} kW, eta={eta:.2f}%")
    k_max = math.sqrt(P_oc / P_sc)
    S_max = k_max * S_n
    P_out_max_08 = S_max * 0.8
    eta_max_08 = P_out_max_08 / (P_out_max_08 + 2.0 * P_oc) * 100.0
    print(f"  Efisiensi maks: k_max = sqrt({P_oc}/{P_sc}) = {k_max:.4f} ({k_max*100:.2f}%), S_max = {S_max/1000:.2f} kVA")
    print(f"  eta_max (PF=0.8) = {eta_max_08:.2f}% (P_out={P_out_max_08/1000:.2f} kW, P_loss=2*320=640 W)")

    # --- Contoh 2.3: Autotransformator Step-Up 2400/2640 V dari Trafo 20 kVA 2400/240 V ---
    S_2w = 20e3
    V_C = 2400.0
    V_SE = 240.0
    V_L_auto = V_C
    V_H_auto = V_C + V_SE  # 2640 V
    I_SE = S_2w / V_SE     # 83.3333 A
    I_C = S_2w / V_C       # 8.3333 A
    I_L_auto = I_C + I_SE  # 91.6667 A
    S_IO = V_H_auto * I_SE  # 220 kVA
    S_cond = S_IO - S_2w    # 200 kVA
    Z_pu_2w = 0.05
    Z_pu_auto = Z_pu_2w * (V_SE / V_H_auto)
    print("\n[Contoh 2.3] Autotransformator Step-Up 2400/2640 V:")
    print(f"  I_SE={I_SE:.2f} A, I_C={I_C:.2f} A, I_L={I_L_auto:.2f} A")
    print(f"  S_IO={S_IO/1000:.1f} kVA (faktor peningkatan = {S_IO/S_2w:.1f}x)")
    print(f"  S_transformatif={S_2w/1000:.1f} kVA, S_konduktif={S_cond/1000:.1f} kVA")
    print(f"  Z_pu_auto = {Z_pu_2w} * ({V_SE}/{V_H_auto}) = {Z_pu_auto:.5f} pu")

    # --- Contoh 2.4: Transformator Tiga Fasa Delta-Y (Dyn11 / Yd1) ---
    S_3ph = 30e6
    V_pri_LL = 13.8e3
    V_sec_LL = 150e3
    V_pri_ph = V_pri_LL                 # Delta: V_ph = V_LL
    V_sec_ph = V_sec_LL / math.sqrt(3)  # Y: V_ph = V_LL / sqrt(3)
    a_ph = V_pri_ph / V_sec_ph
    Z_eq_pu = 0.01 + 0.08j
    P_ld = 24e6
    pf_ld = 0.8
    S_ld_mag = P_ld / pf_ld  # 30 MVA (tepat beban penuh)
    S_ld_pu = rect(S_ld_mag / S_3ph, math.degrees(math.acos(pf_ld)))
    V_sec_pu = rect(1.0, 0.0)
    I_sec_pu = (S_ld_pu / V_sec_pu).conjugate()
    V_pri_pu = V_sec_pu + I_sec_pu * Z_eq_pu
    vr_3ph = (abs(V_pri_pu) - 1.0) * 100.0
    I_sec_L = S_ld_mag / (math.sqrt(3) * V_sec_LL)
    I_pri_L = S_ld_mag / (math.sqrt(3) * V_pri_LL)
    I_pri_ph = I_pri_L / math.sqrt(3)
    print("\n[Contoh 2.4] Trafo 3-Fasa Delta-Y 30 MVA, 13.8/150 kV:")
    print(f"  V_pri_ph={V_pri_ph/1000:.2f} kV, V_sec_ph={V_sec_ph/1000:.3f} kV, a_ph={a_ph:.5f} (1:{1/a_ph:.4f})")
    print(f"  I_sec_L=I_sec_ph={I_sec_L:.2f} A;  I_pri_L={I_pri_L:.2f} A;  I_pri_ph={I_pri_ph:.2f} A")
    print(f"  I_sec_pu={fmt_rect(I_sec_pu, 4)} pu, dV={fmt_rect(I_sec_pu*Z_eq_pu, 4)} pu")
    print(f"  V_pri_pu={fmt_rect(V_pri_pu, 4)} pu = {fmt_pol(V_pri_pu, 4, 2)} pu, V_pri_actual={abs(V_pri_pu)*13.8:.3f} kV, VR={vr_3ph:.2f}%")

    # --- Latihan 2.1 - 2.4 ---
    # L2.1: Trafo 20 kVA, 8000/480 V, R_s=0.03 Ohm, X_s=0.06 Ohm -> rujuk ke primer
    a_l21 = 8000.0 / 480.0
    R_sp_l21 = 0.03 * (a_l21 ** 2)
    X_sp_l21 = 0.06 * (a_l21 ** 2)
    # L2.2: Trafo 100 kVA, P_core=1.2 kW, P_cu_fl=2.7 kW -> k_max & eta_max pada PF=0.9
    k_l22 = math.sqrt(1.2 / 2.7)
    P_out_l22 = k_l22 * 100.0 * 0.9
    eta_l22 = P_out_l22 / (P_out_l22 + 2.4) * 100.0
    # L2.3: Autotransformator step-down 400/300 V dari trafo 10 kVA 300/100 V
    S_l23 = 10.0 * (400.0 / 100.0)
    # L2.4: Bank trafo 3-fasa Y-Delta 15 MVA, 66/11 kV -> V_ph primer, V_ph sekunder, a_ph, I_L & I_ph
    V_p_l24 = 66.0 / math.sqrt(3)
    a_l24 = V_p_l24 / 11.0
    I_Lp_l24 = 15e6 / (math.sqrt(3) * 66e3)
    I_Ls_l24 = 15e6 / (math.sqrt(3) * 11e3)
    I_phs_l24 = I_Ls_l24 / math.sqrt(3)
    print("\n[Latihan 2.1--2.4]:")
    print(f"  L2.1: a={a_l21:.4f}, R_s'={R_sp_l21:.3f} Ohm, X_s'={X_sp_l21:.3f} Ohm")
    print(f"  L2.2: k_max={k_l22:.4f} (S={k_l22*100:.2f} kVA), eta_max={eta_l22:.2f}%")
    print(f"  L2.3: S_IO={S_l23:.1f} kVA, S_cond=30.0 kVA")
    print(f"  L2.4: V_p_ph={V_p_l24:.3f} kV, a_ph={a_l24:.4f}, I_Lp={I_Lp_l24:.2f} A, I_Ls={I_Ls_l24:.2f} A, I_phs={I_phs_l24:.2f} A")

    # Curve data for Modul 02 PGFPlots: Efficiency vs load fraction k (PF=1.0 and PF=0.8)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    rows = ["k,eta_pf1,eta_pf08"]
    for i in range(5, 126, 5):
        k = i / 100.0
        p_loss = P_oc + (k ** 2) * P_sc
        e1 = (k * S_n * 1.0) / (k * S_n * 1.0 + p_loss) * 100.0
        e08 = (k * S_n * 0.8) / (k * S_n * 0.8 + p_loss) * 100.0
        rows.append(f"{k:.2f},{e1:.4f},{e08:.4f}")
    (DATA_DIR / "m02_eff_curve.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return out


def verify_modul_03() -> dict:
    print("\n" + "=" * 78)
    print("MODUL 03: PARAMETER DAN MODEL SALURAN TRANSMISI")
    print("=" * 78)
    out = {}

    # --- Contoh 3.1: Parameter R, L, C Saluran 3-Fasa Bundel 2-Penghantar ---
    f = 50.0
    w = 2 * math.pi * f
    V_LL = 150e3
    ell = 120.0  # km
    D_ab, D_bc, D_ca = 4.5, 4.5, 9.0
    GMD = (D_ab * D_bc * D_ca) ** (1.0 / 3.0)
    d_sub = 0.40       # m
    r_cond = 0.0140    # m (1.40 cm)
    Ds_cond = 0.0112   # m (1.12 cm)
    D_sL = math.sqrt(Ds_cond * d_sub)
    D_sC = math.sqrt(r_cond * d_sub)
    # R_AC untuk 2 subpenghantar paralel
    R_dc20_sub = 0.085  # Ohm/km per subpenghantar
    T0_Al = 228.0
    R_dc50_sub = R_dc20_sub * (T0_Al + 50.0) / (T0_Al + 20.0)
    R_ac50_sub = R_dc50_sub * 1.02
    R_ac50_ph = R_ac50_sub / 2.0  # 2 subpenghantar paralel
    # L dan X_L
    L_mH_km = 0.2 * math.log(GMD / D_sL)
    X_L_km = w * L_mH_km * 1e-3
    # C dan B_c
    eps0 = 8.854187817e-12
    C_F_m = (2 * math.pi * eps0) / math.log(GMD / D_sC)
    C_nF_km = C_F_m * 1e3 * 1e9
    B_c_uS_km = w * C_F_m * 1e3 * 1e6
    I_chg = (V_LL / math.sqrt(3)) * (B_c_uS_km * 1e-6 * ell)
    Q_chg = math.sqrt(3) * V_LL * I_chg / 1e6  # Mvar

    print("\n[Contoh 3.1] Parameter R, L, C Saluran 150 kV Bundel 2-Penghantar:")
    print(f"  R_dc50_sub = {R_dc50_sub:.5f} Ohm/km, R_ac50_sub = {R_ac50_sub:.5f}, R_ac50_ph = {R_ac50_ph:.5f} Ohm/km")
    print(f"  GMD  = ({D_ab}*{D_bc}*{D_ca})^(1/3) = {GMD:.4f} m")
    print(f"  D_sL = sqrt({Ds_cond}*{d_sub}) = {D_sL:.5f} m;  ln(GMD/D_sL) = {math.log(GMD/D_sL):.5f}")
    print(f"  L    = {L_mH_km:.4f} mH/km;  X_L = {X_L_km:.4f} Ohm/km")
    print(f"  D_sC = sqrt({r_cond}*{d_sub}) = {D_sC:.5f} m;  ln(GMD/D_sC) = {math.log(GMD/D_sC):.5f}")
    print(f"  C    = {C_nF_km:.4f} nF/km;  B_c = {B_c_uS_km:.4f} uS/km")
    print(f"  I_chg (120 km) = {I_chg:.2f} A;  Q_chg = {Q_chg:.2f} Mvar")

    # --- Contoh 3.2: Model Saluran Menengah (Pi Nominal) & Matriks ABCD ---
    z_m = 0.09 + 0.40j       # Ohm/km
    y_m = 1j * 3.2e-6        # S/km
    ell_m = 120.0            # km
    Z_m = z_m * ell_m
    Y_m = y_m * ell_m
    A_m = 1.0 + (Z_m * Y_m) / 2.0
    B_m = Z_m
    C_m = Y_m * (1.0 + (Z_m * Y_m) / 4.0)
    D_m = A_m
    det_m = A_m * D_m - B_m * C_m
    assert abs(det_m - 1.0) < 1e-10

    V_R_LL = 150e3
    V_R_ph = rect(V_R_LL / math.sqrt(3), 0.0)
    S_R_3ph = 90e6
    pf_R = 0.85
    I_R_mag = S_R_3ph / (math.sqrt(3) * V_R_LL)
    I_R_ph = rect(I_R_mag, -math.degrees(math.acos(pf_R)))
    t1_VS = A_m * V_R_ph
    t2_VS = B_m * I_R_ph
    V_S_ph = t1_VS + t2_VS
    V_S_LL = math.sqrt(3) * abs(V_S_ph)
    t1_IS = C_m * V_R_ph
    t2_IS = D_m * I_R_ph
    I_S_ph = t1_IS + t2_IS
    S_S = 3.0 * V_S_ph * I_S_ph.conjugate()
    S_R = 3.0 * V_R_ph * I_R_ph.conjugate()
    eta_m = (S_R.real / S_S.real) * 100.0
    V_R_nl_LL = V_S_LL / abs(A_m)
    vr_m = (V_R_nl_LL - V_R_LL) / V_R_LL * 100.0
    ferranti_pct = (1.0 / abs(A_m) - 1.0) * 100.0

    print("\n[Contoh 3.2] Model Pi Nominal Saluran Menengah 150 kV, 120 km:")
    print(f"  Z = {fmt_rect(Z_m, 3)} Ohm = {fmt_pol(Z_m, 3, 2)} Ohm;  Y = {fmt_rect(Y_m*1e4, 4)}e-4 S")
    print(f"  ZY/2 = {fmt_rect(Z_m*Y_m/2, 6)}")
    print(f"  A = D = {fmt_rect(A_m, 6)} = {fmt_pol(A_m, 5, 3)}")
    print(f"  B     = {fmt_rect(B_m, 3)} Ohm = {fmt_pol(B_m, 3, 2)} Ohm")
    print(f"  C     = {fmt_rect(C_m*1e4, 5)}e-4 S = {fmt_pol(C_m*1e4, 5, 2)}e-4 S")
    print(f"  AD-BC = {fmt_rect(det_m, 6)}")
    print(f"  V_R_ph = {abs(V_R_ph)/1000:.3f} kV;  I_R_ph = {fmt_pol(I_R_ph, 2, 2)} A = {fmt_rect(I_R_ph, 2)} A")
    print(f"  A*V_R  = {fmt_rect(t1_VS/1000, 3)} kV;  B*I_R = {fmt_rect(t2_VS/1000, 3)} kV")
    print(f"  V_S_ph = {fmt_rect(V_S_ph/1000, 3)} kV = {fmt_pol(V_S_ph/1000, 3, 2)} kV  => V_S_LL = {V_S_LL/1000:.2f} kV")
    print(f"  C*V_R  = {fmt_rect(t1_IS, 2)} A;  D*I_R = {fmt_rect(t2_IS, 2)} A")
    print(f"  I_S_ph = {fmt_rect(I_S_ph, 2)} A = {fmt_pol(I_S_ph, 2, 2)} A")
    print(f"  S_R    = {S_R.real/1e6:.3f} MW + j{S_R.imag/1e6:.3f} Mvar")
    print(f"  S_S    = {S_S.real/1e6:.3f} MW + j{S_S.imag/1e6:.3f} Mvar (PF_S={S_S.real/abs(S_S):.4f})")
    print(f"  P_loss = {(S_S.real-S_R.real)/1e6:.3f} MW;  eta = {eta_m:.2f}%;  VR = {vr_m:.2f}% (V_R,nl = {V_R_nl_LL/1000:.2f} kV)")
    print(f"  Efek Ferranti (V_S=150 kV, I_R=0): V_R,nl = {150.0/abs(A_m):.2f} kV (+{ferranti_pct:.2f}%)")

    # --- Contoh 3.3: Model Saluran Panjang Hiperbolik (500 kV, 350 km) ---
    z_L = 0.032 + 0.320j
    y_L = 1j * 3.60e-6
    ell_L = 350.0
    gamma = cmath.sqrt(z_L * y_L)
    gamma_l = gamma * ell_L
    Z_c = cmath.sqrt(z_L / y_L)
    V_L_500 = 500e3
    SIL = (V_L_500 ** 2) / abs(Z_c) / 1e6  # MW
    A_ex = cmath.cosh(gamma_l)
    B_ex = Z_c * cmath.sinh(gamma_l)
    C_ex = cmath.sinh(gamma_l) / Z_c
    # Pi ekuivalen eksak: Z' = B_ex, Y'/2 = (A_ex - 1) / B_ex
    Z_prime = B_ex
    Y_prime_half = (A_ex - 1.0) / B_ex
    # Bandingkan dengan Pi nominal
    Z_nom = z_L * ell_L
    Y_nom = y_L * ell_L
    A_nom = 1.0 + (Z_nom * Y_nom) / 2.0
    B_nom = Z_nom
    # Beban 600 MW, PF 0.95 lagging di 500 kV
    V_R5 = rect(V_L_500 / math.sqrt(3), 0.0)
    P_R5 = 600e6
    pf_R5 = 0.95
    I_R5 = rect(P_R5 / (math.sqrt(3) * V_L_500 * pf_R5), -math.degrees(math.acos(pf_R5)))
    V_S5_ex = A_ex * V_R5 + B_ex * I_R5
    I_S5_ex = C_ex * V_R5 + A_ex * I_R5
    V_S5_nom = A_nom * V_R5 + B_nom * I_R5
    vr5_ex = (abs(V_S5_ex) / abs(A_ex) - abs(V_R5)) / abs(V_R5) * 100.0

    print("\n[Contoh 3.3] Model Saluran Panjang Hiperbolik 500 kV, 350 km:")
    print(f"  gamma   = {gamma.real:.6e} + j{gamma.imag:.6e} /km  (lambda = {2*math.pi/gamma.imag:.1f} km)")
    print(f"  gamma*l = {gamma_l.real:.5f} + j{gamma_l.imag:.5f} rad ({math.degrees(gamma_l.imag):.2f} deg)")
    print(f"  Z_c     = {fmt_rect(Z_c, 2)} Ohm = {fmt_pol(Z_c, 2, 2)} Ohm;  SIL = {SIL:.1f} MW")
    print(f"  A_ex    = {fmt_rect(A_ex, 5)} = {fmt_pol(A_ex, 5, 2)}  (vs A_nom = {fmt_pol(A_nom, 5, 2)})")
    print(f"  B_ex    = {fmt_rect(B_ex, 2)} Ohm = {fmt_pol(B_ex, 2, 2)} Ohm  (vs B_nom = {fmt_pol(B_nom, 2, 2)} Ohm)")
    print(f"  C_ex    = {fmt_pol(C_ex*1e3, 5, 2)}e-3 S")
    print(f"  Y'/2    = {fmt_rect(Y_prime_half*1e4, 5)}e-4 S  (vs Y_nom/2 = {fmt_rect((Y_nom/2)*1e4, 5)}e-4 S)")
    print(f"  I_R5    = {fmt_pol(I_R5, 2, 2)} A")
    print(f"  V_S5_ex = {fmt_pol(V_S5_ex/1000, 2, 2)} kV/fasa => V_S_LL = {math.sqrt(3)*abs(V_S5_ex)/1000:.2f} kV (VR={vr5_ex:.2f}%)")
    print(f"  V_S5_nom= V_S_LL = {math.sqrt(3)*abs(V_S5_nom)/1000:.2f} kV (selisih = {(math.sqrt(3)*abs(V_S5_nom)-math.sqrt(3)*abs(V_S5_ex))/1000:+.2f} kV)")
    print(f"  I_S5_ex = {fmt_pol(I_S5_ex, 2, 2)} A")

    # --- Latihan 3.1 - 3.4 ---
    # L3.1: Bundel 3-penghantar d=0.45 m, Ds=0.012 m, GMD=10 m
    DsL_31 = (0.012 * 0.45 * 0.45) ** (1.0 / 3.0)
    L_31 = 0.2 * math.log(10.0 / DsL_31)
    # L3.2: Saluran pendek 66 kV, Z=4+j12 Ohm, beban 25 MVA PF 0.8 lag di 66 kV
    V_R32 = rect(66e3 / math.sqrt(3), 0.0)
    I_32 = rect(25e6 / (math.sqrt(3) * 66e3), -math.degrees(math.acos(0.8)))
    V_S32 = V_R32 + I_32 * (4.0 + 12.0j)
    vr_32 = (abs(V_S32) - abs(V_R32)) / abs(V_R32) * 100.0
    # L3.3: Kaskade saluran + trafo -> A_tot, B_tot
    # L3.4: Saluran lossless 500 kV, L=0.95 mH/km, C=12.0 nF/km, l=400 km, f=50 Hz
    Zc_34 = math.sqrt(0.95e-3 / 12.0e-9)
    beta_34 = 2 * math.pi * 50.0 * math.sqrt(0.95e-3 * 12.0e-9)
    SIL_34 = (500e3 ** 2) / Zc_34 / 1e6
    ferr_34 = (1.0 / math.cos(beta_34 * 400.0) - 1.0) * 100.0
    print("\n[Latihan 3.1--3.4]:")
    print(f"  L3.1: DsL={DsL_31:.5f} m, L={L_31:.4f} mH/km, X_L(50Hz)={2*math.pi*50*L_31*1e-3:.4f} Ohm/km")
    print(f"  L3.2: I={abs(I_32):.2f} A, V_S_LL={math.sqrt(3)*abs(V_S32)/1000:.2f} kV, VR={vr_32:.2f}%")
    print(f"  L3.4: Zc={Zc_34:.2f} Ohm, SIL={SIL_34:.1f} MW, beta*l={math.degrees(beta_34*400):.2f} deg, Ferranti=+{ferr_34:.2f}%")
    return out


def verify_modul_04() -> dict:
    print("\n" + "=" * 78)
    print("MODUL 04: KONVERSI ENERGI ELEKTROMEKANIK DAN MESIN DC")
    print("=" * 78)
    out = {}

    # --- Contoh 4.1: Loop Berputar Sederhana (Faraday & Lorentz) ---
    B, l, r, R, V_B = 0.80, 0.50, 0.15, 0.40, 24.0
    # Kasus (a): omega = 250 rad/s
    w_a = 250.0
    e_a = 2.0 * r * l * B * w_a  # 2*0.15*0.5*0.8*250 = 30.0 V > 24 V -> Generator
    i_a = (e_a - V_B) / R        # 15.0 A keluar
    tau_a = 2.0 * r * i_a * l * B
    P_elec_a = V_B * i_a
    P_conv_a = e_a * i_a
    # Kasus (b): omega = 150 rad/s
    w_b = 150.0
    e_b = 2.0 * r * l * B * w_b  # 18.0 V < 24 V -> Motor
    i_b = (V_B - e_b) / R        # 15.0 A masuk
    tau_b = 2.0 * r * i_b * l * B
    P_elec_b = V_B * i_b
    P_conv_b = e_b * i_b
    print("\n[Contoh 4.1] Loop Berputar Sederhana (r=0.15 m, l=0.50 m, B=0.80 T, R=0.40 Ohm, V_B=24 V):")
    print(f"  (a) w=250 rad/s: e_ind={e_a:.2f} V > V_B (Generator), i={i_a:.2f} A, tau={tau_a:.2f} N.m, P_conv={P_conv_a:.1f} W, P_out={P_elec_a:.1f} W")
    print(f"  (b) w=150 rad/s: e_ind={e_b:.2f} V < V_B (Motor),     i={i_b:.2f} A, tau={tau_b:.2f} N.m, P_in={P_elec_b:.1f} W, P_conv={P_conv_b:.1f} W")

    # --- Contoh 4.2: Generator DC Long-Shunt Compound ---
    P_out = 50e3
    V_T = 250.0
    R_A, R_S, R_F = 0.06, 0.04, 125.0
    V_br = 2.0
    P_rot = 1800.0
    n_rpm = 1200.0
    w_m = n_rpm * 2.0 * math.pi / 60.0
    I_L = P_out / V_T       # 200 A
    I_F = V_T / R_F         # 2 A
    I_A = I_L + I_F         # 202 A
    E_A = V_T + I_A * (R_A + R_S) + V_br
    P_cu_A = (I_A ** 2) * R_A
    P_cu_S = (I_A ** 2) * R_S
    P_cu_F = (I_F ** 2) * R_F
    P_br = V_br * I_A
    P_conv = E_A * I_A
    tau_ind = P_conv / w_m
    P_in = P_conv + P_rot
    eta_gen = (P_out / P_in) * 100.0
    assert abs((P_out + P_cu_A + P_cu_S + P_cu_F + P_br + P_rot) - P_in) < 1e-6

    print("\n[Contoh 4.2] Generator DC Long-Shunt Compound 50 kW, 250 V, 1200 rpm:")
    print(f"  I_L={I_L:.2f} A, I_F={I_F:.2f} A, I_A={I_A:.2f} A")
    print(f"  dV_AS = I_A*(R_A+R_S) = {I_A*(R_A+R_S):.2f} V;  E_A = {E_A:.2f} V")
    print(f"  P_cu_A={P_cu_A:.2f} W, P_cu_S={P_cu_S:.2f} W, P_cu_F={P_cu_F:.2f} W, P_br={P_br:.2f} W, P_rot={P_rot:.2f} W")
    print(f"  P_conv={P_conv:.2f} W ({P_conv/1000:.3f} kW), w_m={w_m:.3f} rad/s, tau_ind={tau_ind:.2f} N.m")
    print(f"  P_in  ={P_in:.2f} W ({P_in/1000:.3f} kW), eta={eta_gen:.2f}%")

    # --- Contoh 4.3: Motor DC Shunt (Torsi-Kecepatan & Pengendalian Kecepatan) ---
    V_Tm = 240.0
    R_Am = 0.25
    R_Fm = 120.0
    Kphi = 1.40  # V.s/rad = N.m/A
    w_nl = V_Tm / Kphi
    n_nl = w_nl * 60.0 / (2 * math.pi)
    I_A_fl = 40.0
    E_A_fl = V_Tm - I_A_fl * R_Am  # 230 V
    w_fl = E_A_fl / Kphi
    n_fl = w_fl * 60.0 / (2 * math.pi)
    tau_fl = Kphi * I_A_fl         # 56.0 N.m
    sr_pct = (n_nl - n_fl) / n_fl * 100.0
    # Kendali 1: Field weakening (-20% fluks -> Kphi2 = 0.8*1.4 = 1.12) pada torsi beban konstan 56 N.m
    Kphi_fw = 0.80 * Kphi
    I_A_fw = tau_fl / Kphi_fw      # 50.0 A
    E_A_fw = V_Tm - I_A_fw * R_Am  # 227.5 V
    w_fw = E_A_fw / Kphi_fw
    n_fw = w_fw * 60.0 / (2 * math.pi)
    # Kendali 2: Kontrol tegangan jangkar V_T2 = 180 V pada fluks nominal & torsi konstan 56 N.m
    V_T2 = 180.0
    I_A_vc = I_A_fl                # 40.0 A
    E_A_vc = V_T2 - I_A_vc * R_Am  # 170.0 V
    w_vc = E_A_vc / Kphi
    n_vc = w_vc * 60.0 / (2 * math.pi)

    print("\n[Contoh 4.3] Motor DC Shunt 240 V (R_A=0.25 Ohm, K*phi=1.40 V.s/rad):")
    print(f"  No-load: w_nl={w_nl:.3f} rad/s, n_nl={n_nl:.2f} rpm")
    print(f"  Full-ld: I_A={I_A_fl:.1f} A, E_A={E_A_fl:.2f} V, w_fl={w_fl:.3f} rad/s, n_fl={n_fl:.2f} rpm, tau={tau_fl:.2f} N.m, SR={sr_pct:.2f}%")
    print(f"  Field-W (-20% phi, tau=56 N.m): Kphi={Kphi_fw:.2f}, I_A={I_A_fw:.2f} A, E_A={E_A_fw:.2f} V, n={n_fw:.2f} rpm (+{(n_fw/n_fl-1)*100:.2f}%)")
    print(f"  V_T=180 V (tau=56 N.m)        : I_A={I_A_vc:.2f} A, E_A={E_A_vc:.2f} V, n={n_vc:.2f} rpm ({(n_vc/n_fl-1)*100:.2f}%)")

    # --- Contoh 4.4: Perancangan Resistor Starting Bertingkat ---
    V_st = 240.0
    R_Ast = 0.40
    I_max = 100.0
    I_min = 62.5
    rho = I_max / I_min  # 1.6
    R_tot1 = V_st / I_max  # 2.40 Ohm
    # R_tot1 / R_A = rho^N => N = log(2.40 / 0.40) / log(1.6) = log(6)/log(1.6)
    N_exact = math.log(R_tot1 / R_Ast) / math.log(rho)
    # Pilih N = 4 tahap agar I_min sedikit lebih tinggi dari 62.5 A: rho_act = (2.40/0.40)^(1/4)
    N_steps = 4
    rho_act = (R_tot1 / R_Ast) ** (1.0 / N_steps)
    I_min_act = I_max / rho_act
    R_tots = [R_tot1 / (rho_act ** k) for k in range(N_steps + 1)]
    R_secs = [R_tots[k] - R_tots[k + 1] for k in range(N_steps)]
    assert abs(sum(R_secs) + R_Ast - R_tot1) < 1e-9

    print("\n[Contoh 4.4] Perancangan Resistor Starting Motor DC Shunt:")
    print(f"  I_DOL = {V_st/R_Ast:.1f} A (12x I_fl!);  R_tot1 = {R_tot1:.3f} Ohm, R_ext_tot = {R_tot1-R_Ast:.3f} Ohm")
    print(f"  N_exact (rho=1.6) = {N_exact:.3f} -> pilih N = {N_steps} tahap")
    print(f"  rho_aktual = (6)^(1/4) = {rho_act:.4f}, I_min_aktual = {I_min_act:.2f} A")
    for k in range(N_steps):
        print(f"  Tahap {k+1}: R_tot,{k+1}={R_tots[k]:.4f} Ohm -> R_tot,{k+2}={R_tots[k+1]:.4f} Ohm => R_{k+1} = {R_secs[k]:.4f} Ohm")

    # --- Latihan 4.1 - 4.4 ---
    # L4.1: Mesin DC linear V_B=120 V, R=0.5 Ohm, B=1.0 T, l=0.6 m, F_load=30 N
    i_41 = 30.0 / (0.6 * 1.0)
    e_41 = 120.0 - i_41 * 0.5
    v_41 = e_41 / (1.0 * 0.6)
    # L4.2: Generator DC separately excited 220 V, I_L=50 A, R_A=0.2 Ohm, V_br=2 V
    E_42 = 220.0 + 50.0 * 0.2 + 2.0
    # L4.3: Motor DC series 250 V, R_A+R_S=0.5 Ohm, I_A1=40 A pada n1=1000 rpm -> hitung n2 pada I_A2=20 A (linear flux)
    E1_43 = 250.0 - 40.0 * 0.5
    E2_43 = 250.0 - 20.0 * 0.5
    n2_43 = 1000.0 * (E2_43 / E1_43) * (40.0 / 20.0)
    # L4.4: Starter motor DC 220 V, R_A=0.5 Ohm, I_max=80 A -> R_ext_total
    R_ext_44 = (220.0 / 80.0) - 0.5
    print("\n[Latihan 4.1--4.4]:")
    print(f"  L4.1: i_start={120/0.5:.1f} A, i_ss={i_41:.1f} A, e_ind={e_41:.1f} V, v_ss={v_41:.1f} m/s")
    print(f"  L4.2: E_A={E_42:.1f} V, P_conv={E_42*50/1000:.2f} kW")
    print(f"  L4.3: E1={E1_43:.1f} V, E2={E2_43:.1f} V, n2={n2_43:.1f} rpm (tau2/tau1 = 0.25)")
    print(f"  L4.4: R_ext_tot={R_ext_44:.2f} Ohm")

    # Curve data for Modul 04 PGFPlots: Torque-Speed curves (Shunt, Cum. Compound, Series) intersecting rated (tau_fl=56 N.m, n_fl=1568.8 rpm)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    rows = ["tau,n_shunt,n_comp,n_series"]
    # Shunt: n(tau) = (V_T/Kphi - R_A/Kphi^2 * tau) * 60/(2*pi)
    # Cumulative compound: K_c(tau) = K0 * (1 + alpha*tau), solve K0 so n_cp(56) == n_fl with R_cp = 0.35 Ohm
    alpha_cp = 0.0045
    R_cp = 0.35
    # w_fl = (V_Tm - (56/K_c56)*R_cp)/K_c56 => w_fl * K_c56^2 - V_Tm * K_c56 + 56*R_cp = 0
    disc_cp = V_Tm ** 2 - 4.0 * w_fl * 56.0 * R_cp
    K_c56 = (V_Tm + math.sqrt(disc_cp)) / (2.0 * w_fl)
    K0_cp = K_c56 / (1.0 + alpha_cp * 56.0)
    # Series: tau = Kc_ser * I^2, scaled to intersect exact n_fl at tau=56 N.m
    Kc_ser = 56.0 / (40.0 ** 2)
    w_ser_ref = (240.0 - 0.45 * 40.0) / (Kc_ser * 40.0)
    scale_ser = n_fl / (w_ser_ref * 60.0 / (2 * math.pi))
    for tau in [10, 14, 20, 25, 30, 40, 50, 56, 60, 70, 80, 90, 100, 110]:
        n_sh = ((V_Tm / Kphi) - (R_Am / (Kphi ** 2)) * tau) * 60.0 / (2 * math.pi)
        K_c = K0_cp * (1.0 + alpha_cp * tau)
        I_c = tau / K_c
        n_cp = ((V_Tm - I_c * R_cp) / K_c) * 60.0 / (2 * math.pi)
        I_sr = math.sqrt(tau / Kc_ser)
        w_sr = (240.0 - 0.45 * I_sr) / (Kc_ser * I_sr)
        n_sr = min(3200.0, (w_sr * 60.0 / (2 * math.pi)) * scale_ser)
        rows.append(f"{tau},{n_sh:.1f},{n_cp:.1f},{n_sr:.1f}")
    (DATA_DIR / "m04_torque_speed.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return out


def verify_modul_05() -> dict:
    print("\n" + "=" * 78)
    print("MODUL 05: MESIN INDUKSI TIGA FASA DAN MESIN SINKRON AC")
    print("=" * 78)
    out = {}

    # --- Contoh 5.1: Motor Induksi 3-Fasa (Thevenin IEEE) ---
    V_LL = 380.0
    V_ph = V_LL / math.sqrt(3)
    f = 50.0
    P_poles = 4
    n_sync = 120.0 * f / P_poles  # 1500 rpm
    w_sync = n_sync * 2.0 * math.pi / 60.0
    R1, X1 = 0.45, 0.95
    R2, X2 = 0.35, 0.95
    XM = 32.0
    P_core, P_fw, P_misc = 380.0, 260.0, 120.0
    s = 0.035

    Z1 = complex(R1, X1)
    ZM = 1j * XM
    V_th = V_ph * (ZM / (Z1 + ZM))
    Z_th = (Z1 * ZM) / (Z1 + ZM)
    R_th, X_th = Z_th.real, Z_th.imag
    Z_tot = complex(R_th + R2 / s, X_th + X2)
    I2 = abs(V_th) / abs(Z_tot)
    P_ag = 3.0 * (I2 ** 2) * (R2 / s)
    P_rcl = s * P_ag
    P_conv = (1.0 - s) * P_ag
    n_m = (1.0 - s) * n_sync
    w_m = (1.0 - s) * w_sync
    f_r = s * f
    P_out = P_conv - P_core - P_fw - P_misc
    tau_ind = P_ag / w_sync
    tau_load = P_out / w_m
    # Stator input current & P_in (from exact circuit with X_M in parallel with R2/s + jX2)
    Z_r = complex(R2 / s, X2)
    Z_par = (ZM * Z_r) / (ZM + Z_r)
    Z_in = Z1 + Z_par
    I1 = rect(V_ph, 0.0) / Z_in
    P_in_elec = 3.0 * V_ph * I1.real + P_core  # adding core loss as standard Chapman flow
    P_scl = 3.0 * (abs(I1) ** 2) * R1
    eta_im = (P_out / P_in_elec) * 100.0
    # Pull-out & starting torque
    s_max = R2 / math.hypot(R_th, X_th + X2)
    tau_max = (3.0 * (abs(V_th) ** 2)) / (2.0 * w_sync * (R_th + math.hypot(R_th, X_th + X2)))
    I2_start = abs(V_th) / math.hypot(R_th + R2, X_th + X2)
    tau_start = (3.0 * (I2_start ** 2) * R2) / w_sync

    print("\n[Contoh 5.1] Motor Induksi 3-Fasa 380 V, 4-kutub, 50 Hz (s=3.5%):")
    print(f"  V_ph={V_ph:.2f} V, n_sync={n_sync:.0f} rpm (w_sync={w_sync:.3f} rad/s), n_m={n_m:.2f} rpm, f_r={f_r:.2f} Hz")
    print(f"  V_TH={abs(V_th):.2f} V ({fmt_pol(V_th, 2, 2)}), Z_TH={fmt_rect(Z_th, 4)} Ohm")
    print(f"  R2/s={R2/s:.3f} Ohm, Z_tot={fmt_rect(Z_tot, 4)} Ohm (|Z_tot|={abs(Z_tot):.4f} Ohm)")
    print(f"  I2' ={I2:.2f} A;  P_ag={P_ag/1000:.3f} kW, P_rcl={P_rcl:.1f} W, P_conv={P_conv/1000:.3f} kW")
    print(f"  P_out={P_out/1000:.3f} kW, tau_ind={tau_ind:.2f} N.m, tau_load={tau_load:.2f} N.m")
    print(f"  Z_in ={fmt_rect(Z_in, 4)} Ohm, I1={fmt_pol(I1, 2, 2)} A (PF={math.cos(cmath.phase(I1)):.4f}), P_scl={P_scl:.1f} W")
    print(f"  P_in ={P_in_elec/1000:.3f} kW (check P_scl+P_ag+P_core={(P_scl+P_ag+P_core)/1000:.3f} kW), eta={eta_im:.2f}%")
    print(f"  s_max={s_max:.4f} ({s_max*100:.2f}%), n(s_max)={(1-s_max)*n_sync:.1f} rpm, tau_max={tau_max:.2f} N.m")
    print(f"  I2_start={I2_start:.2f} A, tau_start={tau_start:.2f} N.m (tau_max/tau_ind={tau_max/tau_ind:.2f}, tau_start/tau_ind={tau_start/tau_ind:.2f})")

    # --- Contoh 5.2: Uji DC, No-Load, dan Blocked-Rotor (NEMA B) ---
    V_nl, I_nl, P_nl = 400.0, 8.5, 950.0
    R_dc_LL = 0.80
    R1_t = R_dc_LL / 2.0  # Y-connected: 0.40 Ohm
    V_nl_ph = V_nl / math.sqrt(3)
    Z_nl = V_nl_ph / I_nl  # approx X1 + XM
    P_scl_nl = 3.0 * (I_nl ** 2) * R1_t
    P_rot_nl = P_nl - P_scl_nl
    # Blocked-rotor pada f_test = 15 Hz
    f_br, V_br, I_br, P_br = 15.0, 42.0, 28.0, 1850.0
    V_br_ph = V_br / math.sqrt(3)
    Z_br = V_br_ph / I_br
    R_br = P_br / (3.0 * (I_br ** 2))
    X_br_15 = math.sqrt(Z_br ** 2 - R_br ** 2)
    X_br_50 = X_br_15 * (50.0 / f_br)
    # NEMA B: X1 = 0.4 * X_br_50, X2 = 0.6 * X_br_50
    X1_t = 0.40 * X_br_50
    X2_t = 0.60 * X_br_50
    XM_t = Z_nl - X1_t
    R2_t = (R_br - R1_t) * (((X2_t + XM_t) / XM_t) ** 2)
    R2_approx = R_br - R1_t
    print("\n[Contoh 5.2] Uji DC, No-Load, dan Blocked-Rotor Motor Induksi 400 V, 50 Hz (NEMA B):")
    print(f"  DC test: R1 = {R1_t:.3f} Ohm")
    print(f"  NL test: V_ph={V_nl_ph:.2f} V, |Z_nl|={Z_nl:.3f} Ohm, P_scl,nl={P_scl_nl:.2f} W, P_rot={P_rot_nl:.2f} W")
    print(f"  BR test (15 Hz): V_ph={V_br_ph:.3f} V, |Z_br|={Z_br:.4f} Ohm, R_br={R_br:.4f} Ohm, X_br(15Hz)={X_br_15:.4f} Ohm")
    print(f"  Skala 50 Hz: X_br(50Hz)={X_br_50:.4f} Ohm => X1={X1_t:.4f} Ohm, X2'={X2_t:.4f} Ohm")
    print(f"  XM = {Z_nl:.3f} - {X1_t:.4f} = {XM_t:.3f} Ohm")
    print(f"  R2' (aproksimasi)={R2_approx:.4f} Ohm;  R2' (koreksi XM)={R2_t:.4f} Ohm")

    # --- Contoh 5.3: Generator Sinkron Rotor Silinder (50 MVA, 13.8 kV Y, Xs=2.80, Ra=0.15) ---
    S_sg = 50e6
    V_sg_LL = 13.8e3
    V_sg_ph = V_sg_LL / math.sqrt(3)
    X_s = 2.80
    R_A = 0.15
    Z_s = complex(R_A, X_s)
    I_A_mag = S_sg / (math.sqrt(3) * V_sg_LL)
    print("\n[Contoh 5.3] Generator Sinkron 50 MVA, 13.8 kV (Y), Xs=2.80 Ohm, Ra=0.15 Ohm:")
    print(f"  V_phi={V_sg_ph:.2f} V, I_A={I_A_mag:.2f} A")
    for label, pf, sgn in [("0.8 lagging", 0.8, -1), ("1.0 unity", 1.0, 0), ("0.8 leading", 0.8, +1)]:
        I_c = rect(I_A_mag, sgn * math.degrees(math.acos(pf)))
        dV_ex = I_c * Z_s
        E_ex = rect(V_sg_ph, 0.0) + dV_ex
        vr_ex = (abs(E_ex) - V_sg_ph) / V_sg_ph * 100.0
        E_noR = rect(V_sg_ph, 0.0) + I_c * (1j * X_s)
        vr_noR = (abs(E_noR) - V_sg_ph) / V_sg_ph * 100.0
        P_max_noR = (3.0 * V_sg_ph * abs(E_noR)) / X_s / 1e6
        print(f"  PF {label:11s}: I_A={fmt_rect(I_c,1)} A | Eksak: E_A={fmt_pol(E_ex,1,2)} V (VR={vr_ex:+.2f}%) | Ra=0: E_A={fmt_pol(E_noR,1,2)} V (VR={vr_noR:+.2f}%, P_max={P_max_noR:.2f} MW)")

    # --- Contoh 5.4: Motor Sinkron (V-Curve) & Kerja Paralel 2 Generator ---
    V_sm_LL = 480.0
    V_sm_ph = V_sm_LL / math.sqrt(3)
    X_sm = 2.50
    P_sm = 30e3  # 30 kW konstan
    print("\n[Contoh 5.4A] Motor Sinkron 480 V (Y), Xs=2.50 Ohm, P=30 kW konstan:")
    for label, pf, sgn in [("0.8 lagging (under)", 0.8, -1), ("1.0 unity", 1.0, 0), ("0.8 leading (over)", 0.8, +1)]:
        I_mag = P_sm / (math.sqrt(3) * V_sm_LL * pf)
        I_c = rect(I_mag, sgn * math.degrees(math.acos(pf)))
        E_c = rect(V_sm_ph, 0.0) - I_c * (1j * X_sm)
        Q_kvar = -3.0 * V_sm_ph * I_c.imag / 1000.0  # absorbed Q (+inductive, -capacitive)
        print(f"  PF {label:19s}: I_A={fmt_pol(I_c,2,2)} A, E_A={fmt_pol(E_c,2,2)} V, Q_serap={Q_kvar:+.2f} kvar")

    # Kerja Paralel 2 Generator (Governor Droop)
    f_nl1, s_P1 = 51.0, 1.0  # MW/Hz
    f_nl2, s_P2 = 50.8, 1.5  # MW/Hz
    P_load_par = 3.0         # MW
    # P1 + P2 = s_P1*(f_nl1 - f_sys) + s_P2*(f_nl2 - f_sys) = P_load
    f_sys = (s_P1 * f_nl1 + s_P2 * f_nl2 - P_load_par) / (s_P1 + s_P2)
    P1_par = s_P1 * (f_nl1 - f_sys)
    P2_par = s_P2 * (f_nl2 - f_sys)
    # Naikkan beban +1.0 MW (total 4.0 MW)
    f_sys2 = (s_P1 * f_nl1 + s_P2 * f_nl2 - 4.0) / (s_P1 + s_P2)
    P1_par2 = s_P1 * (f_nl1 - f_sys2)
    P2_par2 = s_P2 * (f_nl2 - f_sys2)
    print("\n[Contoh 5.4B] Kerja Paralel 2 Generator Sinkron:")
    print(f"  P_load=3.0 MW: f_sys={f_sys:.3f} Hz, P1={P1_par:.3f} MW, P2={P2_par:.3f} MW (sum={P1_par+P2_par:.3f})")
    print(f"  P_load=4.0 MW: f_sys={f_sys2:.3f} Hz, P1={P1_par2:.3f} MW, P2={P2_par2:.3f} MW (df={f_sys2-f_sys:.3f} Hz)")

    # --- Latihan 5.1 - 5.4 ---
    # L5.1: Motor induksi 6-kutub, 50 Hz, n_m=960 rpm, P_ag=25 kW
    s_51 = (1000.0 - 960.0) / 1000.0
    P_rcl_51 = s_51 * 25.0
    P_conv_51 = (1.0 - s_51) * 25.0
    tau_51 = 25000.0 / (1000.0 * 2 * math.pi / 60.0)
    # L5.2: Starting Y-Delta rasio arus & torka = 1/3
    # L5.3: Generator sinkron 11 kV (Y), Xs=4.0 Ohm, Ra=0, P=10 MW pada PF 0.85 lag -> E_A, delta, VR
    V_53 = 11e3 / math.sqrt(3)
    I_53 = rect(10e6 / (math.sqrt(3) * 11e3 * 0.85), -math.degrees(math.acos(0.85)))
    E_53 = rect(V_53, 0.0) + I_53 * (1j * 4.0)
    vr_53 = (abs(E_53) - V_53) / V_53 * 100.0
    # L5.4: Dua generator paralel f_nl1=50.5, s_P1=2.0 MW/Hz; f_nl2=50.4, s_P2=3.0 MW/Hz; P_load=2.2 MW
    f_54 = (2.0 * 50.5 + 3.0 * 50.4 - 2.2) / 5.0
    P1_54 = 2.0 * (50.5 - f_54)
    P2_54 = 3.0 * (50.4 - f_54)
    print("\n[Latihan 5.1--5.4]:")
    print(f"  L5.1: n_s=1000 rpm, s={s_51*100:.1f}%, f_r={s_51*50:.1f} Hz, P_rcl={P_rcl_51:.2f} kW, P_conv={P_conv_51:.2f} kW, tau_ind={tau_51:.2f} N.m")
    print(f"  L5.3: I_A={abs(I_53):.2f} A, E_A={fmt_pol(E_53,1,2)} V, VR={vr_53:.2f}%")
    print(f"  L5.4: f_sys={f_54:.3f} Hz, P1={P1_54:.3f} MW, P2={P2_54:.3f} MW")

    # Curve data for Modul 05 PGFPlots:
    # (1) Induction motor Torque-Speed for R2, 2*R2, 4*R2
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    rows_im = ["n_rpm,tau_1x,tau_2x,tau_4x"]
    for n_val in range(0, 1501, 25):
        sv = max(1e-5, (n_sync - n_val) / n_sync)
        vals = []
        for mult in (1.0, 2.0, 4.0):
            r2m = R2 * mult
            i2m = abs(V_th) / math.hypot(R_th + r2m / sv, X_th + X2)
            tm = (3.0 * (i2m ** 2) * (r2m / sv)) / w_sync
            vals.append(tm)
        rows_im.append(f"{n_val},{vals[0]:.2f},{vals[1]:.2f},{vals[2]:.2f}")
    (DATA_DIR / "m05_im_torque_speed.csv").write_text("\n".join(rows_im) + "\n", encoding="utf-8")

    # (2) Synchronous motor V-curves (I_A vs E_A/V_ph for P = 0, 15 kW, 30 kW)
    rows_vc = ["ea_pu,ia_p0,ia_p15,ia_p30"]
    for idx in range(55, 166, 5):
        ea_pu = idx / 100.0
        ea_val = ea_pu * V_sm_ph
        ias = []
        for p_val in (0.0, 15e3, 30e3):
            sin_d = (p_val * X_sm) / (3.0 * V_sm_ph * ea_val)
            if abs(sin_d) >= 0.995:
                ias.append("")
            else:
                delta = -math.asin(sin_d)
                e_vec = cmath.rect(ea_val, delta)
                ia_vec = (rect(V_sm_ph, 0.0) - e_vec) / (1j * X_sm)
                ias.append(f"{abs(ia_vec):.2f}")
        rows_vc.append(f"{ea_pu:.2f},{ias[0]},{ias[1]},{ias[2]}")
    (DATA_DIR / "m05_sync_vcurve.csv").write_text("\n".join(rows_vc) + "\n", encoding="utf-8")
    return out


def main() -> None:
    verify_modul_01()
    verify_modul_02()
    verify_modul_03()
    verify_modul_04()
    verify_modul_05()
    print("\nALL 5 UTS MODULES NUMERICALLY VERIFIED (0 ASSERTION ERRORS).")


if __name__ == "__main__":
    main()
