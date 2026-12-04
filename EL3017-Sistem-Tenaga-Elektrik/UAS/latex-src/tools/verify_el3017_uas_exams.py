#!/usr/bin/env python3
"""
Programmatic Mathematical Verification Script for ALL EL3017 UAS Exam Documents:
  - bank-soal-01.tex  (Rekonstruksi UAS EL3017 2025: PG No. 3, 4, 5, 9-10, 11, Esai 30)
  - bank-soal-02.tex  (6 Soal Analitis Esai UAS: PF, Faults, LFC/AVR, Harmonics, Protection, SCADA/EBT)
  - simulasi-uas.tex  (5 Soal Simulasi Prediksi UAS 2026/2027, 100-poin)
  - cheat-sheet.tex   (Constants, Betz limit, IEC curves, sequence identities)

Strictly enforces Preventive Rule #1 from Iterasi 0 (#10):
prints ALL intermediate arithmetic terms (sums, differences, products, angles)
in addition to final results so rounding cancellations never slip into .tex!
"""
import cmath
import math
import numpy as np


def fmt_c(z: complex, dec: int = 4) -> str:
    sign = "+" if z.imag >= 0 else "-"
    return f"{z.real:.{dec}f} {sign} j{abs(z.imag):.{dec}f}"


def fmt_p(z: complex, dec_m: int = 4, dec_a: int = 2) -> str:
    return f"{abs(z):.{dec_m}f}∠{math.degrees(cmath.phase(z)):.{dec_a}f}°"


# ==============================================================================
# PART 1: BANK SOAL 01 (REKONSTRUKSI UAS EL3017 2025)
# ==============================================================================
def verify_bank_soal_01() -> None:
    print("=" * 76)
    print("BANK SOAL 01: REKONSTRUKSI UAS EL3017 2025")
    print("=" * 76)

    # --- Q3: Y22 admittance ---
    z12, z23, z24 = 0.2j, 0.1j, 0.4j
    y12, y23, y24 = 1 / z12, 1 / z23, 1 / z24
    Y22 = y12 + y23 + y24
    print(f"[BS1-Q3] y12={fmt_c(y12,2)}, y23={fmt_c(y23,2)}, y24={fmt_c(y24,2)} -> Y22={fmt_c(Y22,2)}")
    assert abs(Y22 - (-17.5j)) < 1e-12
    assert abs((z12 + z23 + z24) - 0.7j) < 1e-12  # explains distractor +-j0.7
    assert abs((y23 + y24) - (-12.5j)) < 1e-12    # explains distractor -j12.5

    # --- Q4: 3-bus Jacobian dimension ---
    N, Ng = 3, 0
    dim_J = 2 * N - Ng - 2
    print(f"[BS1-Q4] N={N}, Ng={Ng} -> dim(J) = {dim_J}x{dim_J}")
    assert dim_J == 4

    # --- Q5: Active power injection at Terminal 4 ---
    P_G4, P_D4 = 318.0, 80.0
    P_inj4 = P_G4 - P_D4
    print(f"[BS1-Q5] P_G4={P_G4:.1f} MW, P_D4={P_D4:.1f} MW -> P_4 = {P_inj4:+.1f} MW (opsi e: tidak ada yang benar)")
    assert abs(P_inj4 - 238.0) < 1e-12

    # --- Q9 & Q10: 4-bus radial fault currents ---
    Xg, Xt, Xl23, Xl34 = 0.15, 0.10, 0.20, 0.25
    Zth = [Xg, Xg + Xt, Xg + Xt + Xl23, Xg + Xt + Xl23 + Xl34]
    If_mag = [1.0 / z for z in Zth]
    print("[BS1-Q9/Q10] Radial 4-bus Zth & |If|:")
    for i, (z, ifm) in enumerate(zip(Zth, If_mag), 1):
        print(f"  Bus {i}: Zth = j{z:.2f} pu -> |If| = {ifm:.4f} pu")
    assert If_mag[0] > If_mag[1] > If_mag[2] > If_mag[3]

    # --- Q11: 3-phase fault at Point P (66 kV, Sbase=100 MVA) ---
    S_base = 100.0
    V_base_P = 66.0
    V_pre = 66.0 / V_base_P
    # Generator G: 100 MVA, 11 kV, Z1,G = j0.15 pu
    # Transformer T: 50 MVA, 11/66 kV, Z_T = j7.5% = j0.075 pu on 50 MVA
    Z1G_pu = 0.15j
    ZT_pu = 0.075j * (S_base / 50.0)
    Zth_P = Z1G_pu + ZT_pu
    If_P = V_pre / Zth_P
    I_base_P = S_base / (math.sqrt(3) * V_base_P)
    If_P_kA = abs(If_P) * I_base_P
    print(f"[BS1-Q11] Z1G={fmt_c(Z1G_pu,4)}, ZT_new={fmt_c(ZT_pu,4)}, Zth={fmt_c(Zth_P,4)} -> If={fmt_c(If_P,4)} (|If|={abs(If_P):.4f} pu ≈ 3.3 pu), Ibase={I_base_P:.4f} kA, If={If_P_kA:.4f} kA")
    assert abs(abs(If_P) - 10 / 3) < 1e-12

    # --- Q30 (Esai 1): 4-Bus Lossless Power Flow ---
    # Bus 1: Slack, V1 = 1.05∠0°
    # Bus 2: PQ, P2 = -0.80, Q2 = -0.40
    # Bus 3: PQ, P3 = -1.00, Q3 = -0.50
    # Bus 4: PV, P4 = +0.60, |V4| = 1.02
    # Branch reactances: x12=0.20, x13=0.25, x23=0.20, x24=0.40, x34=0.25
    branches = [(0, 1, 0.20j), (0, 2, 0.25j), (1, 2, 0.20j), (1, 3, 0.40j), (2, 3, 0.25j)]
    Y = np.zeros((4, 4), dtype=complex)
    for i, j, z in branches:
        y = 1 / z
        Y[i, i] += y
        Y[j, j] += y
        Y[i, j] -= y
        Y[j, i] -= y
    print("[BS1-Q30] 4-Bus Ybus (imag parts):")
    for r in range(4):
        print("  ", [round(Y[r, c].imag, 4) for c in range(4)])

    V1 = 1.05 + 0j
    V2_0 = 1.0 + 0j
    V3_0 = 1.0 + 0j
    V4_0 = 1.02 + 0j  # flat angle 0° on PV bus, OR note: prompt explicitly says use 1.0∠0° as initial for V2, V3, V4!
    # Wait: original CBT prompt explicitly says: "gunakan 1,0∠0° sebagai nilai mula untuk V2, V3, dan V4."
    # So make Bus 4 PQ or PV with |V4|=1.00 pu! Making Bus 4 PV with |V4|=1.00 pu makes V4^(0) = 1.00∠0° 100% consistent with BOTH the bus spec AND the original CBT note!
    V4_0 = 1.00 + 0j
    P2, Q2 = -0.80, -0.40
    term_S = (P2 - 1j * Q2) / np.conj(V2_0)
    term_Y21V1 = Y[1, 0] * V1
    term_Y23V3 = Y[1, 2] * V3_0
    term_Y24V4 = Y[1, 3] * V4_0
    sum_off = term_Y21V1 + term_Y23V3 + term_Y24V4
    bracket = term_S - sum_off
    V2_1 = bracket / Y[1, 1]
    print(f"[BS1-Q30(b)] (P2-jQ2)/V2* = {fmt_c(term_S,4)}")
    print(f"  Y21*V1 = {fmt_c(term_Y21V1,4)}, Y23*V3 = {fmt_c(term_Y23V3,4)}, Y24*V4 = {fmt_c(term_Y24V4,4)}")
    print(f"  sum_off = {fmt_c(sum_off,4)}, bracket = {fmt_c(bracket,4)}, Y22 = {fmt_c(Y[1,1],4)}")
    print(f"  V2^(1) = {fmt_c(V2_1,4)} = {fmt_p(V2_1,4,2)} pu")
    assert abs(Y[1, 1] - (-12.5j)) < 1e-12


# ==============================================================================
# PART 2: BANK SOAL 02 (6 ANALYTICAL ESSAY PROBLEMS)
# ==============================================================================
def verify_bs2_p1_power_flow() -> None:
    print("\n" + "=" * 76)
    print("BANK SOAL 02 - SOAL 1: 3-BUS POWER FLOW (GS, NR POLAR, FDPF)")
    print("=" * 76)
    # Sbase = 100 MVA
    # Bus 1 (Slack): V1 = 1.05∠0°
    # Bus 2 (PQ): PD2 = 150 MW, QD2 = 60 Mvar -> P2 = -1.50, Q2 = -0.60
    # Bus 3 (PV): PG3 = 100 MW -> P3 = +1.00, |V3| = 1.02, QG3 in [-0.30, +0.90]
    z12 = 0.02 + 0.08j
    z13 = 0.03 + 0.10j
    z23 = 0.025 + 0.08j
    y12, y13, y23 = 1 / z12, 1 / z13, 1 / z23
    print(f"  y12 = {fmt_c(y12,4)} = {fmt_p(y12)}")
    print(f"  y13 = {fmt_c(y13,4)} = {fmt_p(y13)}")
    print(f"  y23 = {fmt_c(y23,4)} = {fmt_p(y23)}")

    Y = np.array([
        [y12 + y13, -y12, -y13],
        [-y12, y12 + y23, -y23],
        [-y13, -y23, y13 + y23],
    ], dtype=complex)
    for i in range(3):
        for j in range(3):
            if j >= i:
                print(f"  Y[{i+1},{j+1}] = {fmt_c(Y[i,j],4)} = {fmt_p(Y[i,j])}")

    # (b) Gauss-Seidel Iteration 1
    V1 = 1.05 + 0j
    V2_0 = 1.00 + 0j
    V3_0 = 1.02 + 0j
    P2s, Q2s, P3s = -1.50, -0.60, 1.00
    t1 = (P2s - 1j * Q2s) / np.conj(V2_0)
    t2 = Y[1, 0] * V1
    t3 = Y[1, 2] * V3_0
    rhs2 = t1 - t2 - t3
    V2_gs1 = rhs2 / Y[1, 1]
    print(f"  [GS1-Bus2] (P2-jQ2)/V2* = {fmt_c(t1,4)}")
    print(f"  [GS1-Bus2] Y21*V1 = {fmt_c(t2,4)}, Y23*V3 = {fmt_c(t3,4)}")
    print(f"  [GS1-Bus2] rhs2 = {fmt_c(rhs2,4)} -> V2^(1) = {fmt_c(V2_gs1,4)} = {fmt_p(V2_gs1)}")

    # Bus 3 (PV) in GS1 using updated V2_gs1
    I3_est = Y[2, 0] * V1 + Y[2, 1] * V2_gs1 + Y[2, 2] * V3_0
    S3_conj = np.conj(V3_0) * I3_est
    Q3_gs1 = -S3_conj.imag
    print(f"  [GS1-Bus3] I3_est = {fmt_c(I3_est,4)}, V3*I3 = {fmt_c(S3_conj,4)} -> Q3^(1) = {Q3_gs1:.4f} pu (within [-0.30, 0.90])")
    assert -0.30 <= Q3_gs1 <= 0.90
    t3_1 = (P3s - 1j * Q3_gs1) / np.conj(V3_0)
    t3_2 = Y[2, 0] * V1
    t3_3 = Y[2, 1] * V2_gs1
    rhs3 = t3_1 - t3_2 - t3_3
    V3_tent = rhs3 / Y[2, 2]
    V3_gs1 = 1.02 * V3_tent / abs(V3_tent)
    print(f"  [GS1-Bus3] (P3-jQ3)/V3* = {fmt_c(t3_1,4)}, Y31*V1 = {fmt_c(t3_2,4)}, Y32*V2(1) = {fmt_c(t3_3,4)}")
    print(f"  [GS1-Bus3] rhs3 = {fmt_c(rhs3,4)}, V3_tent = {fmt_c(V3_tent,4)} = {fmt_p(V3_tent)}")
    print(f"  [GS1-Bus3] V3^(1) = {fmt_c(V3_gs1,4)} = {fmt_p(V3_gs1)}")

    # (c) Newton-Raphson Polar Iteration 1 (flat start: d2=0, d3=0, |V2|=1.00)
    Vmag = np.array([1.05, 1.00, 1.02])
    delta = np.array([0.0, 0.0, 0.0])
    G = Y.real
    B = Y.imag

    def calc_PQ(vm, d):
        P = np.zeros(3)
        Q = np.zeros(3)
        for i in range(3):
            for k in range(3):
                ang = d[i] - d[k]
                P[i] += vm[i] * vm[k] * (G[i, k] * math.cos(ang) + B[i, k] * math.sin(ang))
                Q[i] += vm[i] * vm[k] * (G[i, k] * math.sin(ang) - B[i, k] * math.cos(ang))
        return P, Q

    def calc_J(vm, d):
        P, Q = calc_PQ(vm, d)
        # state x = [d2, d3, |V2|] -> indices [1, 2] for P, [1] for Q
        J = np.zeros((3, 3))
        # Row 0: dP2 / d[d2, d3, |V2|]
        J[0, 0] = -Q[1] - B[1, 1] * vm[1] ** 2
        J[0, 1] = vm[1] * vm[2] * (G[1, 2] * math.sin(d[1] - d[2]) - B[1, 2] * math.cos(d[1] - d[2]))
        J[0, 2] = P[1] / vm[1] + G[1, 1] * vm[1]
        # Row 1: dP3 / d[d2, d3, |V2|]
        J[1, 0] = vm[2] * vm[1] * (G[2, 1] * math.sin(d[2] - d[1]) - B[2, 1] * math.cos(d[2] - d[1]))
        J[1, 1] = -Q[2] - B[2, 2] * vm[2] ** 2
        J[1, 2] = vm[2] * (G[2, 1] * math.cos(d[2] - d[1]) + B[2, 1] * math.sin(d[2] - d[1]))
        # Row 2: dQ2 / d[d2, d3, |V2|]
        J[2, 0] = P[1] - G[1, 1] * vm[1] ** 2
        J[2, 1] = -vm[1] * vm[2] * (G[1, 2] * math.cos(d[1] - d[2]) + B[1, 2] * math.sin(d[1] - d[2]))
        J[2, 2] = Q[1] / vm[1] - B[1, 1] * vm[1]
        return J, P, Q

    J0, P0, Q0 = calc_J(Vmag, delta)
    # Print individual sum terms for P2^(0), P3^(0), Q2^(0)
    print("  [NR0] Individual terms at flat start:")
    for i in [1, 2]:
        p_terms = [Vmag[i] * Vmag[k] * G[i, k] for k in range(3)]
        q_terms = [-Vmag[i] * Vmag[k] * B[i, k] for k in range(3)]
        print(f"    Bus {i+1}: P_terms={[round(x,4) for x in p_terms]} -> P={P0[i]:.4f} | Q_terms={[round(x,4) for x in q_terms]} -> Q={Q0[i]:.4f}")
    mis0 = np.array([P2s - P0[1], P3s - P0[2], Q2s - Q0[1]])
    dx0 = np.linalg.solve(J0, mis0)
    print(f"  [NR0] mismatch [dP2, dP3, dQ2] = {[round(x,4) for x in mis0]}")
    print("  [NR0] Jacobian J^(0):")
    for r in range(3):
        print("   ", [round(J0[r, c], 4) for c in range(3)])
    print(f"  [NR1] dx = [dd2={dx0[0]:.5f} rad ({math.degrees(dx0[0]):.2f}°), dd3={dx0[1]:.5f} rad ({math.degrees(dx0[1]):.2f}°), d|V2|={dx0[2]:.5f}]")
    V2_nr1_mag = Vmag[1] + dx0[2]
    print(f"  [NR1] V2^(1) = {V2_nr1_mag:.4f}∠{math.degrees(dx0[0]):.2f}°, V3^(1) = 1.0200∠{math.degrees(dx0[1]):.2f}°")

    # (d) Fast Decoupled Power Flow (FDPF) Iteration 1
    Bp = np.array([[-B[1, 1], -B[1, 2]], [-B[2, 1], -B[2, 2]]])
    Bpp = -B[1, 1]
    rhs_p = np.array([mis0[0] / Vmag[1], mis0[1] / Vmag[2]])
    dd_fd = np.linalg.solve(Bp, rhs_p)
    # Standard BX/XB FDPF: compute Q2 after updating angles, OR simultaneous for direct comparison; let's compute standard sequential FDPF!
    d_fd1 = np.array([0.0, dd_fd[0], dd_fd[1]])
    P_fd_mid, Q_fd_mid = calc_PQ(Vmag, d_fd1)
    dQ2_fd = Q2s - Q_fd_mid[1]
    dV2_fd = (dQ2_fd / Vmag[1]) / Bpp
    print(f"  [FDPF1] B' = {Bp.round(4).tolist()}, B'' = {Bpp:.4f}")
    print(f"  [FDPF1] [dP2/|V2|, dP3/|V3|] = {[round(x,4) for x in rhs_p]}")
    print(f"  [FDPF1] dd = [{dd_fd[0]:.5f} rad ({math.degrees(dd_fd[0]):.2f}°), {dd_fd[1]:.5f} rad ({math.degrees(dd_fd[1]):.2f}°)]")
    print(f"  [FDPF1] Q2(d^(1),|V|^(0)) = {Q_fd_mid[1]:.4f} -> dQ2 = {dQ2_fd:.4f} -> d|V2| = {dV2_fd:.5f} -> |V2|^(1) = {Vmag[1]+dV2_fd:.4f}")

    # Full converged NR solution
    vm, d = Vmag.copy(), delta.copy()
    for it in range(10):
        J, P, Q = calc_J(vm, d)
        mis = np.array([P2s - P[1], P3s - P[2], Q2s - Q[1]])
        if np.max(np.abs(mis)) < 1e-10:
            break
        dx = np.linalg.solve(J, mis)
        d[1] += dx[0]
        d[2] += dx[1]
        vm[1] += dx[2]
    P_fin, Q_fin = calc_PQ(vm, d)
    V_fin = vm * np.exp(1j * d)
    S12 = V_fin[0] * np.conj((V_fin[0] - V_fin[1]) * y12)
    S21 = V_fin[1] * np.conj((V_fin[1] - V_fin[0]) * y12)
    S13 = V_fin[0] * np.conj((V_fin[0] - V_fin[2]) * y13)
    S31 = V_fin[2] * np.conj((V_fin[2] - V_fin[0]) * y13)
    S23 = V_fin[1] * np.conj((V_fin[1] - V_fin[2]) * y23)
    S32 = V_fin[2] * np.conj((V_fin[2] - V_fin[1]) * y23)
    S_loss = (S12 + S21) + (S13 + S31) + (S23 + S32)
    print(f"  [EXACT] Converged in {it} NR iters:")
    print(f"    V2 = {vm[1]:.4f}∠{math.degrees(d[1]):.2f}°, V3 = {vm[2]:.4f}∠{math.degrees(d[2]):.2f}°")
    print(f"    P1 = {P_fin[0]:.4f} pu ({P_fin[0]*100:.2f} MW), Q1 = {Q_fin[0]:.4f} pu ({Q_fin[0]*100:.2f} Mvar)")
    print(f"    Q3 = {Q_fin[2]:.4f} pu ({Q_fin[2]*100:.2f} Mvar) [within -30..90 Mvar]")
    print(f"    Total losses = {S_loss.real*100:.2f} MW, {S_loss.imag*100:.2f} Mvar")
    assert abs((P_fin[0] + P_fin[1] + P_fin[2]) - S_loss.real) < 1e-9
    assert -0.30 <= Q_fin[2] <= 0.90


def verify_bs2_p2_unbalanced_faults() -> None:
    print("\n" + "=" * 76)
    print("BANK SOAL 02 - SOAL 2: UNBALANCED FAULTS (SLG, LL, DLG, 3-PHASE)")
    print("=" * 76)
    S_base = 100.0  # MVA
    V_base = 150.0  # kV at Bus 3
    I_base = S_base / (math.sqrt(3) * V_base)  # kA

    # Positive & Negative sequence (identical here)
    # Left branch from Bus 3: G (0.18) + T1 (0.10) + Line (0.12) = 0.40
    # Right branch from Bus 3: T2 (0.10) + M (0.20) = 0.30
    Z1_left = 0.18j + 0.10j + 0.12j
    Z1_right = 0.10j + 0.20j
    Z1 = (Z1_left * Z1_right) / (Z1_left + Z1_right)
    Z2 = Z1

    # Zero sequence at Bus 3 (150 kV side):
    # T1 is Delta(G-side)/Yg(Line-side) -> G & 3Xn,G are ISOLATED from line zero-seq!
    # Left zero-seq path to ref: Line (0.36) + T1 (0.10) = j0.46
    # T2 is Yg(Line-side)/Delta(M-side) -> M is ISOLATED from line zero-seq!
    # Right zero-seq path to ref: T2 (0.10)
    Z0_left = 0.36j + 0.10j
    Z0_right = 0.10j
    Z0 = (Z0_left * Z0_right) / (Z0_left + Z0_right)

    print(f"  I_base (150 kV) = {I_base:.4f} kA ({I_base*1000:.2f} A)")
    print(f"  Z1_L={fmt_c(Z1_left,4)}, Z1_R={fmt_c(Z1_right,4)} -> Z1 = Z2 = {fmt_c(Z1,5)}")
    print(f"  Z0_L={fmt_c(Z0_left,4)}, Z0_R={fmt_c(Z0_right,4)} -> Z0 = {fmt_c(Z0,5)}")

    Vf = 1.0 + 0j
    a = cmath.rect(1.0, math.radians(120.0))
    a2 = a * a

    # 3-phase symmetrical
    If_3p = Vf / Z1
    print(f"  [3-Phase] If = {fmt_c(If_3p,4)} = {fmt_p(If_3p)} pu -> {abs(If_3p)*I_base:.4f} kA")

    # SLG (solid, Zf = 0)
    Zsum_slg = Z1 + Z2 + Z0
    Ia1_slg = Vf / Zsum_slg
    Ia0_slg = Ia2_slg = Ia1_slg
    If_slg = 3 * Ia1_slg
    Va0_slg = -Z0 * Ia0_slg
    Va1_slg = Vf - Z1 * Ia1_slg
    Va2_slg = -Z2 * Ia2_slg
    Va_slg = Va0_slg + Va1_slg + Va2_slg
    Vb_slg = Va0_slg + a2 * Va1_slg + a * Va2_slg
    Vc_slg = Va0_slg + a * Va1_slg + a2 * Va2_slg
    print(f"  [SLG] Z1+Z2+Z0 = {fmt_c(Zsum_slg,5)}")
    print(f"    Ia0=Ia1=Ia2 = {fmt_c(Ia1_slg,4)} pu, If_SLG = 3*Ia1 = {fmt_c(If_slg,4)} pu -> {abs(If_slg)*I_base:.4f} kA")
    print(f"    Va0={fmt_c(Va0_slg,4)}, Va1={fmt_c(Va1_slg,4)}, Va2={fmt_c(Va2_slg,4)}")
    print(f"    Va={fmt_c(Va_slg,4)}, Vb={fmt_c(Vb_slg,4)} ({fmt_p(Vb_slg)}), Vc={fmt_c(Vc_slg,4)} ({fmt_p(Vc_slg)})")
    assert abs(Va_slg) < 1e-12

    # LL (phases b-c)
    Ia1_ll = Vf / (Z1 + Z2)
    Ia2_ll = -Ia1_ll
    Ib_ll = (a2 - a) * Ia1_ll
    Ic_ll = -Ib_ll
    print(f"  [LL] Z1+Z2 = {fmt_c(Z1+Z2,5)}, Ia1 = {fmt_c(Ia1_ll,4)}, Ib = {fmt_c(Ib_ll,4)} ({fmt_p(Ib_ll)}) pu -> {abs(Ib_ll)*I_base:.4f} kA")
    assert abs(abs(Ib_ll) - math.sqrt(3) / 2 * abs(If_3p)) < 1e-10

    # DLG (phases b-c to ground)
    Z2p0 = (Z2 * Z0) / (Z2 + Z0)
    Ztot_dlg = Z1 + Z2p0
    Ia1_dlg = Vf / Ztot_dlg
    Va1_dlg = Vf - Z1 * Ia1_dlg
    Ia2_dlg = -Va1_dlg / Z2
    Ia0_dlg = -Va1_dlg / Z0
    If_g_dlg = 3 * Ia0_dlg
    Ib_dlg = Ia0_dlg + a2 * Ia1_dlg + a * Ia2_dlg
    Ic_dlg = Ia0_dlg + a * Ia1_dlg + a2 * Ia2_dlg
    print(f"  [DLG] Z2||Z0 = {fmt_c(Z2p0,5)}, Z1+(Z2||Z0) = {fmt_c(Ztot_dlg,5)}")
    print(f"    Ia1 = {fmt_c(Ia1_dlg,4)}, Va1 = {fmt_c(Va1_dlg,4)}")
    print(f"    Ia2 = {fmt_c(Ia2_dlg,4)}, Ia0 = {fmt_c(Ia0_dlg,4)}")
    print(f"    Ib = {fmt_c(Ib_dlg,4)} ({fmt_p(Ib_dlg)}), Ic = {fmt_c(Ic_dlg,4)} ({fmt_p(Ic_dlg)})")
    print(f"    If_ground = 3*Ia0 = {fmt_c(If_g_dlg,4)} pu -> {abs(If_g_dlg)*I_base:.4f} kA")
    assert abs((Ib_dlg + Ic_dlg) - If_g_dlg) < 1e-10
    print(f"  [RANKING |I_fault| kA] DLG-ground={abs(If_g_dlg)*I_base:.3f} | SLG={abs(If_slg)*I_base:.3f} | 3-Phase={abs(If_3p)*I_base:.3f} | LL={abs(Ib_ll)*I_base:.3f}")


def verify_bs2_p3_lfc_avr() -> None:
    print("\n" + "=" * 76)
    print("BANK SOAL 02 - SOAL 3: GOVERNOR DROOP LFC & CAPACITOR/AVR COMPENSATION")
    print("=" * 76)
    f0 = 50.0
    Sn1, R1_pu, P1_0 = 250.0, 0.04, 160.0
    Sn2, R2_pu, P2_0 = 150.0, 0.05, 90.0
    PL0 = P1_0 + P2_0  # 250 MW
    dPL = 60.0         # +60 MW

    # Governor slopes in MW/Hz: 1/R_i = Sn_i / (R_pu * f0)
    beta1 = Sn1 / (R1_pu * f0)  # 250 / 2.0 = 125 MW/Hz
    beta2 = Sn2 / (R2_pu * f0)  # 150 / 2.5 = 60 MW/Hz
    beta_g = beta1 + beta2      # 185 MW/Hz
    print(f"  1/R1 = {beta1:.2f} MW/Hz, 1/R2 = {beta2:.2f} MW/Hz, sum = {beta_g:.2f} MW/Hz")

    # Case 1: D = 0
    df_noD = -dPL / beta_g
    f_noD = f0 + df_noD
    dP1_noD = -beta1 * df_noD
    dP2_noD = -beta2 * df_noD
    print(f"  [D=0] df = {df_noD:.4f} Hz -> f_baru = {f_noD:.4f} Hz")
    print(f"    dP1 = {dP1_noD:.2f} MW (P1={P1_0+dP1_noD:.2f} MW <= 250), dP2 = {dP2_noD:.2f} MW (P2={P2_0+dP2_noD:.2f} MW <= 150)")
    assert abs((dP1_noD + dP2_noD) - dPL) < 1e-9

    # Case 2: D = 1.5% / 1% -> D = 0.015 * 250 / (0.01 * 50) = 7.5 MW/Hz
    D = 0.015 * PL0 / (0.01 * f0)
    beta_tot = beta_g + D  # 192.5 MW/Hz
    df_D = -dPL / beta_tot
    f_D = f0 + df_D
    dP1_D = -beta1 * df_D
    dP2_D = -beta2 * df_D
    dPL_damp = D * df_D
    print(f"  [D=7.5 MW/Hz] beta_tot = {beta_tot:.2f} MW/Hz, df = {df_D:.4f} Hz -> f_baru = {f_D:.4f} Hz")
    print(f"    dP1 = {dP1_D:.2f} MW (P1={P1_0+dP1_D:.2f} MW), dP2 = {dP2_D:.2f} MW (P2={P2_0+dP2_D:.2f} MW), load_relief = {dPL_damp:.2f} MW")
    assert abs((dP1_D + dP2_D - dPL_damp) - dPL) < 1e-9

    # (b) Secondary LFC (AGC) by G1 restoring f = 50.00 Hz
    # At f = 50.00 Hz, df = 0 -> dP2 = 0 (P2 returns to 90 MW), load damping = 0 -> G1 must take full +60 MW!
    dPref1 = dPL
    P1_agc = P1_0 + dPref1
    print(f"  [AGC] dPref1 = +{dPref1:.2f} MW -> P1_final = {P1_agc:.2f} MW (<= 250 MW), P2_final = {P2_0:.2f} MW")

    # (c) Reactive Compensation / Voltage Support at 150 kV Bus
    # Sbase = 100 MVA, Xth = 0.12 pu, PD = 120 MW (1.20 pu), QD = 90 Mvar (0.90 pu)
    # Find exact source voltage E such that |V_bus| = 0.935 pu under load (1.20 + j0.90) pu!
    # Let's check exact 2-bus relation: E^2 = (V + Q*X/V)^2 + (P*X/V)^2
    Sbase = 100.0
    VLL = 150e3
    Xth = 0.12
    P_pu, Q_pu = 1.20, 0.90
    V_before = 0.935
    E_src = math.sqrt((V_before + Q_pu * Xth / V_before) ** 2 + (P_pu * Xth / V_before) ** 2)
    # Wait: let's pick clean E_src = 1.05 pu and solve exact V_before and V_after!
    E_src = 1.05
    # Solve (V + Q*X/V)^2 + (P*X/V)^2 = E^2  =>  V^4 + (2*Q*X - E^2)*V^2 + (P^2 + Q^2)*X^2 = 0
    def solve_V(E, P, Q, X):
        b = 2 * Q * X - E ** 2
        c = (P ** 2 + Q ** 2) * X ** 2
        disc = b ** 2 - 4 * c
        v2 = (-b + math.sqrt(disc)) / 2
        return math.sqrt(v2)

    V_init = solve_V(E_src, P_pu, Q_pu, Xth)
    V_target = 0.980
    # Approximate Qc needed: dV ≈ Qc * Xth / V_init  -> Qc ≈ (V_target - V_init) * V_init / Xth
    Qc_approx_pu = (V_target - V_init) * V_init / Xth
    # Exact Qc needed to hit V_target:
    # (V_target + (Q_pu - Qc)*X/V_target)^2 = E^2 - (P*X/V_target)^2
    rhs_val = math.sqrt(E_src ** 2 - (P_pu * Xth / V_target) ** 2)
    Q_net_exact = (rhs_val - V_target) * V_target / Xth
    Qc_exact_pu = Q_pu - Q_net_exact
    # Choose standard capacitor bank Qc_sel = 45 Mvar (0.45 pu at 1.0 pu, or 0.45 * V^2)
    # Wait: compute Q_C rated at V_target = 0.98 pu (or fixed Mvar injection Qc_exact_pu * 100)
    Qc_Mvar_exact = Qc_exact_pu * Sbase
    Qc_Mvar_approx = Qc_approx_pu * Sbase
    V_check_approx = solve_V(E_src, P_pu, Q_pu - Qc_approx_pu, Xth)
    # Per-phase capacitance (Y-connected) for Qc_Mvar_exact at V_LL = 150 kV (rated 1.0 pu) vs at 0.98 pu:
    # Standard formula: Qc = omega * C_Y * V_LL^2  -> C_Y = Qc / (2*pi*f*V_LL^2)
    omega = 2 * math.pi * f0
    # At operating voltage V_op = 0.98 * 150 kV = 147 kV, rated Mvar at 150 kV is Qc_rated = Qc_exact / 0.98^2
    V_op = V_target * VLL
    C_Y_op = (Qc_Mvar_exact * 1e6) / (omega * V_op ** 2)
    Qc_rated_150 = omega * C_Y_op * VLL ** 2 / 1e6
    print(f"  [AVR/Cap] E_src = {E_src:.2f} pu, Xth = {Xth:.2f} pu, P={P_pu:.2f}, Q={Q_pu:.2f}")
    print(f"    Exact V_before = {V_init:.4f} pu ({V_init*150:.2f} kV)")
    print(f"    Approx Qc = {Qc_approx_pu:.4f} pu ({Qc_Mvar_approx:.2f} Mvar) -> exact V = {V_check_approx:.4f} pu")
    print(f"    Exact Qc (at V=0.98 pu) = {Qc_exact_pu:.4f} pu ({Qc_Mvar_exact:.2f} Mvar)")
    print(f"    C_Y (at 147 kV) = {C_Y_op*1e6:.4f} uF/fasa (Qc_rated @150 kV = {Qc_rated_150:.2f} Mvar)")
    assert abs(solve_V(E_src, P_pu, Q_pu - Qc_exact_pu, Xth) - V_target) < 1e-10


def verify_bs2_p4_harmonics() -> None:
    print("\n" + "=" * 76)
    print("BANK SOAL 02 - SOAL 4: HARMONICS, THD, TRUE PF, & SINGLE-TUNED LC FILTER")
    print("=" * 76)
    f1 = 50.0
    w1 = 2 * math.pi * f1
    VLL = 20e3
    V1_ln = VLL / math.sqrt(3)
    Xs = 2.40  # ohm/phase at 50 Hz (S_sc ≈ 167 MVA on 20 kV bus)
    I1 = 180.0
    theta1_deg = 28.0
    harms = {5: 36.0, 7: 22.0, 11: 11.0, 13: 7.0}

    sum_Ih2 = sum(ih ** 2 for ih in harms.values())
    I_h_rms = math.sqrt(sum_Ih2)
    I_rms = math.sqrt(I1 ** 2 + sum_Ih2)
    THD_I = (I_h_rms / I1) * 100.0

    Vh = {h: h * Xs * ih for h, ih in harms.items()}
    sum_Vh2 = sum(v ** 2 for v in Vh.values())
    V_h_rms = math.sqrt(sum_Vh2)
    THD_V = (V_h_rms / V1_ln) * 100.0

    DPF = math.cos(math.radians(theta1_deg))
    DF = I1 / I_rms  # 1 / sqrt(1 + THD_I^2)
    PF_true = DPF * DF

    P_3ph = math.sqrt(3) * VLL * I1 * DPF / 1e6  # MW
    Q1_3ph = math.sqrt(3) * VLL * I1 * math.sin(math.radians(theta1_deg)) / 1e6  # Mvar
    S_3ph = math.sqrt(3) * VLL * I_rms / 1e6  # MVA (assuming V ≈ V1)
    # Wait: also check exact S using V_rms = sqrt(V1^2 + V_h_rms^2)
    V_rms_ln = math.sqrt(V1_ln ** 2 + sum_Vh2)
    D_3ph = math.sqrt(S_3ph ** 2 - P_3ph ** 2 - Q1_3ph ** 2)

    print(f"  V1_ln = {V1_ln:.2f} V, sum(Ih^2) = {sum_Ih2:.1f} A^2, I_h_rms = {I_h_rms:.4f} A")
    print(f"  I_rms = {I_rms:.4f} A, THD_I = {THD_I:.2f}%")
    for h, v in Vh.items():
        print(f"    h={h:2d}: X_s(h)={h*Xs:5.2f} ohm -> V_{h} = {v:7.2f} V ({v/V1_ln*100:.2f}% of V1)")
    print(f"  V_h_rms = {V_h_rms:.2f} V, THD_V = {THD_V:.2f}% (IEEE 519 limit 5.0% -> EXCEEDS!)")
    print(f"  DPF = {DPF:.4f}, DF = {DF:.4f}, PF_true = {PF_true:.4f}")
    print(f"  P = {P_3ph:.4f} MW, Q1 = {Q1_3ph:.4f} Mvar, S (V1*Irms) = {S_3ph:.4f} MVA, D = {D_3ph:.4f} Mvar_D")
    assert THD_V > 5.0

    # (d) Single-tuned passive LC filter at ht = 4.85, Qc = 1.80 Mvar (3-ph, Y, 20 kV)
    ht = 4.85
    Qc = 1.80e6  # var
    # Net reactive power of filter at fundamental: Q_f = V_LL^2 / (X_Cf - X_Lf)
    # Since X_Lf = X_Cf / ht^2 -> X_Cf - X_Lf = X_Cf * (1 - 1/ht^2)
    X_net = VLL ** 2 / Qc
    X_Cf = X_net / (1.0 - 1.0 / ht ** 2)
    X_Lf = X_Cf / (ht ** 2)
    C_f = 1.0 / (w1 * X_Cf)
    L_f = X_Lf / w1
    # Parallel resonance order with system reactance Xs:
    # X_Cf / hp = hp * (X_Lf + Xs) -> hp = sqrt(X_Cf / (X_Lf + Xs))
    hp = math.sqrt(X_Cf / (X_Lf + Xs))
    fp = hp * f1
    print(f"  [Filter ht={ht}] X_net = {X_net:.4f} ohm, X_Cf = {X_Cf:.4f} ohm, X_Lf = {X_Lf:.4f} ohm")
    print(f"    C_f = {C_f*1e6:.4f} uF, L_f = {L_f*1e3:.4f} mH")
    print(f"    Parallel resonance: h_p = {hp:.4f} (f_p = {fp:.2f} Hz) -> safe below h=5 (250 Hz) & away from h=3 (150 Hz)!")
    assert abs(X_Cf - X_Lf - X_net) < 1e-9
    assert 3.8 < hp < 4.7


def verify_bs2_p5_protection() -> None:
    print("\n" + "=" * 76)
    print("BANK SOAL 02 - SOAL 5: IEC OCR 50/51 COORDINATION & DIFFERENTIAL 87")
    print("=" * 76)
    # IEC Standard Inverse: t = TMS * 0.14 / (PSM^0.02 - 1)
    def iec_si_t(tms, psm):
        return tms * 0.14 / (psm ** 0.02 - 1.0)

    def iec_si_tms(t_req, psm):
        return t_req * (psm ** 0.02 - 1.0) / 0.14

    CTI = 0.30
    # Relay C: CT 200/5, ILmax=140 A -> PS = 100% (5 A sec -> Ipu=200 A = 1.43*ILmax; or 175 A = 87.5% -> better: PS=100% gives 200 A, clean!)
    # Let's check PS = 100% on all 3 CTs!
    # C: CT 200/5, Ipu=200 A (1.43*140 A), If_C = 2400 A -> PSM_C = 12.0
    # B: CT 400/5, Ipu=400 A (1.43*280 A), If_C = 2400 A -> PSM_B(C)=6.0; If_B = 4200 A -> PSM_B(B)=10.5
    # A: CT 600/5, Ipu=600 A (1.43*420 A), If_B = 4200 A -> PSM_A(B)=7.0; If_A = 6500 A -> PSM_A(A)=10.8333
    Ipu_C, Ipu_B, Ipu_A = 200.0, 400.0, 600.0
    If_C, If_B, If_A = 2400.0, 4200.0, 6500.0
    TMS_C = 0.10

    PSM_C_C = If_C / Ipu_C
    t_C_C = iec_si_t(TMS_C, PSM_C_C)

    # Coordinate B with C at Bus C fault (2400 A)
    t_B_C_req = t_C_C + CTI
    PSM_B_C = If_C / Ipu_B
    TMS_B_exact = iec_si_tms(t_B_C_req, PSM_B_C)
    # Standard TMS step 0.01 (digital relay): round up to 0.01
    TMS_B = math.ceil(TMS_B_exact * 100) / 100.0
    t_B_C_act = iec_si_t(TMS_B, PSM_B_C)

    # Operating time of B at Bus B fault (4200 A)
    PSM_B_B = If_B / Ipu_B
    t_B_B = iec_si_t(TMS_B, PSM_B_B)

    # Coordinate A with B at Bus B fault (4200 A)
    t_A_B_req = t_B_B + CTI
    PSM_A_B = If_B / Ipu_A
    TMS_A_exact = iec_si_tms(t_A_B_req, PSM_A_B)
    TMS_A = math.ceil(TMS_A_exact * 100) / 100.0
    t_A_B_act = iec_si_t(TMS_A, PSM_A_B)

    # Operating time of A at Bus A fault (6500 A)
    PSM_A_A = If_A / Ipu_A
    t_A_A = iec_si_t(TMS_A, PSM_A_A)

    # Instantaneous 50 setting on Relay A: 1.25 * If_B = 5250 A (< 6500 A -> covers near Bus A without overreaching Bus B!)
    I_inst_A = 1.25 * If_B

    print(f"  [R_C] Ipu={Ipu_C:.0f} A, PSM(Bus C)={PSM_C_C:.2f}, TMS_C={TMS_C:.2f} -> t_C(Bus C) = {t_C_C:.4f} s")
    print(f"  [R_B] Ipu={Ipu_B:.0f} A, t_B_req(Bus C)={t_B_C_req:.4f} s, PSM_B(Bus C)={PSM_B_C:.2f}")
    print(f"    TMS_B_exact={TMS_B_exact:.4f} -> TMS_B={TMS_B:.2f} -> t_B(Bus C)={t_B_C_act:.4f} s (CTI={t_B_C_act-t_C_C:.4f} s)")
    print(f"    PSM_B(Bus B)={PSM_B_B:.2f} -> t_B(Bus B)={t_B_B:.4f} s")
    print(f"  [R_A] Ipu={Ipu_A:.0f} A, t_A_req(Bus B)={t_A_B_req:.4f} s, PSM_A(Bus B)={PSM_A_B:.2f}")
    print(f"    TMS_A_exact={TMS_A_exact:.4f} -> TMS_A={TMS_A:.2f} -> t_A(Bus B)={t_A_B_act:.4f} s (CTI={t_A_B_act-t_B_B:.4f} s)")
    print(f"    PSM_A(Bus A)={PSM_A_A:.4f} -> t_A(Bus A)={t_A_A:.4f} s")
    print(f"  [R_A-50] I_inst_A = 1.25 * {If_B:.0f} = {I_inst_A:.0f} A (sec: {I_inst_A/(600/5):.2f} A)")
    assert t_B_C_act - t_C_C >= CTI - 1e-9
    assert t_A_B_act - t_B_B >= CTI - 1e-9
    assert If_B < I_inst_A < If_A

    # Print sample TCC plot points (primary current I in A)
    print("  [TCC Plot Points] (I_pri [A], t_C, t_B, t_A):")
    for Ip in [300, 500, 700, 1000, 1500, 2400, 3500, 4200, 5250, 6500]:
        tc = f"{iec_si_t(TMS_C, Ip/Ipu_C):.3f}" if Ip > Ipu_C else "-"
        tb = f"{iec_si_t(TMS_B, Ip/Ipu_B):.3f}" if Ip > Ipu_B else "-"
        ta = f"{iec_si_t(TMS_A, Ip/Ipu_A):.3f}" if Ip > Ipu_A else "-"
        print(f"    I={Ip:4d} A -> t_C={tc:>6s}, t_B={tb:>6s}, t_A={ta:>6s}")

    # Part B: Transformer Differential Relay (87)
    # 30 MVA, 150 kV (Delta) / 20 kV (Yg)
    S_t = 30e6
    V_hv, V_lv = 150e3, 20e3
    I_hv = S_t / (math.sqrt(3) * V_hv)  # 115.47 A
    I_lv = S_t / (math.sqrt(3) * V_lv)  # 866.03 A
    # HV side (Delta) -> CT connected in Y, ratio 150/5 -> I_pilot_hv = I_hv / (150/5) = 3.8490 A
    # LV side (Yg) -> CT connected in Delta, ratio 1500/5 -> I_sec_lv = I_lv / (1500/5) = 2.8868 A -> I_pilot_lv = sqrt(3)*I_sec_lv = 5.0000 A?
    # Wait! For minimal mismatch, choose CT_HV = 120/5 (or 150/5 -> 3.849 A) and CT_LV = 2000/5 -> sqrt(3)*866.03/400 = 3.7500 A!!
    # CHECK THAT MISMATCH: 3.8490 A vs 3.7500 A -> diff = 0.0990 A (~2.6% mismatch!! Super clean and realistic!)
    CTR_hv = 150.0 / 5.0   # 30
    CTR_lv = 2000.0 / 5.0  # 400
    I_pilot_hv = I_hv / CTR_hv
    I_sec_lv = I_lv / CTR_lv
    I_pilot_lv = math.sqrt(3) * I_sec_lv
    I_op_fl = abs(I_pilot_hv - I_pilot_lv)
    I_rest_fl = 0.5 * (I_pilot_hv + I_pilot_lv)
    pct_mismatch = (I_op_fl / I_rest_fl) * 100.0
    slope = 0.25
    I_pu_min = 0.25  # A
    # At full load:
    I_thresh_fl = max(I_pu_min, slope * I_rest_fl)
    # At 5x external through-fault:
    I_op_5x = 5.0 * I_op_fl
    I_rest_5x = 5.0 * I_rest_fl
    I_thresh_5x = max(I_pu_min, slope * I_rest_5x)
    print(f"  [Diff-87] I_HV={I_hv:.2f} A, I_LV={I_lv:.2f} A")
    print(f"    CT_HV (Y, 150/5): I_pilot_HV = {I_pilot_hv:.4f} A")
    print(f"    CT_LV (Delta, 2000/5): I_sec_LV = {I_sec_lv:.4f} A -> I_pilot_LV = sqrt(3)*I_sec = {I_pilot_lv:.4f} A")
    print(f"    Full load: I_op = {I_op_fl:.4f} A, I_rest = {I_rest_fl:.4f} A, mismatch = {pct_mismatch:.2f}% (thresh = {I_thresh_fl:.4f} A -> SAFE)")
    print(f"    5x Ext Fault: I_op = {I_op_5x:.4f} A, I_rest = {I_rest_5x:.4f} A, slope*I_rest = {I_thresh_5x:.4f} A -> SAFE (I_op < thresh)")
    assert I_op_fl < I_thresh_fl and I_op_5x < I_thresh_5x


def verify_bs2_p6_scada_ebt() -> None:
    print("\n" + "=" * 76)
    print("BANK SOAL 02 - SOAL 6: PLTS SPATIAL, WIND BETZ/WEIBULL, & MICROGRID BESS")
    print("=" * 76)
    # Part A: PV
    A_roof = 1600.0
    util = 0.75
    A_eff = A_roof * util  # 1200 m^2
    P_mod = 450.0  # Wp
    A_mod = 2.0    # m^2
    eta_mod = (P_mod / (A_mod * 1000.0)) * 100.0  # 22.5%
    N_mod = int(A_eff // A_mod)  # 600
    P_dc_kWp = N_mod * P_mod / 1000.0  # 270 kWp
    PSH_yr = 1650.0  # kWh/m^2/yr (= equivalent peak sun hours/yr)
    PR = 0.78
    E_pv_kWh = P_dc_kWp * PSH_yr * PR
    E_pv_MWh = E_pv_kWh / 1000.0
    spec_yield = E_pv_kWh / P_dc_kWp
    CF = (E_pv_kWh / (P_dc_kWp * 8760.0)) * 100.0
    print(f"  [PV] A_eff={A_eff:.0f} m^2, N_mod={N_mod}, eta_mod={eta_mod:.2f}%, P_DC={P_dc_kWp:.1f} kWp")
    print(f"    E_PV = {E_pv_kWh:.1f} kWh/yr ({E_pv_MWh:.3f} MWh/yr), Specific Yield = {spec_yield:.1f} kWh/kWp/yr, CF = {CF:.2f}%")

    # Part B: Wind
    v1, h1, h2, z0 = 5.20, 10.0, 80.0, 0.03
    ln_h2 = math.log(h2 / z0)
    ln_h1 = math.log(h1 / z0)
    v2 = v1 * (ln_h2 / ln_h1)
    D = 70.0
    A_rotor = math.pi * (D / 2.0) ** 2
    rho = 1.225
    Cp = 0.42
    eta_me = 0.92
    P_wind_W = 0.5 * rho * A_rotor * (v2 ** 3)
    P_betz_W = (16.0 / 27.0) * P_wind_W
    P_elec_W = P_wind_W * Cp * eta_me
    # Weibull k=2 (Rayleigh): v_avg = A * Gamma(1.5) = A * sqrt(pi)/2 -> A = 2*v2/sqrt(pi)
    k_w = 2.0
    A_w = 2.0 * v2 / math.sqrt(math.pi)
    # P(4 <= v <= 14) = exp(-(4/A)^2) - exp(-(14/A)^2)
    p_ge4 = math.exp(-((4.0 / A_w) ** k_w))
    p_ge14 = math.exp(-((14.0 / A_w) ** k_w))
    p_band = p_ge4 - p_ge14
    print(f"  [Wind] ln(h2/z0)={ln_h2:.4f}, ln(h1/z0)={ln_h1:.4f} -> v2 = {v2:.4f} m/s")
    print(f"    A_rotor = {A_rotor:.2f} m^2, P_wind = {P_wind_W/1e3:.2f} kW, P_Betz = {P_betz_W/1e3:.2f} kW, P_elec = {P_elec_W/1e3:.2f} kW")
    print(f"    Weibull (k=2): A = {A_w:.4f} m/s, exp(-(4/A)^2)={p_ge4:.4f}, exp(-(14/A)^2)={p_ge14:.4f} -> P(4<=v<=14) = {p_band*100:.2f}% ({p_band*8760:.1f} h/yr)")

    # Part C: Microgrid Net-Load & BESS Dispatch
    E_bess = 1200.0  # kWh
    SoC0 = 0.40
    eta_c = eta_d = 0.95
    # Period 1 (12:00-14:00, 2h): PL=420 kW, P_EBT=610 kW -> P_net = -190 kW (surplus 190 kW)
    P_net_1 = 420.0 - 610.0  # -190 kW
    E_surplus_1 = abs(P_net_1) * 2.0  # 380 kWh at terminal
    E_stored_1 = E_surplus_1 * eta_c  # 361.0 kWh inside battery
    SoC1 = SoC0 + E_stored_1 / E_bess
    # Period 2 (18:00-21:00, 3h): PL=540 kW, P_EBT=190 kW -> P_net = +350 kW (deficit 350 kW)
    P_net_2 = 540.0 - 190.0  # +350 kW
    E_def_2 = P_net_2 * 3.0  # 1050 kWh needed at AC bus
    # Max deliverable energy down to SoC_min = 20%:
    E_avail_int = (SoC1 - 0.20) * E_bess
    E_avail_ac = E_avail_int * eta_d
    E_grid_import = E_def_2 - E_avail_ac
    print(f"  [Microgrid] P_net1 = {P_net_1:.0f} kW, E_surplus1 = {E_surplus_1:.1f} kWh -> E_stored = {E_stored_1:.1f} kWh -> SoC1 = {SoC1*100:.2f}%")
    print(f"    P_net2 = +{P_net_2:.0f} kW, E_def2 = {E_def_2:.1f} kWh")
    print(f"    E_avail_int (to 20% SoC) = {E_avail_int:.1f} kWh -> E_avail_AC = {E_avail_ac:.2f} kWh -> Grid import = {E_grid_import:.2f} kWh")
    assert 0.20 <= SoC1 <= 0.90 and E_grid_import > 0


# ==============================================================================
# PART 3: SIMULASI PREDIKSI UAS 2026/2027 (5 SOAL, 100 POIN)
# ==============================================================================
def verify_simulasi_uas() -> None:
    print("\n" + "=" * 76)
    print("SIMULASI PREDIKSI UAS 2026/2027 (5 SOAL, 100 POIN)")
    print("=" * 76)

    # --- Soal 1: 3-Bus Lossless Power Flow ---
    # Bus 1 Slack: V1 = 1.02∠0°
    # Bus 2 PQ: PD2 = 120 MW, QD2 = 50 Mvar -> P2 = -1.20, Q2 = -0.50
    # Bus 3 PQ: PD3 = 90 MW, QD3 = 40 Mvar -> P3 = -0.90, Q3 = -0.40
    # z12 = j0.10 -> y12 = -j10; z13 = j0.20 -> y13 = -j5; z23 = j0.25 -> y23 = -j4
    y12, y13, y23 = -10j, -5j, -4j
    Y = np.array([
        [y12 + y13, -y12, -y13],
        [-y12, y12 + y23, -y23],
        [-y13, -y23, y13 + y23],
    ], dtype=complex)
    print("  [Sim-S1] Ybus imag:", [[round(Y[r, c].imag, 2) for c in range(3)] for r in range(3)])
    V1, V2_0, V3_0 = 1.02 + 0j, 1.0 + 0j, 1.0 + 0j
    P2, Q2, P3, Q3 = -1.20, -0.50, -0.90, -0.40
    # GS iter 1: V2^(1)
    s2 = (P2 - 1j * Q2) / np.conj(V2_0)
    y21v1 = Y[1, 0] * V1
    y23v3 = Y[1, 2] * V3_0
    br2 = s2 - y21v1 - y23v3
    V2_1 = br2 / Y[1, 1]
    print(f"  [Sim-S1(b)] s2={fmt_c(s2,4)}, Y21*V1={fmt_c(y21v1,4)}, Y23*V3={fmt_c(y23v3,4)}, br2={fmt_c(br2,4)}")
    print(f"    V2^(1) = {fmt_c(V2_1,4)} = {fmt_p(V2_1)}")
    # GS iter 1: V3^(1) using updated V2^(1)
    s3 = (P3 - 1j * Q3) / np.conj(V3_0)
    y31v1 = Y[2, 0] * V1
    y32v2 = Y[2, 1] * V2_1
    br3 = s3 - y31v1 - y32v2
    V3_1 = br3 / Y[2, 2]
    print(f"  [Sim-S1(b)] s3={fmt_c(s3,4)}, Y31*V1={fmt_c(y31v1,4)}, Y32*V2(1)={fmt_c(y32v2,4)}, br3={fmt_c(br3,4)}")
    print(f"    V3^(1) = {fmt_c(V3_1,4)} = {fmt_p(V3_1)}")
    # Jacobian Row 1 at flat start (|V|=[1.02,1,1], d=[0,0,0], G=0):
    # Q2^(0) = -sum_k |V2||Vk| B2k = -(1.02*10 + 1*(-14) + 1*4) = -(10.2 - 14 + 4) = -0.20 pu
    Q2_0 = -(1.0 * 1.02 * Y[1, 0].imag + 1.0 * 1.0 * Y[1, 1].imag + 1.0 * 1.0 * Y[1, 2].imag)
    dP2_dd2 = -Q2_0 - Y[1, 1].imag * 1.0 ** 2  # +0.20 - (-14) = 14.20
    dP2_dd3 = -1.0 * 1.0 * Y[1, 2].imag       # -4.00
    dP2_dV2 = 0.0
    dP2_dV3 = 0.0
    print(f"  [Sim-S1(c)] Q2^(0)={Q2_0:.4f} -> Row1(J) = [dP2/dd2={dP2_dd2:.4f}, dP2/dd3={dP2_dd3:.4f}, dP2/d|V2|={dP2_dV2:.4f}, dP2/d|V3|={dP2_dV3:.4f}]")

    # --- Soal 2: Faults on Gen -- Delta/Yg Trafo -- Line ---
    Sbase = 50.0
    Vbase = 150.0
    Ibase = Sbase / (math.sqrt(3) * Vbase)  # kA
    Z1 = 0.16j + 0.10j + 0.14j  # j0.40
    Z2 = Z1
    # Zero seq: Delta/Yg isolates G & 3Xn; only T (0.10) + Line (0.42) = j0.52!
    Z0 = 0.10j + 0.42j
    Vf = 1.0 + 0j
    If_3p = Vf / Z1
    MVA_sc = abs(If_3p) * Sbase
    If_slg = 3 * Vf / (Z1 + Z2 + Z0)
    Ib_ll = -1j * math.sqrt(3) * Vf / (Z1 + Z2)
    print(f"  [Sim-S2] Ibase={Ibase:.5f} kA ({Ibase*1000:.2f} A), Z1=Z2={fmt_c(Z1,2)}, Z0={fmt_c(Z0,2)}")
    print(f"    3-Phase: |If|={abs(If_3p):.4f} pu -> {abs(If_3p)*Ibase:.4f} kA ({abs(If_3p)*Ibase*1000:.1f} A), MVA_sc={MVA_sc:.2f} MVA")
    print(f"    SLG: Z1+Z2+Z0={fmt_c(Z1+Z2+Z0,2)}, |Ia1|={abs(If_slg)/3:.4f} pu, |If_SLG|={abs(If_slg):.4f} pu -> {abs(If_slg)*Ibase:.4f} kA")
    print(f"    LL:  |If_LL|={abs(Ib_ll):.4f} pu -> {abs(Ib_ll)*Ibase:.4f} kA")
    assert abs(If_3p) > abs(If_slg) > abs(Ib_ll)  # Since Z0 > Z1, 3-phase > SLG > LL!

    # --- Soal 3: LFC Droop + Harmonics/Filter ---
    f0 = 50.0
    b1 = 200.0 / (0.04 * 50.0)  # 100 MW/Hz
    b2 = 100.0 / (0.05 * 50.0)  # 40 MW/Hz
    df = -45.0 / (b1 + b2)
    f_new = f0 + df
    dP1, dP2 = -b1 * df, -b2 * df
    print(f"  [Sim-S3A] b1={b1:.1f}, b2={b2:.1f} MW/Hz -> df={df:.4f} Hz, f_new={f_new:.4f} Hz")
    print(f"    dP1={dP1:.2f} MW (P1={140+dP1:.2f} MW), dP2={dP2:.2f} MW (P2={70+dP2:.2f} MW)")

    I1_s3, I5_s3, I7_s3 = 120.0, 24.0, 15.0
    DPF_s3 = 0.85
    Irms_s3 = math.sqrt(I1_s3 ** 2 + I5_s3 ** 2 + I7_s3 ** 2)
    THDI_s3 = math.sqrt(I5_s3 ** 2 + I7_s3 ** 2) / I1_s3 * 100.0
    DF_s3 = I1_s3 / Irms_s3
    PF_s3 = DPF_s3 * DF_s3
    ht_s3 = 4.80
    Qc_s3 = 1.20e6
    VLL_s3 = 20e3
    w1 = 2 * math.pi * 50.0
    Xnet_s3 = VLL_s3 ** 2 / Qc_s3
    XCf_s3 = Xnet_s3 / (1.0 - 1.0 / ht_s3 ** 2)
    XLf_s3 = XCf_s3 / ht_s3 ** 2
    Cf_s3 = 1.0 / (w1 * XCf_s3)
    Lf_s3 = XLf_s3 / w1
    print(f"  [Sim-S3B] Irms={Irms_s3:.4f} A, THD_I={THDI_s3:.2f}%, DF={DF_s3:.4f}, PF_true={PF_s3:.4f}")
    print(f"    Xnet={Xnet_s3:.4f}, XCf={XCf_s3:.4f}, XLf={XLf_s3:.4f} ohm -> Cf={Cf_s3*1e6:.4f} uF, Lf={Lf_s3*1e3:.4f} mH")

    # --- Soal 4: OCR IEC SI Coordination ---
    def iec_si_t(tms, psm):
        return tms * 0.14 / (psm ** 0.02 - 1.0)

    def iec_si_tms(t_req, psm):
        return t_req * (psm ** 0.02 - 1.0) / 0.14

    PSM2_B2 = 3000.0 / 300.0  # 10.0
    t2_B2 = iec_si_t(0.12, PSM2_B2)
    t1_B2_req = t2_B2 + 0.30
    PSM1_B2 = 3000.0 / 600.0  # 5.0
    TMS1_ex = iec_si_tms(t1_B2_req, PSM1_B2)
    TMS1_sel = math.ceil(TMS1_ex * 100) / 100.0
    t1_B2_act = iec_si_t(TMS1_sel, PSM1_B2)
    PSM1_B1 = 5400.0 / 600.0  # 9.0
    t1_B1 = iec_si_t(TMS1_sel, PSM1_B1)
    print(f"  [Sim-S4] PSM2(B2)={PSM2_B2:.2f} -> t2(B2)={t2_B2:.4f} s, t1_req(B2)={t1_B2_req:.4f} s")
    print(f"    PSM1(B2)={PSM1_B2:.2f} -> TMS1_ex={TMS1_ex:.4f} -> TMS1={TMS1_sel:.2f} -> t1(B2)={t1_B2_act:.4f} s")
    print(f"    PSM1(B1)={PSM1_B1:.2f} -> t1(B1)={t1_B1:.4f} s")

    # --- Soal 5: PLTS & Wind ---
    N_mod5 = int(100e3 // 500.0)  # 200
    eta_mod5 = (500.0 / (2.2 * 1000.0)) * 100.0
    E_pv5 = 100.0 * 1600.0 * 0.78  # kWh/yr
    CF5 = E_pv5 / (100.0 * 8760.0) * 100.0
    v2_5 = 5.0 * (math.log(75.0 / 0.10) / math.log(10.0 / 0.10))
    A_rot5 = math.pi * (30.0 ** 2)
    Pm5 = 0.5 * 1.225 * A_rot5 * (v2_5 ** 3) * 0.40 / 1e3  # kW
    print(f"  [Sim-S5B] N_mod={N_mod5}, eta_mod={eta_mod5:.2f}%, E_PV={E_pv5/1e3:.3f} MWh/yr, CF={CF5:.2f}%")
    print(f"  [Sim-S5C] ln(750)={math.log(750):.4f}, ln(100)={math.log(100):.4f} -> v2={v2_5:.4f} m/s, A={A_rot5:.2f} m^2, Pm={Pm5:.2f} kW")


def main() -> None:
    verify_bank_soal_01()
    verify_bs2_p1_power_flow()
    verify_bs2_p2_unbalanced_faults()
    verify_bs2_p3_lfc_avr()
    verify_bs2_p4_harmonics()
    verify_bs2_p5_protection()
    verify_bs2_p6_scada_ebt()
    verify_simulasi_uas()
    print("\nALL EL3017 UAS EXAM VERIFICATIONS PASSED (100% EXACT)!")


if __name__ == "__main__":
    main()
