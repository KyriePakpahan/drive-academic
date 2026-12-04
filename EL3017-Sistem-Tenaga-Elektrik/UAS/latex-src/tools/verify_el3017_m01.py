#!/usr/bin/env python3
"""
Independent NumPy / SymPy numerical verification suite for EL3017 UAS Modul-01:
Matriks Jaringan dan Analisis Aliran Daya.

Verifies every worked example, matrix entry, iteration table, Jacobian, line flow,
loss, power balance, convergence curve, and exercise answer in modul-01.tex.
"""
import math
import numpy as np
import sympy as sp


def c_polar(z: complex) -> tuple[float, float]:
    """Return (magnitude, angle_deg) of a complex number."""
    return abs(z), math.degrees(math.atan2(z.imag, z.real))


def verify_example_1_1_4bus_ybus_zbus() -> dict:
    """
    Contoh 1.1: 4-bus system with pi-lines (including shunt charging jB/2)
    and an off-nominal tap-changing transformer (a = 1.05 on Bus 3 side)
    between Bus 3 and Bus 4.
    """
    # Lines: (i, j, R, X, B_total) -- 0-indexed
    lines = [
        (0, 1, 0.02, 0.08, 0.04),  # Line 1-2
        (0, 2, 0.03, 0.12, 0.03),  # Line 1-3
        (1, 2, 0.025, 0.10, 0.03), # Line 2-3
    ]
    # Off-nominal transformer between Bus 3 (tap side, index 2) and Bus 4 (nominal side, index 3)
    # z_t = j0.08 pu, tap ratio a = 1.05 (a : 1, tap at Bus 3)
    z_t = 0.0 + 0.08j
    y_t = 1.0 / z_t
    a = 1.05

    Y = np.zeros((4, 4), dtype=complex)
    for i, j, r, x, b_tot in lines:
        y_ser = 1.0 / complex(r, x)
        y_sh = 1j * (b_tot / 2.0)
        Y[i, i] += y_ser + y_sh
        Y[j, j] += y_ser + y_sh
        Y[i, j] -= y_ser
        Y[j, i] -= y_ser

    # Off-nominal tap pi-equivalent:
    # Series branch: y_t / a
    # Shunt at tap side (Bus 3): (1 - a) * y_t / a^2  => diagonal add y_t / a^2
    # Shunt at nominal side (Bus 4): (a - 1) * y_t / a => diagonal add y_t
    Y[2, 2] += y_t / (a ** 2)
    Y[3, 3] += y_t
    Y[2, 3] -= y_t / a
    Y[3, 2] -= y_t / a

    # Shunt inductive reactor at Bus 4 (Y_40 = -j0.50 pu) for overvoltage control
    y_reactor_4 = -0.50j
    Y[3, 3] += y_reactor_4

    Z = np.linalg.inv(Y)
    # Verify Y @ Z == I
    assert np.allclose(Y @ Z, np.eye(4), atol=1e-12), "Ybus * Zbus != I"
    assert np.allclose(Y, Y.T, atol=1e-12), "Ybus not symmetric"

    print("=== CONTOH 1.1: 4-Bus Ybus & Zbus (with pi-charging & tap a=1.05) ===")
    for i, j, r, x, b_tot in lines:
        ys = 1.0 / complex(r, x)
        print(f"  y_{i+1}{j+1} = 1/({r}+j{x}) = {ys.real:.4f} {ys.imag:+.4f}j pu, jB/2 = j{b_tot/2:.4f}")
    print(f"  y_t = 1/(j0.08) = {y_t.real:.4f} {y_t.imag:+.4f}j pu, a = {a}")
    print(f"  Xfmr pi: y_ser = y_t/a = {(y_t/a).imag:+.4f}j, y_sh3 = {(y_t*(1-a)/a**2).imag:+.4f}j, y_sh4 = {(y_t*(a-1)/a).imag:+.4f}j")
    print("  Ybus:")
    for r_idx in range(4):
        row_str = "  ".join(f"{Y[r_idx, c].real:8.4f}{Y[r_idx, c].imag:+8.4f}j" for c in range(4))
        print(f"    Row {r_idx+1}: {row_str}")
    print("  Zbus diagonal (driving-point impedances):")
    for i in range(4):
        print(f"    Z_{i+1}{i+1} = {Z[i,i].real:.4f} {Z[i,i].imag:+.4f}j pu")
    print(f"    Z_14 = {Z[0,3].real:.4f} {Z[0,3].imag:+.4f}j pu")
    return {"Y": Y, "Z": Z}


def verify_example_1_2_two_bus_physics() -> dict:
    """
    Contoh 1.2: Active & reactive power transfer on a 2-bus link.
    Compare lossless (R=0, X=0.10) vs lossy (R=0.02, X=0.10) at
    |V1|=1.05 pu, |V2|=1.00 pu, delta1=15 deg, delta2=0 deg, Sbase=100 MVA.
    """
    V1 = 1.05 * np.exp(1j * math.radians(15.0))
    V2 = 1.00 * np.exp(1j * 0.0)
    Sbase = 100.0

    # Case A: Lossless R=0, X=0.10
    z_a = 0.10j
    I12_a = (V1 - V2) / z_a
    S12_a = V1 * np.conj(I12_a)
    S21_a = V2 * np.conj(-I12_a)
    SL_a = S12_a + S21_a

    # Analytic formulas check
    P12_ana = (1.05 * 1.00 / 0.10) * math.sin(math.radians(15.0))
    Q12_ana = (1.05 / 0.10) * (1.05 - 1.00 * math.cos(math.radians(15.0)))
    assert abs(S12_a.real - P12_ana) < 1e-12
    assert abs(S12_a.imag - Q12_ana) < 1e-12
    assert abs(SL_a.real) < 1e-12

    # Case B: Lossy R=0.02, X=0.10 (R/X = 0.2)
    z_b = 0.02 + 0.10j
    I12_b = (V1 - V2) / z_b
    S12_b = V1 * np.conj(I12_b)
    S21_b = V2 * np.conj(-I12_b)
    SL_b = S12_b + S21_b
    # Verify loss = |I|^2 * Z
    assert abs(SL_b - (abs(I12_b) ** 2) * z_b) < 1e-12

    print("\n=== CONTOH 1.2: Two-Bus Power Transfer Physics ===")
    print(f"  Lossless (j0.10): I12={abs(I12_a):.4f}@{math.degrees(np.angle(I12_a)):.2f} deg")
    print(f"    S12 = {S12_a.real:.4f} + j{S12_a.imag:.4f} pu ({S12_a.real*Sbase:.2f} MW, {S12_a.imag*Sbase:.2f} Mvar)")
    print(f"    S21 = {S21_a.real:.4f} + j{S21_a.imag:.4f} pu, SL = {SL_a.real:.4f} + j{SL_a.imag:.4f} pu")
    print(f"  Lossy (0.02+j0.10): |Z|={abs(z_b):.5f}, gamma={math.degrees(np.angle(z_b)):.2f} deg")
    print(f"    I12={abs(I12_b):.4f}@{math.degrees(np.angle(I12_b)):.2f} deg")
    print(f"    S12 = {S12_b.real:.4f} + j{S12_b.imag:.4f} pu ({S12_b.real*Sbase:.2f} MW, {S12_b.imag*Sbase:.2f} Mvar)")
    print(f"    S21 = {S21_b.real:.4f} + j{S21_b.imag:.4f} pu ({S21_b.real*Sbase:.2f} MW, {S21_b.imag*Sbase:.2f} Mvar)")
    print(f"    SL  = {SL_b.real:.4f} + j{SL_b.imag:.4f} pu ({SL_b.real*Sbase:.2f} MW, {SL_b.imag*Sbase:.2f} Mvar)")
    return {"lossless": (S12_a, S21_a, SL_a), "lossy": (S12_b, S21_b, SL_b)}


def verify_example_1_3_ste07_2bus() -> dict:
    """
    Contoh 1.3: Official STE-07 2-bus lecture benchmark (Dr. Fathin SR, hlm. 23-28 & 43-52).
    Bus 1 Slack: V1 = 1.0<0 pu; Line ZL = j0.1 pu; Bus 2 PQ Load: P2=200 MW, Q2=100 Mvar (Sbase=100 MVA).
    Verify Gauss-Seidel (5 iters), Newton-Raphson (3 iters), and exact Slack power (200 MW, 168.338 Mvar).
    """
    V1 = 1.0 + 0.0j
    Y21 = 10.0j
    Y22 = -10.0j
    P2s, Q2s = -2.0, -1.0

    # Gauss-Seidel
    V2 = 1.0 + 0.0j
    gs_hist = []
    for k in range(1, 7):
        V2_new = (1.0 / Y22) * ((P2s - 1j * Q2s) / np.conj(V2) - Y21 * V1)
        mag, ang = c_polar(V2_new)
        gs_hist.append((k, V2_new, mag, ang))
        V2 = V2_new

    # Newton-Raphson exact solve
    d2, v2 = 0.0, 1.0
    nr_hist = []
    for k in range(1, 5):
        P_calc = 10.0 * v2 * math.sin(d2)
        Q_calc = 10.0 * v2**2 - 10.0 * v2 * math.cos(d2)
        dP = P2s - P_calc
        dQ = Q2s - Q_calc
        J = np.array([
            [10.0 * v2 * math.cos(d2), 10.0 * math.sin(d2)],
            [10.0 * v2 * math.sin(d2), 20.0 * v2 - 10.0 * math.cos(d2)],
        ])
        dx = np.linalg.solve(J, np.array([dP, dQ]))
        d2 += dx[0]
        v2 += dx[1]
        nr_hist.append((k, d2, math.degrees(d2), v2, max(abs(dP), abs(dQ))))

    V2_exact = v2 * np.exp(1j * d2)
    I12 = (V1 - V2_exact) / 0.1j
    S1 = V1 * np.conj(I12)
    assert abs(v2 - 0.85539) < 1e-4
    assert abs(math.degrees(d2) - (-13.522)) < 1e-2
    assert abs(S1.imag * 100.0 - 168.338) < 0.05

    print("\n=== CONTOH 1.3: STE-07 Official 2-Bus Benchmark ===")
    for k, vc, mag, ang in gs_hist[:5]:
        print(f"  GS iter {k}: V2 = {vc.real:.4f}{vc.imag:+.4f}j = {mag:.4f} < {ang:.2f} deg")
    for k, dr, dd, vm, mm in nr_hist:
        print(f"  NR iter {k}: d2 = {dr:.5f} rad ({dd:.3f} deg), |V2| = {vm:.5f} pu (prev max mismatch={mm:.6f})")
    print(f"  Exact Slack S1 = {S1.real*100:.3f} MW + j{S1.imag*100:.3f} Mvar (DIgSILENT: 200.000 MW, 168.338 Mvar)")
    return {"gs": gs_hist, "nr": nr_hist, "S1": S1}


def build_3bus_system():
    """
    Core 3-bus test system used consistently across Contoh 1.4 (GS), Contoh 1.5 (NR),
    Contoh 1.6 (FDPF & DC PF), and convergence comparison plot.
      Sbase = 100 MVA
      Bus 1 (Slack): V1 = 1.04 < 0 deg pu
      Bus 2 (PQ):    PD2 = 180 MW (1.80 pu), QD2 = 90 Mvar (0.90 pu) -> P2sch = -1.80, Q2sch = -0.90
      Bus 3 (PV):    PG3 = 120 MW (1.20 pu), PD3 = 0, |V3| = 1.04 pu, QG3 in [-0.40, 0.80] pu
      Lines (pi-model):
        1-2: z = 0.02 + j0.08 pu, B_total = 0.04 pu (jB/2 = j0.02)
        1-3: z = 0.03 + j0.12 pu, B_total = 0.03 pu (jB/2 = j0.015)
        2-3: z = 0.025 + j0.10 pu, B_total = 0.03 pu (jB/2 = j0.015)
    """
    branches = [
        (0, 1, 0.02, 0.08, 0.04),
        (0, 2, 0.03, 0.12, 0.03),
        (1, 2, 0.025, 0.10, 0.03),
    ]
    Y = np.zeros((3, 3), dtype=complex)
    for i, j, r, x, b_tot in branches:
        ys = 1.0 / complex(r, x)
        ysh = 1j * (b_tot / 2.0)
        Y[i, i] += ys + ysh
        Y[j, j] += ys + ysh
        Y[i, j] -= ys
        Y[j, i] -= ys

    spec = {
        "Sbase": 100.0,
        "V1_mag": 1.04,
        "V3_mag": 1.04,
        "P2_sch": -1.80,
        "Q2_sch": -0.90,
        "P3_sch": 1.20,
        "Q3_min": -0.40,
        "Q3_max": 0.80,
        "branches": branches,
        "Y": Y,
    }
    return spec


def calc_bus_powers(Y: np.ndarray, V: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return P, Q arrays (pu) for all buses given Ybus and complex V."""
    I = Y @ V
    S = V * np.conj(I)
    return S.real, S.imag


def max_mismatch_3bus(Y: np.ndarray, V: np.ndarray, spec: dict) -> float:
    """Compute max(|dP2|, |dP3|, |dQ2|) in pu."""
    P, Q = calc_bus_powers(Y, V)
    return max(
        abs(spec["P2_sch"] - P[1]),
        abs(spec["P3_sch"] - P[2]),
        abs(spec["Q2_sch"] - Q[1]),
    )


def verify_3bus_gauss_seidel(spec: dict) -> dict:
    """Contoh 1.4: Gauss-Seidel on the 3-bus system (Slack, PQ, PV with Q-limit check)."""
    Y = spec["Y"]
    V = np.array([spec["V1_mag"] + 0j, 1.0 + 0j, spec["V3_mag"] + 0j], dtype=complex)
    history = []
    # Initial mismatch (iter 0)
    m0 = max_mismatch_3bus(Y, V, spec)
    history.append((0, V.copy(), m0, None))

    print("\n=== CONTOH 1.4: 3-Bus System Ybus & Gauss-Seidel ===")
    for r in range(3):
        row_s = "  ".join(f"{Y[r,c].real:8.4f}{Y[r,c].imag:+8.4f}j" for c in range(3))
        print(f"  Y row {r+1}: {row_s}")
    print("  Y polar (|Y|, theta deg):")
    for r in range(3):
        pol_s = "  ".join(f"{abs(Y[r,c]):7.4f}<{math.degrees(np.angle(Y[r,c])):7.2f}" for c in range(3))
        print(f"    Row {r+1}: {pol_s}")

    for k in range(1, 41):
        # Bus 2 (PQ)
        V2_new = (1.0 / Y[1, 1]) * (
            (spec["P2_sch"] - 1j * spec["Q2_sch"]) / np.conj(V[1])
            - (Y[1, 0] * V[0] + Y[1, 2] * V[2])
        )
        V[1] = V2_new

        # Bus 3 (PV): compute Q3 using updated V2
        I3 = Y[2, 0] * V[0] + Y[2, 1] * V[1] + Y[2, 2] * V[2]
        Q3_calc = -(np.conj(V[2]) * I3).imag
        assert spec["Q3_min"] <= Q3_calc <= spec["Q3_max"], f"Q3 limit hit at iter {k}: {Q3_calc}"

        V3_tent = (1.0 / Y[2, 2]) * (
            (spec["P3_sch"] - 1j * Q3_calc) / np.conj(V[2])
            - (Y[2, 0] * V[0] + Y[2, 1] * V[1])
        )
        # Preserve phase angle, enforce |V3| = 1.04 pu
        V3_corr = spec["V3_mag"] * V3_tent / abs(V3_tent)
        V[2] = V3_corr

        mm = max_mismatch_3bus(Y, V, spec)
        history.append((k, V.copy(), mm, Q3_calc))
        if k <= 3:
            m2, a2 = c_polar(V[1])
            m3t, a3t = c_polar(V3_tent)
            m3, a3 = c_polar(V[2])
            print(
                f"  GS iter {k}: V2={V[1].real:.5f}{V[1].imag:+.5f}j ({m2:.5f}<{a2:.3f} deg) | "
                f"Q3={Q3_calc:.5f} | V3_tent={V3_tent.real:.5f}{V3_tent.imag:+.5f}j ({m3t:.5f}<{a3t:.3f} deg) -> "
                f"V3={V[2].real:.5f}{V[2].imag:+.5f}j ({m3:.5f}<{a3:.3f} deg) | max|dS|={mm:.6e}"
            )
        elif k in (5, 10, 15, 20, 25, 30, 35, 40):
            m2, a2 = c_polar(V[1])
            m3, a3 = c_polar(V[2])
            print(f"  GS iter {k:2d}: |V2|={m2:.5f}, d2={a2:.3f} deg, d3={a3:.3f} deg, Q3={Q3_calc:.5f}, max|dS|={mm:.3e}")

    return {"V_final": V, "history": history}


def verify_3bus_newton_raphson(spec: dict) -> dict:
    """
    Contoh 1.5: Polar Newton-Raphson on the 3-bus system.
    State vector x = [delta2, delta3, |V2|]^T.
    """
    Y = spec["Y"]
    G, B = Y.real, Y.imag
    Ymag = np.abs(Y)
    theta = np.angle(Y)

    # Flat start: d1=0, d2=0, d3=0; |V1|=1.04, |V2|=1.00, |V3|=1.04
    d = np.array([0.0, 0.0, 0.0])
    Vm = np.array([spec["V1_mag"], 1.00, spec["V3_mag"]])

    history = []
    print("\n=== CONTOH 1.5: 3-Bus Polar Newton-Raphson ===")

    for k in range(6):
        V = Vm * np.exp(1j * d)
        P, Q = calc_bus_powers(Y, V)
        dP2 = spec["P2_sch"] - P[1]
        dP3 = spec["P3_sch"] - P[2]
        dQ2 = spec["Q2_sch"] - Q[1]
        mismatch = np.array([dP2, dP3, dQ2])
        mm = float(np.max(np.abs(mismatch)))
        history.append((k, d.copy(), Vm.copy(), mismatch.copy(), mm))

        print(
            f"  NR iter {k}: P2={P[1]:.6f}, P3={P[2]:.6f}, Q2={Q[1]:.6f} | "
            f"mismatch=[{dP2:+.6f}, {dP3:+.6f}, {dQ2:+.6f}] | max={mm:.3e}"
        )
        if mm < 1e-12:
            break

        # Build exact 3x3 Jacobian for x = [d2, d3, |V2|]
        # J1 (dP/dd)
        J11 = -Q[1] - (Vm[1] ** 2) * B[1, 1]                          # dP2/dd2
        J12 = -Vm[1] * Vm[2] * Ymag[1, 2] * math.sin(theta[1, 2] + d[2] - d[1])  # dP2/dd3
        J21 = -Vm[2] * Vm[1] * Ymag[2, 1] * math.sin(theta[2, 1] + d[1] - d[2])  # dP3/dd2
        J22 = -Q[2] - (Vm[2] ** 2) * B[2, 2]                          # dP3/dd3

        # J2 (dP/d|V2|)
        J13 = (P[1] / Vm[1]) + Vm[1] * G[1, 1]                        # dP2/d|V2|
        J23 = Vm[2] * Ymag[2, 1] * math.cos(theta[2, 1] + d[1] - d[2]) # dP3/d|V2|

        # J3 (dQ2/dd)
        J31 = P[1] - (Vm[1] ** 2) * G[1, 1]                           # dQ2/dd2
        J32 = -Vm[1] * Vm[2] * Ymag[1, 2] * math.cos(theta[1, 2] + d[2] - d[1])  # dQ2/dd3

        # J4 (dQ2/d|V2|)
        J33 = (Q[1] / Vm[1]) - Vm[1] * B[1, 1]                        # dQ2/d|V2|

        J = np.array([
            [J11, J12, J13],
            [J21, J22, J23],
            [J31, J32, J33],
        ])

        # Cross-check Jacobian numerically via finite differences!
        eps = 1e-7
        J_fd = np.zeros((3, 3))
        for col in range(3):
            dp = d.copy()
            vp = Vm.copy()
            if col == 0:
                dp[1] += eps
            elif col == 1:
                dp[2] += eps
            else:
                vp[1] += eps
            Pp, Qp = calc_bus_powers(Y, vp * np.exp(1j * dp))
            dm = d.copy()
            vm = Vm.copy()
            if col == 0:
                dm[1] -= eps
            elif col == 1:
                dm[2] -= eps
            else:
                vm[1] -= eps
            Pm, Qm = calc_bus_powers(Y, vm * np.exp(1j * dm))
            J_fd[:, col] = np.array([Pp[1] - Pm[1], Pp[2] - Pm[2], Qp[1] - Qm[1]]) / (2 * eps)
        assert np.allclose(J, J_fd, atol=1e-6), f"Analytic vs FD Jacobian mismatch:\n{J}\n{J_fd}"

        dx = np.linalg.solve(J, mismatch)
        if k <= 1:
            print(f"    Jacobian J({k}):")
            for row in J:
                print("      [" + "  ".join(f"{val:10.5f}" for val in row) + "]")
            print(
                f"    dx({k}) = [dd2={dx[0]:+.6f} rad ({math.degrees(dx[0]):+.4f} deg), "
                f"dd3={dx[1]:+.6f} rad ({math.degrees(dx[1]):+.4f} deg), d|V2|={dx[2]:+.6f} pu]"
            )
        d[1] += dx[0]
        d[2] += dx[1]
        Vm[1] += dx[2]
        print(
            f"    Updated ({k+1}): d2={d[1]:+.6f} rad ({math.degrees(d[1]):+.4f} deg), "
            f"d3={d[2]:+.6f} rad ({math.degrees(d[2]):+.4f} deg), |V2|={Vm[1]:.6f} pu"
        )

    # Final voltages, slack power, PV Q3, line flows, losses, and global balance
    V_sol = Vm * np.exp(1j * d)
    P_sol, Q_sol = calc_bus_powers(Y, V_sol)
    Sbase = spec["Sbase"]
    print("\n  --- Final Converged 3-Bus Solution (NR) ---")
    for i in range(3):
        print(
            f"    Bus {i+1}: |V|={Vm[i]:.6f} pu, delta={math.degrees(d[i]):+.4f} deg ({d[i]:+.6f} rad) | "
            f"P={P_sol[i]:+.6f} pu ({P_sol[i]*Sbase:+.3f} MW), Q={Q_sol[i]:+.6f} pu ({Q_sol[i]*Sbase:+.3f} Mvar)"
        )
    assert spec["Q3_min"] <= Q_sol[2] <= spec["Q3_max"], "PV Bus 3 exceeded Q limits!"

    print("  --- Branch Flows & Losses ---")
    tot_PL = 0.0
    tot_QL = 0.0
    branch_results = []
    for i, j, r, x, b_tot in spec["branches"]:
        ys = 1.0 / complex(r, x)
        ysh = 1j * (b_tot / 2.0)
        I_ij = (V_sol[i] - V_sol[j]) * ys + V_sol[i] * ysh
        I_ji = (V_sol[j] - V_sol[i]) * ys + V_sol[j] * ysh
        S_ij = V_sol[i] * np.conj(I_ij)
        S_ji = V_sol[j] * np.conj(I_ji)
        S_L = S_ij + S_ji
        tot_PL += S_L.real
        tot_QL += S_L.imag
        branch_results.append((i + 1, j + 1, S_ij, S_ji, S_L))
        print(
            f"    Line {i+1}-{j+1}: S_{i+1}{j+1} = {S_ij.real*Sbase:+8.3f} {S_ij.imag*Sbase:+8.3f}j MVA | "
            f"S_{j+1}{i+1} = {S_ji.real*Sbase:+8.3f} {S_ji.imag*Sbase:+8.3f}j MVA | "
            f"Loss = {S_L.real*Sbase:+6.3f} MW {S_L.imag*Sbase:+7.3f} Mvar"
        )

    # Check global power conservation: sum(P_inj) = sum(P_loss), sum(Q_inj) = sum(Q_loss)
    assert abs(np.sum(P_sol) - tot_PL) < 1e-10, "Active power balance failed!"
    assert abs(np.sum(Q_sol) - tot_QL) < 1e-10, "Reactive power balance failed!"
    PD_tot = -spec["P2_sch"]
    QD_tot = -spec["Q2_sch"]
    print(f"  Total Losses: P_L = {tot_PL*Sbase:.4f} MW ({tot_PL:.6f} pu), Q_L (net) = {tot_QL*Sbase:+.4f} Mvar ({tot_QL:+.6f} pu)")
    print(f"  Power Balance Check: sum(P_G) = {(P_sol[0]+P_sol[2])*Sbase:.4f} MW == P_D + P_L = {(PD_tot+tot_PL)*Sbase:.4f} MW [OK]")
    print(f"  Reactive Balance Check: sum(Q_G) = {(Q_sol[0]+Q_sol[2])*Sbase:.4f} Mvar == Q_D + Q_L = {(QD_tot+tot_QL)*Sbase:.4f} Mvar [OK]")
    return {"V_sol": V_sol, "P_sol": P_sol, "Q_sol": Q_sol, "branches": branch_results, "history": history}


def verify_3bus_fdpf_and_dcpf(spec: dict, nr_res: dict) -> dict:
    """
    Contoh 1.6: Fast Decoupled Power Flow (XB convention) & DC Power Flow
    on the exact same 3-bus system, plus comparison against NR.
    """
    Y = spec["Y"]
    # Build B' (2x2 for buses 2,3 using lossless series reactances 1/x_ik, sign convention B' * dd = dP/|V|)
    Bp = np.zeros((2, 2), dtype=float)
    for i, j, r, x, b_tot in spec["branches"]:
        b_ser = 1.0 / x  # positive susceptance magnitude
        if i >= 1:
            Bp[i - 1, i - 1] += b_ser
        if j >= 1:
            Bp[j - 1, j - 1] += b_ser
        if i >= 1 and j >= 1:
            Bp[i - 1, j - 1] -= b_ser
            Bp[j - 1, i - 1] -= b_ser

    # Build B'' (1x1 for PQ bus 2 from -Im(Y_bus))
    Bpp = np.array([[-Y[1, 1].imag]], dtype=float)

    print("\n=== CONTOH 1.6: 3-Bus Fast Decoupled (XB) & DC Power Flow ===")
    print(f"  B' (2x2) =\n{Bp}")
    print(f"  B'' (1x1) = {Bpp}")

    d = np.array([0.0, 0.0, 0.0])
    Vm = np.array([spec["V1_mag"], 1.00, spec["V3_mag"]])
    fd_hist = []
    mm0 = max_mismatch_3bus(Y, Vm * np.exp(1j * d), spec)
    fd_hist.append((0, d.copy(), Vm.copy(), mm0))

    for k in range(1, 21):
        # P-delta half-iteration
        V = Vm * np.exp(1j * d)
        P, Q = calc_bus_powers(Y, V)
        dP_scaled = np.array([
            (spec["P2_sch"] - P[1]) / Vm[1],
            (spec["P3_sch"] - P[2]) / Vm[2],
        ])
        dd = np.linalg.solve(Bp, dP_scaled)
        d[1] += dd[0]
        d[2] += dd[1]

        # Q-V half-iteration (using freshly updated angles!)
        V = Vm * np.exp(1j * d)
        P, Q = calc_bus_powers(Y, V)
        dQ_scaled = np.array([(spec["Q2_sch"] - Q[1]) / Vm[1]])
        dV = np.linalg.solve(Bpp, dQ_scaled)
        Vm[1] += dV[0]

        mm = max_mismatch_3bus(Y, Vm * np.exp(1j * d), spec)
        fd_hist.append((k, d.copy(), Vm.copy(), mm))
        if k <= 6 or k in (8, 10, 12, 15):
            print(
                f"  FDPF iter {k:2d}: d2={d[1]:+.6f} rad ({math.degrees(d[1]):+.4f} deg), "
                f"d3={d[2]:+.6f} rad ({math.degrees(d[2]):+.4f} deg), |V2|={Vm[1]:.6f} pu | max|dS|={mm:.3e}"
            )
        if k == 1:
            print(f"    FDPF Iter 1 details: dP/|V|={dP_scaled}, dd={dd}, dQ2/|V2| (after angle upd)={dQ_scaled}, d|V2|={dV}")

    # Verify FDPF converges to exact same NR solution!
    assert np.allclose(Vm * np.exp(1j * d), nr_res["V_sol"], atol=1e-6), "FDPF did not match NR!"

    # DC Power Flow: Bp * [d2, d3]^T = [P2_sch, P3_sch]^T
    d_dc = np.linalg.solve(Bp, np.array([spec["P2_sch"], spec["P3_sch"]]))
    d_dc_full = np.array([0.0, d_dc[0], d_dc[1]])
    print("\n  --- DC Power Flow (Non-Iterative Linear Approximation) ---")
    print(f"    d2_DC = {d_dc[0]:+.6f} rad ({math.degrees(d_dc[0]):+.4f} deg) vs NR {math.degrees(np.angle(nr_res['V_sol'][1])):+.4f} deg")
    print(f"    d3_DC = {d_dc[1]:+.6f} rad ({math.degrees(d_dc[1]):+.4f} deg) vs NR {math.degrees(np.angle(nr_res['V_sol'][2])):+.4f} deg")
    Sbase = spec["Sbase"]
    dc_flows = {}
    for i, j, r, x, _ in spec["branches"]:
        p_dc = (d_dc_full[i] - d_dc_full[j]) / x * Sbase
        dc_flows[(i + 1, j + 1)] = p_dc
        print(f"    P_{i+1}{j+1}_DC = {p_dc:+8.3f} MW")
    # Check DC slack P1 = -P2 - P3 = 60 MW
    P1_dc = dc_flows[(1, 2)] + dc_flows[(1, 3)]
    assert abs(P1_dc - 60.0) < 1e-10
    print(f"    P1_DC = {P1_dc:.3f} MW (NR P1 = {nr_res['P_sol'][0]*Sbase:.3f} MW; diff = {(nr_res['P_sol'][0]*Sbase - P1_dc):.3f} MW losses)")
    return {"Bp": Bp, "Bpp": Bpp, "fd_hist": fd_hist, "d_dc": d_dc_full, "dc_flows": dc_flows}


def verify_exercises(spec: dict, nr_res: dict) -> dict:
    """Verify all 5 Latihan answers in modul-01.tex."""
    print("\n=== VERIFIKASI JAWABAN LATIHAN 1.1 -- 1.5 ===")
    # Latihan 1.1: Add a shunt capacitor bank Q_c = 25 Mvar (y_cap = +j0.25 pu at 1.0 pu) at Bus 2 of 3-bus system,
    # and add a parallel line identical to Line 2-3 (z = 0.025 + j0.10, B_tot = 0.03).
    Y = spec["Y"].copy()
    y_23 = 1.0 / (0.025 + 0.10j)
    Y22_new = Y[1, 1] + 0.25j + y_23 + 0.015j
    Y23_new = Y[1, 2] - y_23
    print(f"  Latihan 1.1: Y22_new = {Y22_new.real:.4f} {Y22_new.imag:+.4f}j pu, Y23_new = {Y23_new.real:.4f} {Y23_new.imag:+.4f}j pu")

    # Latihan 1.2: Lossless 150 kV line X = 30 ohm, |V1|=154 kV, |V2|=150 kV, delta12 = 20 deg -> Pmax, P12, Q12
    V1_kv, V2_kv, X_ohm = 154.0, 150.0, 30.0
    Pmax = V1_kv * V2_kv / X_ohm
    P12 = Pmax * math.sin(math.radians(20.0))
    Q12 = (V1_kv / X_ohm) * (V1_kv - V2_kv * math.cos(math.radians(20.0)))
    print(f"  Latihan 1.2: Pmax = {Pmax:.2f} MW, P12 = {P12:.2f} MW, Q12 = {Q12:.2f} Mvar")

    # Latihan 1.3: Acceleration factor alpha = 1.5 applied to Bus 2 after GS Iteration 1 of 3-bus system
    V0_2 = 1.0 + 0.0j
    V1_2 = (1.0 / Y[1, 1]) * (
        (spec["P2_sch"] - 1j * spec["Q2_sch"]) / np.conj(V0_2)
        - (Y[1, 0] * spec["V1_mag"] + Y[1, 2] * spec["V3_mag"])
    )
    V1_2_acc = V0_2 + 1.5 * (V1_2 - V0_2)
    m_acc, a_acc = c_polar(V1_2_acc)
    print(f"  Latihan 1.3: V2^(1) = {V1_2.real:.5f}{V1_2.imag:+.5f}j -> V2_acc(a=1.5) = {V1_2_acc.real:.5f}{V1_2_acc.imag:+.5f}j ({m_acc:.5f}<{a_acc:.2f} deg)")

    # Latihan 1.4: PV -> PQ bus switching on 3-bus system if Q_G3_max is tightened to 0.20 pu (20 Mvar)
    # Solve 3-bus with Bus 3 converted to PQ (P3 = 1.20 pu, Q3 = 0.20 pu)
    assert nr_res["Q_sol"][2] > 0.20, f"Expected Q3_sol > 0.20 pu so cap activates, got {nr_res['Q_sol'][2]}"
    d = np.array([0.0, 0.0, 0.0])
    Vm = np.array([spec["V1_mag"], 1.00, spec["V3_mag"]])
    for _ in range(15):
        V = Vm * np.exp(1j * d)
        P, Q = calc_bus_powers(Y, V)
        mis = np.array([spec["P2_sch"] - P[1], spec["P3_sch"] - P[2], spec["Q2_sch"] - Q[1], 0.20 - Q[2]])
        if np.max(np.abs(mis)) < 1e-12:
            break
        J4 = np.zeros((4, 4))
        eps = 1e-7
        for col in range(4):
            dp, vp = d.copy(), Vm.copy()
            dm, vm = d.copy(), Vm.copy()
            if col == 0:
                dp[1] += eps; dm[1] -= eps
            elif col == 1:
                dp[2] += eps; dm[2] -= eps
            elif col == 2:
                vp[1] += eps; vm[1] -= eps
            else:
                vp[2] += eps; vm[2] -= eps
            Pp, Qp = calc_bus_powers(Y, vp * np.exp(1j * dp))
            Pm, Qm = calc_bus_powers(Y, vm * np.exp(1j * dm))
            J4[:, col] = np.array([Pp[1]-Pm[1], Pp[2]-Pm[2], Qp[1]-Qm[1], Qp[2]-Qm[2]]) / (2*eps)
        dx = np.linalg.solve(J4, mis)
        d[1] += dx[0]; d[2] += dx[1]; Vm[1] += dx[2]; Vm[2] += dx[3]
    assert Vm[2] < spec["V3_mag"], "Expected |V3| to drop when Q_G3 is capped!"
    print(
        f"  Latihan 1.4 (Q3_max=0.20 pu -> PQ): |V2|={Vm[1]:.5f} pu (d2={math.degrees(d[1]):+.3f} deg), "
        f"|V3|={Vm[2]:.5f} pu (d3={math.degrees(d[2]):+.3f} deg) [dropped from {spec['V3_mag']:.5f} pu!]"
    )

    # Latihan 1.5: N-1 contingency (Line 1-2 outage) solved via DC Power Flow on 3-bus system
    # Remaining lines: 1-3 (x=0.12) and 2-3 (x=0.10) -> radial path 1 - 3 - 2!
    # P_23 = -180 MW => P_32 = +180 MW, P_13 = 180 - 120 = 60 MW
    B_n1 = np.array([
        [1.0/0.10, -1.0/0.10],
        [-1.0/0.10, 1.0/0.12 + 1.0/0.10],
    ])
    d_n1 = np.linalg.solve(B_n1, np.array([-1.80, 1.20]))
    p13_n1 = (0.0 - d_n1[1]) / 0.12 * 100.0
    p32_n1 = (d_n1[1] - d_n1[0]) / 0.10 * 100.0
    assert abs(p13_n1 - 60.0) < 1e-10 and abs(p32_n1 - 180.0) < 1e-10
    print(
        f"  Latihan 1.5 (N-1 Line 1-2 outage DC PF): d2={d_n1[0]:+.4f} rad ({math.degrees(d_n1[0]):+.2f} deg), "
        f"d3={d_n1[1]:+.4f} rad ({math.degrees(d_n1[1]):+.2f} deg), P13={p13_n1:.1f} MW, P32={p32_n1:.1f} MW"
    )
    return {"Y22_new": Y22_new, "Y23_new": Y23_new, "Pmax": Pmax, "P12": P12, "Q12": Q12}


def main():
    # Symbolic SymPy verification of polar power flow Jacobian derivatives
    Vi, Vk, Yik, tik, di, dk = sp.symbols("Vi Vk Yik tik di dk", real=True, positive=True)
    Pi_term = Vi * Vk * Yik * sp.cos(tik + dk - di)
    Qi_term = -Vi * Vk * Yik * sp.sin(tik + dk - di)
    assert sp.simplify(sp.diff(Pi_term, di) - Vi * Vk * Yik * sp.sin(tik + dk - di)) == 0
    assert sp.simplify(sp.diff(Pi_term, dk) + Vi * Vk * Yik * sp.sin(tik + dk - di)) == 0
    assert sp.simplify(sp.diff(Qi_term, di) - Vi * Vk * Yik * sp.cos(tik + dk - di)) == 0
    assert sp.simplify(sp.diff(Qi_term, dk) + Vi * Vk * Yik * sp.cos(tik + dk - di)) == 0
    print("SymPy symbolic polar Jacobian derivatives: VERIFIED [OK]")

    verify_example_1_1_4bus_ybus_zbus()
    verify_example_1_2_two_bus_physics()
    verify_example_1_3_ste07_2bus()
    spec = build_3bus_system()
    gs_res = verify_3bus_gauss_seidel(spec)
    nr_res = verify_3bus_newton_raphson(spec)
    fd_res = verify_3bus_fdpf_and_dcpf(spec, nr_res)
    verify_exercises(spec, nr_res)

    # Print exact coordinates for pgfplots convergence chart (iterations 0..12)
    print("\n=== PGFPLOTS CONVERGENCE CURVE DATA (max |Delta S| in pu) ===")
    print("  GS (iter 0..15): " + " ".join(f"({k},{mm:.3e})" for k, _, mm, _ in gs_res["history"][:16]))
    print("  NR (iter 0..4):  " + " ".join(f"({k},{mm:.3e})" for k, _, _, _, mm in nr_res["history"][:5]))
    print("  FD (iter 0..10): " + " ".join(f"({k},{mm:.3e})" for k, _, _, mm in fd_res["fd_hist"][:11]))

    # Cross-check GS vs NR final solution
    assert np.allclose(gs_res["V_final"], nr_res["V_sol"], atol=1e-4), "GS final voltage diverges from NR!"
    print("\nALL EL3017 MODUL-01 COMPUTATIONAL VERIFICATIONS PASSED 100%!")


if __name__ == "__main__":
    main()
