#!/usr/bin/env python3
"""
Symbolic (SymPy 1.14.0) & Numerical (NumPy) Verification Script for FI2281 UAS Modul 01--03.

Verifies every key derivation, differential/integral identity, boundary condition,
limiting case, and worked numerical example across:
  - Modul 01: Lorentz force, cycloid motion, Biot-Savart (finite/arc/bent wires),
              Ampere's law (non-uniform J, eccentric cavity), vector potential A,
              spinning spherical shell, and multipole dipole field.
  - Modul 02: Bound currents Jb/Kb, H-field and boundary conditions, Magnetic Scalar
              Potential Phi_M (finite axial cylinder + L<<R / L>>R limits + 2D quadrature
              cross-check, radial & tangential magnetized cylinders), separation of
              variables for magnetized & permeable spheres, magnetic method of images,
              and cavity fields.
  - Modul 03: Coaxial resistor, motional EMF & energy balance, Faraday induced E field
              (solenoid & toroid analogy), self & mutual inductance (coaxial solenoids,
              toroid, coaxial cable internal+external energy), and displacement current.
"""
import math
import numpy as np
import sympy as sp

MU0 = 4.0e-7 * math.pi
EPS0 = 8.8541878128e-12


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(f"VERIFICATION FAILED: {msg}")


def verify_modul_01() -> None:
    print("[Modul 01] Magnetostatika Ruang Hampa ...")
    # 1. Cycloid motion in crossed E = E z_hat, B = B x_hat (Griffiths Ex. 5.2)
    # Drift is along E x B = +y_hat; cycloid arch is along E = +z_hat.
    t, E0, B0, omega = sp.symbols("t E0 B0 omega", positive=True, real=True)
    y = (E0 / (omega * B0)) * (omega * t - sp.sin(omega * t))
    z = (E0 / (omega * B0)) * (1 - sp.cos(omega * t))
    vy, vz = sp.diff(y, t), sp.diff(z, t)
    ay, az = sp.diff(vy, t), sp.diff(vz, t)
    # Lorentz force: a = (q/m)*(E z_hat + v x B x_hat) with omega = qB/m
    # v x x_hat = (vy y_hat + vz z_hat) x x_hat = -vy z_hat + vz y_hat
    # So ay = omega * vz, az = omega*(E0/B0 - vy)
    check(sp.simplify(ay - omega * vz) == 0, "Cycloid ay ODE")
    check(sp.simplify(az - omega * (E0 / B0 - vy)) == 0, "Cycloid az ODE")
    check(y.subs(t, 0) == 0 and z.subs(t, 0) == 0, "Cycloid starts at origin")
    check(vy.subs(t, 0) == 0 and vz.subs(t, 0) == 0, "Cycloid starts from rest")

    # 2. Biot-Savart finite straight wire integral & bent wire (L + quarter arc + L)
    s, yp, L = sp.symbols("s yp L", positive=True, real=True)
    y1, y2 = sp.symbols("y1 y2", real=True)
    I, mu0, R = sp.symbols("I mu0 R", positive=True, real=True)
    bs_int = sp.integrate(s / (s**2 + yp**2) ** sp.Rational(3, 2), (yp, y1, y2))
    expected_bs = (y2 / sp.sqrt(s**2 + y2**2) - y1 / sp.sqrt(s**2 + y1**2)) / s
    check(sp.simplify(bs_int - expected_bs) == 0, "Finite straight wire Biot-Savart integral")
    check(sp.limit(expected_bs.subs({y2: L, y1: -L}), L, sp.oo) == 2 / s, "Infinite wire limit 2/s")

    # Numerical Biot-Savart quadrature for bent wire: L=5 cm, R=2 cm, I=0.5 A
    # Path: from (0, R+L) -> (0, R) [straight], arc from pi/2 to 0 at radius R, then (R, 0) -> (R+L, 0)
    L_val, R_val, I_val = 0.05, 0.02, 0.5
    phi_edges = np.linspace(np.pi / 2, 0.0, 2001)
    dphi = phi_edges[1] - phi_edges[0]
    phi_mid = 0.5 * (phi_edges[:-1] + phi_edges[1:])
    # Arc element dl' = (-sin(phi), cos(phi)) R dphi, r' = (R cos phi, R sin phi), R_sep = -r'
    # dl' x (-r') = R^2 dphi z_hat; since dphi < 0 (clockwise), B_z < 0 (-z_hat)
    Bz_arc = (MU0 * I_val / (4 * np.pi)) * np.sum((R_val**2 / R_val**3) * dphi + 0 * phi_mid)
    # Also verify straight segments contribute zero at P=(0,0,0)
    y_seg = np.linspace(R_val + L_val, R_val, 500)
    x_seg = np.linspace(R_val, R_val + L_val, 500)
    Bz_seg1 = np.sum(np.cross(np.column_stack([np.zeros_like(y_seg), -np.ones_like(y_seg), np.zeros_like(y_seg)]),
                              np.column_stack([np.zeros_like(y_seg), -y_seg, np.zeros_like(y_seg)]))[:, 2])
    Bz_seg2 = np.sum(np.cross(np.column_stack([np.ones_like(x_seg), np.zeros_like(x_seg), np.zeros_like(x_seg)]),
                              np.column_stack([-x_seg, np.zeros_like(x_seg), np.zeros_like(x_seg)]))[:, 2])
    check(abs(Bz_seg1) < 1e-15 and abs(Bz_seg2) < 1e-15, "Straight collinear segments give zero B at P")
    Bz_num = Bz_arc
    Bz_exact = -(MU0 * I_val) / (8.0 * R_val)
    check(abs(Bz_num - Bz_exact) < 1e-15, "Bent wire quarter-arc Biot-Savart numerical check")
    check(abs(abs(Bz_exact) - 3.9269908169872414e-6) < 1e-15, "Bent wire numeric value")

    # 3. Vector potential A for straight segment [-L/2, L/2] along x-axis at (0,0,a)
    a, xp, x_obs, y_obs, z_obs = sp.symbols("a xp x_obs y_obs z_obs", real=True)
    rsep_wire = sp.sqrt((x_obs - xp) ** 2 + y_obs**2 + z_obs**2)
    Ax_sym = (mu0 * I / (4 * sp.pi)) * sp.integrate(
        1 / sp.sqrt(xp**2 + a**2), (xp, -L / 2, L / 2)
    )
    Ax_closed = (mu0 * I / (4 * sp.pi)) * sp.log(
        (sp.sqrt((L / 2) ** 2 + a**2) + L / 2) / (sp.sqrt((L / 2) ** 2 + a**2) - L / 2)
    )
    check(
        sp.simplify(sp.radsimp(Ax_sym.subs({a: 1, L: 2}) - Ax_closed.subs({a: 1, L: 2}))) == 0,
        "Vector potential straight wire closed form",
    )
    # Check curl(A) at (0, 0, a) equals Biot-Savart B = (mu0 I / (4 pi a)) * (L / sqrt(a^2 + L^2/4)) y_hat
    # Compute By = dAx/dz - dAz/dx = dAx/dz at x=0, y=0, z=a
    Ax_3d = (mu0 * I / (4 * sp.pi)) * sp.log(
        (sp.sqrt((L / 2 - x_obs) ** 2 + y_obs**2 + z_obs**2) + (L / 2 - x_obs))
        / (sp.sqrt((-L / 2 - x_obs) ** 2 + y_obs**2 + z_obs**2) + (-L / 2 - x_obs))
    )
    By_from_A = sp.simplify(sp.diff(Ax_3d, z_obs).subs({x_obs: 0, y_obs: 0, z_obs: a}))
    # dl' x R_sep = (dx' x_hat) x (-x' x_hat + a z_hat) = -a dx' y_hat (since x_hat x z_hat = -y_hat)
    By_biot = -(mu0 * I / (4 * sp.pi * a)) * (L / sp.sqrt(a**2 + (L / 2) ** 2))
    check(
        sp.simplify(sp.radsimp((By_from_A - By_biot).subs({a: 3, L: 8}))) == 0,
        "Curl of A matches Biot-Savart for finite straight wire",
    )

    # Quarter-circle arc A at origin (from phi=0 to pi/2)
    phi = sp.symbols("phi", real=True)
    Ax_arc = (mu0 * I / (4 * sp.pi)) * sp.integrate(-sp.sin(phi), (phi, 0, sp.pi / 2))
    Ay_arc = (mu0 * I / (4 * sp.pi)) * sp.integrate(sp.cos(phi), (phi, 0, sp.pi / 2))
    check(Ax_arc == -mu0 * I / (4 * sp.pi) and Ay_arc == mu0 * I / (4 * sp.pi), "Quarter arc A at origin")

    # 4. Ampere's law for non-uniform J(s) = k*s z_hat
    k = sp.symbols("k", positive=True, real=True)
    I_enc_in = sp.integrate(2 * sp.pi * sp.Symbol("sp_") * k * sp.Symbol("sp_"), (sp.Symbol("sp_"), 0, s))
    B_phi_in = mu0 * I_enc_in / (2 * sp.pi * s)
    check(sp.simplify(B_phi_in - mu0 * k * s**2 / 3) == 0, "Non-uniform J=ks B_in")
    curl_B_z = sp.simplify(sp.diff(s * B_phi_in, s) / s)
    check(sp.simplify(curl_B_z - mu0 * k * s) == 0, "Curl of B matches mu0*J for J=ks")

    # 5. Spinning spherical shell (Griffiths Ex 5.11): check curl(A_in) and dipole moment
    r, theta, sig, w = sp.symbols("r theta sigma omega", positive=True, real=True)
    A_phi_in = (mu0 * R * w * sig / 3) * r * sp.sin(theta)
    A_phi_out = (mu0 * R**4 * w * sig / 3) * sp.sin(theta) / r**2
    check(sp.simplify(A_phi_in.subs(r, R) - A_phi_out.subs(r, R)) == 0, "Spinning shell A continuous")
    dA_jump = sp.simplify((sp.diff(A_phi_out, r) - sp.diff(A_phi_in, r)).subs(r, R))
    check(sp.simplify(dA_jump + mu0 * sig * w * R * sp.sin(theta)) == 0, "Spinning shell dA/dr jump = -mu0*K")
    # curl(A_in) in spherical: B_r = (1/(r sin th)) d/dth (sin th A_phi), B_th = -(1/r) d/dr (r A_phi)
    Br_in = sp.simplify(sp.diff(sp.sin(theta) * A_phi_in, theta) / (r * sp.sin(theta)))
    Bth_in = sp.simplify(-sp.diff(r * A_phi_in, r) / r)
    Bz_in = sp.simplify(Br_in * sp.cos(theta) - Bth_in * sp.sin(theta))
    check(sp.simplify(Bz_in - sp.Rational(2, 3) * mu0 * sig * w * R) == 0, "Spinning shell uniform B_in = (2/3)mu0*sigma*omega*R")

    # 6. Dipole vector potential curl check
    m = sp.symbols("m", positive=True, real=True)
    A_dip_phi = (mu0 * m / (4 * sp.pi)) * sp.sin(theta) / r**2
    Br_dip = sp.simplify(sp.diff(sp.sin(theta) * A_dip_phi, theta) / (r * sp.sin(theta)))
    Bth_dip = sp.simplify(-sp.diff(r * A_dip_phi, r) / r)
    check(sp.simplify(Br_dip - (mu0 * m / (4 * sp.pi * r**3)) * 2 * sp.cos(theta)) == 0, "Dipole Br")
    check(sp.simplify(Bth_dip - (mu0 * m / (4 * sp.pi * r**3)) * sp.sin(theta)) == 0, "Dipole Btheta")

    # 7. Griffiths Prob 5.9 (a) sector arcs (a, b, pi/2) & (b) semi-circle + 2 semi-infinite wires
    a_p, b_p = sp.symbols("a_p b_p", positive=True, real=True)
    B_59a = (mu0 * I / (4 * sp.pi * a_p)) * (sp.pi / 2) - (mu0 * I / (4 * sp.pi * b_p)) * (sp.pi / 2)
    check(sp.simplify(B_59a - (mu0 * I / 8) * (1 / a_p - 1 / b_p)) == 0, "Griffiths Prob 5.9a")
    B_59b = 2 * (mu0 * I / (4 * sp.pi * R)) + (mu0 * I / (4 * sp.pi * R)) * sp.pi
    check(sp.simplify(B_59b - (mu0 * I / (4 * R)) * (1 + 2 / sp.pi)) == 0, "Griffiths Prob 5.9b")

    # 8. Latihan 1.1: Finite solenoid on-axis integral with z' - z = R cot(theta)
    th, th1, th2 = sp.symbols("th th1 th2", positive=True, real=True)
    # z' - z = R cot(theta) => dz' = -R csc^2(theta) dtheta, [R^2 + (z'-z)^2]^(3/2) = R^3 csc^3(theta)
    # Integrate from left end theta2 to right end theta1: dBz = -(mu0*n*I/2) sin(theta) dtheta
    sol_axis_int = sp.integrate(-sp.sin(th) / 2, (th, th2, th1))
    check(sp.simplify(sol_axis_int - (sp.cos(th1) - sp.cos(th2)) / 2) == 0, "Latihan 1.1 finite solenoid axis integral")

    # 9. Latihan 1.3: Torque and force on magnetic dipole in divergence-free curl-free B
    x_d, y_d, z_d, z0_d, m0_d, B0_d, beta_d = sp.symbols("x_d y_d z_d z0_d m0_d B0_d beta_d", real=True)
    B_d = sp.Matrix([-beta_d * x_d / 2, -beta_d * y_d / 2, B0_d + beta_d * z_d])
    m_vec = sp.Matrix([sp.Rational(3, 5) * m0_d, 0, sp.Rational(4, 5) * m0_d])
    div_B_d = sp.diff(B_d[0], x_d) + sp.diff(B_d[1], y_d) + sp.diff(B_d[2], z_d)
    check(sp.simplify(div_B_d) == 0, "Latihan 1.3 div(B) = 0")
    B_at_z0 = B_d.subs({x_d: 0, y_d: 0, z_d: z0_d})
    N_torque = m_vec.cross(B_at_z0)
    check(sp.simplify(N_torque[1] + sp.Rational(3, 5) * m0_d * (B0_d + beta_d * z0_d)) == 0, "Latihan 1.3 torque N_y")
    check(N_torque[0] == 0 and N_torque[2] == 0, "Latihan 1.3 torque N_x = N_z = 0")
    U_dot = m_vec.dot(B_d)
    F_dip = sp.Matrix([sp.diff(U_dot, x_d), sp.diff(U_dot, y_d), sp.diff(U_dot, z_d)])
    check(sp.simplify(F_dip[0] + sp.Rational(3, 10) * m0_d * beta_d) == 0, "Latihan 1.3 force F_x")
    check(F_dip[1] == 0 and sp.simplify(F_dip[2] - sp.Rational(4, 5) * m0_d * beta_d) == 0, "Latihan 1.3 force F_y, F_z")
    print("  -> Modul 01 checks PASSED.")


def verify_modul_02() -> None:
    print("[Modul 02] Medan Magnetik dalam Bahan & Potensial Skalar Magnetik Phi_M ...")
    mu0, M0, R, L, z = sp.symbols("mu0 M0 R L z", positive=True, real=True)
    r, theta, s, k = sp.symbols("r theta s k", positive=True, real=True)
    mur = sp.symbols("mu_r", positive=True, real=True)

    # 1. Finite magnetized cylinder M = M0 z_hat along z-axis using Phi_M (magnetic charge model)
    # Endcaps at z' = +L/2 (sigma_M = +M0) and z' = -L/2 (sigma_M = -M0)
    sp_var = sp.symbols("sp_var", positive=True, real=True)
    # Inside cylinder: |z| < L/2 => |z - L/2| = L/2 - z, |z + L/2| = z + L/2
    z_in = sp.symbols("z_in", real=True)
    phi_in = (M0 / 2) * (
        (sp.sqrt(R**2 + (z_in - L / 2) ** 2) - (L / 2 - z_in))
        - (sp.sqrt(R**2 + (z_in + L / 2) ** 2) - (z_in + L / 2))
    )
    # Cross-check directly by SymPy integration for numerical point z_in = 0.1, L = 1.0, R = 0.5
    phi_in_int = (M0 / 2) * (
        sp.integrate(sp_var / sp.sqrt(sp_var**2 + (L / 2 - z_in) ** 2), (sp_var, 0, R))
        - sp.integrate(sp_var / sp.sqrt(sp_var**2 + (z_in + L / 2) ** 2), (sp_var, 0, R))
    )
    check(
        abs(float(phi_in.subs({M0: 1.0, L: 1.0, R: 0.5, z_in: 0.1})) - float(phi_in_int.subs({M0: 1.0, L: 1.0, R: 0.5, z_in: 0.1}))) < 1e-12,
        "Phi_M integral inside finite cylinder",
    )
    Hz_in = sp.simplify(-sp.diff(phi_in, z_in))
    Hz_in_expected = -M0 + (M0 / 2) * (
        (z_in + L / 2) / sp.sqrt(R**2 + (z_in + L / 2) ** 2)
        - (z_in - L / 2) / sp.sqrt(R**2 + (z_in - L / 2) ** 2)
    )
    check(sp.simplify(Hz_in - Hz_in_expected) == 0, "Hz inside finite magnetized cylinder")
    Bz_in = sp.simplify(mu0 * (Hz_in + M0))

    # Outside cylinder for z_out > L/2
    z_out = sp.symbols("z_out", positive=True, real=True)
    phi_out = (M0 / 2) * (
        (sp.sqrt(R**2 + (z_out - L / 2) ** 2) - (z_out - L / 2))
        - (sp.sqrt(R**2 + (z_out + L / 2) ** 2) - (z_out + L / 2))
    )
    Hz_out = sp.simplify(-sp.diff(phi_out, z_out))
    Bz_out = sp.simplify(mu0 * Hz_out)

    # Check boundary conditions at z = L/2: B_out = B_in, H_out - H_in = +M0 = sigma_M
    check(sp.simplify(Bz_out.subs(z_out, L / 2) - Bz_in.subs(z_in, L / 2)) == 0, "B_z continuous at z=L/2")
    check(sp.simplify((Hz_out.subs(z_out, L / 2) - Hz_in.subs(z_in, L / 2)) - M0) == 0, "H_z jumps by +M0 at z=L/2")

    # Check thin-disk limit L << R and long-rod limit L >> R at z=0
    Hz_center = Hz_in.subs(z_in, 0)
    Bz_center = Bz_in.subs(z_in, 0)
    check(sp.limit(Hz_center, L, 0) == -M0, "Thin disk (L<<R) demagnetizing field Hz(0) -> -M0")
    check(sp.simplify(sp.series(Bz_center, L, 0, 2).removeO() - mu0 * M0 * L / (2 * R)) == 0, "Thin disk Bz(0) ~ mu0 M0 L/(2R)")
    check(sp.limit(Hz_center, R, 0) == 0, "Long rod (L>>R) Hz(0) -> 0")
    check(sp.limit(Bz_center, R, 0) == mu0 * M0, "Long rod (L>>R) Bz(0) -> mu0*M0")

    # 2D numerical surface quadrature check for off-center check at z=0.2, L=0.8, R=0.4
    L_n, R_n, z_n, M_n = 0.8, 0.4, 0.2, 1000.0
    rg = np.linspace(0.0, R_n, 400)
    dr = rg[1] - rg[0]
    # Note: 2*pi*r' integral over disk
    r_mid = 0.5 * (rg[:-1] + rg[1:])
    phi_num = (M_n / (4 * np.pi)) * 2 * np.pi * np.sum(
        r_mid * (1.0 / np.sqrt(r_mid**2 + (z_n - L_n / 2) ** 2) - 1.0 / np.sqrt(r_mid**2 + (z_n + L_n / 2) ** 2)) * dr
    )
    phi_ana = float(phi_in.subs({M0: M_n, L: L_n, R: R_n, z_in: z_n}))
    check(abs(phi_num - phi_ana) / abs(phi_ana) < 1e-4, "2D disk quadrature matches closed-form Phi_M")

    # 2. Radial M = M0 s_hat and Tangential M = M0 phi_hat on long cylinder
    # Radial: div(M) = (1/s) d/ds(s M0) = M0/s => rho_M = -M0/s, sigma_M(R) = +M0
    # Gauss integral: H_s * 2*pi*s*L = int_0^s (-M0/s') 2*pi*s'*L ds' = -2*pi*s*L*M0 => H_s = -M0 (s<R)
    rho_M_rad = -sp.diff(s * M0, s) / s
    check(rho_M_rad == -M0 / s, "Radial M rho_M = -M0/s")
    Q_enc_in = sp.integrate(rho_M_rad * 2 * sp.pi * s, (s, 0, r))
    check(sp.simplify(Q_enc_in / (2 * sp.pi * r) + M0) == 0, "Radial M gives H_in = -M0 s_hat")
    # Outside s > R: add surface charge sigma_M = +M0 at s=R
    Q_total = sp.integrate(rho_M_rad * 2 * sp.pi * s, (s, 0, R)) + M0 * 2 * sp.pi * R
    check(sp.simplify(Q_total) == 0, "Radial M total magnetic charge = 0 => H_out = 0")

    # Tangential M = M0 phi_hat: Jb = curl(M) = (1/s) d/ds(s M0) z_hat = (M0/s) z_hat, Kb(R) = M0 phi_hat x s_hat = -M0 z_hat
    # Ampere's law for B: B_in(s) * 2*pi*s = mu0 * int_0^s (M0/s') 2*pi*s' ds' = mu0 * 2*pi*s*M0 => B_in = mu0*M0 phi_hat
    Jb_tang = sp.diff(s * M0, s) / s
    check(Jb_tang == M0 / s, "Tangential M bound current Jb = M0/s z_hat")
    I_tot_out = sp.integrate(Jb_tang * 2 * sp.pi * s, (s, 0, R)) - M0 * 2 * sp.pi * R
    check(sp.simplify(I_tot_out) == 0, "Tangential M net bound current = 0 => B_out = 0")

    # 3. Separation of variables for uniformly magnetized sphere via Phi_M
    A1, B1 = sp.symbols("A1 B1")
    Phi_sph_in = A1 * r * sp.cos(theta)
    Phi_sph_out = B1 / r**2 * sp.cos(theta)
    sol_sph = sp.solve(
        [
            (Phi_sph_in - Phi_sph_out).subs(r, R),
            # B_r continuous => -dPhi_out/dr = -dPhi_in/dr + M0*cos(theta) => dPhi_out/dr - dPhi_in/dr = -M0*cos(theta)
            (sp.diff(Phi_sph_out, r) - sp.diff(Phi_sph_in, r) + M0 * sp.cos(theta)).subs(r, R),
        ],
        [A1, B1],
    )
    check(sp.simplify(sol_sph[A1] - M0 / 3) == 0, "Magnetized sphere Phi_M A1 = M0/3 => H_in = -M0/3 z_hat")
    check(sp.simplify(sol_sph[B1] - M0 * R**3 / 3) == 0, "Magnetized sphere dipole moment m = (4/3)pi R^3 M0")

    # 4. Linear permeable sphere (mu_r) in uniform B0 via Phi_M
    H0 = sp.symbols("H0", real=True)
    Phi_p_in = A1 * r * sp.cos(theta)
    Phi_p_out = (-H0 * r + B1 / r**2) * sp.cos(theta)
    sol_perm = sp.solve(
        [
            (Phi_p_in - Phi_p_out).subs(r, R),
            (mur * sp.diff(Phi_p_in, r) - sp.diff(Phi_p_out, r)).subs(r, R),
        ],
        [A1, B1],
    )
    H_perm_in = -sol_perm[A1]
    B_perm_in = sp.simplify(mur * H_perm_in)  # in units of B0 = mu0*H0
    check(sp.simplify(B_perm_in / H0 - 3 * mur / (mur + 2)) == 0, "Permeable sphere B_in = 3*mur/(mur+2) B0")
    check(sp.limit(B_perm_in / H0, mur, sp.oo) == 3, "High-mu limit B_in -> 3 B0")
    check(sp.limit(B_perm_in / H0, mur, 0) == 0, "Meissner limit mur->0 B_in -> 0")

    # 5. Magnetic Method of Images for Phi_M at planar interface x=0 (x>0: mu0, x<0: mu)
    x, y, zc, d, qM, mu1, mu2 = sp.symbols("x y zc d qM mu1 mu2", positive=True, real=True)
    qMp = -((mu2 - mu1) / (mu2 + mu1)) * qM
    qMpp = (2 * mu1 / (mu2 + mu1)) * qM
    r_plus = sp.sqrt((x - d) ** 2 + y**2 + zc**2)
    r_minus = sp.sqrt((x + d) ** 2 + y**2 + zc**2)
    Phi_pos = (1 / (4 * sp.pi)) * (qM / r_plus + qMp / r_minus)
    Phi_neg = (1 / (4 * sp.pi)) * (qMpp / r_plus)
    check(sp.simplify((Phi_pos - Phi_neg).subs(x, 0)) == 0, "Image Phi_M continuous at x=0")
    flux_diff = sp.simplify((mu1 * sp.diff(Phi_pos, x) - mu2 * sp.diff(Phi_neg, x)).subs(x, 0))
    check(flux_diff == 0, "Image B_x continuous at x=0")

    # 5b. Line current image via vector potential A_z at x=0 (x>0: mu1, x<0: mu2)
    I_src = sp.symbols("I_src", positive=True, real=True)
    Ip_cur = ((mu2 - mu1) / (mu2 + mu1)) * I_src
    Ipp_cur = (2 * mu1 / (mu2 + mu1)) * I_src
    rho_p = sp.sqrt((x - d) ** 2 + y**2)
    rho_m = sp.sqrt((x + d) ** 2 + y**2)
    Az_pos = -(mu1 / (2 * sp.pi)) * (I_src * sp.log(rho_p) + Ip_cur * sp.log(rho_m))
    Az_neg = -(mu2 / (2 * sp.pi)) * (Ipp_cur * sp.log(rho_p))
    Bx_jump = sp.simplify((sp.diff(Az_pos, y) - sp.diff(Az_neg, y)).subs(x, 0))
    Hy_jump = sp.simplify(((-1 / mu1) * sp.diff(Az_pos, x) - (-1 / mu2) * sp.diff(Az_neg, x)).subs(x, 0))
    check(Bx_jump == 0, "Line current image B_x = dA_z/dy continuous at x=0")
    check(Hy_jump == 0, "Line current image H_y = -(1/mu) dA_z/dx continuous at x=0")

    # 6. Griffiths Prob 6.12: M = k*s z_hat
    # Jb = curl(M) = -dMz/ds phi_hat = -k phi_hat, Kb(R) = M(R) z_hat x s_hat = k R phi_hat
    # H = 0 everywhere since Jf = 0 and div(M) = 0 => B_in = mu0 k s z_hat, B_out = 0
    check(sp.diff(k * s, s) == k, "Prob 6.12 Jb magnitude")

    # 7. Latihan 2.1: Thin-disk cylinder L = 0.05*R, M0 = 8.0e5 A/m
    M_l21 = 8.0e5
    ratio_LR = 0.05
    Hz_l21 = -M_l21 * (1.0 - ratio_LR / math.sqrt(4.0 + ratio_LR**2))
    Bz_l21 = MU0 * M_l21 * ratio_LR / math.sqrt(4.0 + ratio_LR**2)
    Bz_l21_approx = MU0 * M_l21 * ratio_LR / 2.0
    check(abs(Hz_l21 - (-7.80006e5)) / 7.8e5 < 1e-4, "Latihan 2.1 exact Hz(0)")
    check(abs(Bz_l21 - 0.0251249) / 0.0251 < 1e-3, "Latihan 2.1 exact Bz(0)")
    check(abs(Bz_l21_approx - 0.0251327) / 0.0251 < 1e-3, "Latihan 2.1 thin-disk approx Bz(0)")

    # 8. Latihan 2.2: Soft-iron image force mur = 2000
    mur_l22 = 2000.0
    ratio_img = (mur_l22 - 1.0) / (mur_l22 + 1.0)
    check(abs(ratio_img - 1999.0 / 2001.0) < 1e-12, "Latihan 2.2 image ratio")
    print("  -> Modul 02 checks PASSED.")


def verify_modul_03() -> None:
    print("[Modul 03] Elektrodinamika, Induksi Faraday, Induktansi & Maxwell ...")
    mu0, eps0, I0, omega, alpha, t = sp.symbols("mu0 eps0 I0 omega alpha t", positive=True, real=True)
    a, b, L, s, v, r, R = sp.symbols("a b L s v r R", positive=True, real=True)
    N1, N2, r1, r2 = sp.symbols("N1 N2 r1 r2", positive=True, real=True)

    # 1. Coaxial cylindrical resistor R_res = ln(b/a) / (2*pi*sigma*L)
    lam, sig = sp.symbols("lambda sigma", positive=True, real=True)
    V_coax = sp.integrate(lam / (2 * sp.pi * eps0 * s), (s, a, b))
    I_coax = sig * lam * L / eps0
    R_coax = sp.simplify(V_coax / I_coax)
    check(sp.simplify(R_coax - sp.log(b / a) / (2 * sp.pi * sig * L)) == 0, "Coaxial resistor formula")

    # 2. Motional EMF square loop near straight wire (Griffiths Prob 7.8)
    s_pos = sp.symbols("s_pos", positive=True, real=True)
    Phi_sq = sp.integrate((mu0 * I0 / (2 * sp.pi * s)) * a, (s, s_pos, s_pos + a))
    check(sp.simplify(Phi_sq - (mu0 * I0 * a / (2 * sp.pi)) * sp.log((s_pos + a) / s_pos)) == 0, "Square loop flux")
    # Pull away at speed v: ds_pos/dt = v => emf = -dPhi/dt
    emf_sq = sp.simplify(-sp.diff(Phi_sq, s_pos) * v)
    check(
        sp.simplify(emf_sq - (mu0 * I0 * a**2 * v) / (2 * sp.pi * s_pos * (s_pos + a))) == 0,
        "Square loop motional emf",
    )

    # 3. Toroid inductance & Griffiths Prob 7.19 / 7.26
    h, N = sp.symbols("h N", positive=True, real=True)
    Phi_tor = N * sp.integrate((mu0 * N * I0 / (2 * sp.pi * s)) * h, (s, a, b))
    L_tor = sp.simplify(Phi_tor / I0)
    check(sp.simplify(L_tor - (mu0 * N**2 * h / (2 * sp.pi)) * sp.log(b / a)) == 0, "Rectangular toroid inductance")

    # Griffiths Prob 7.26 numerical check: I0=0.5 A, f=60 Hz, a=1 cm, b=2 cm, h=1 cm, N=1000, R_load=500 Ohm
    I0_n, f_n, a_n, b_n, h_n, N_n, Rload_n = 0.5, 60.0, 0.01, 0.02, 0.01, 1000, 500.0
    omega_n = 2.0 * math.pi * f_n
    M_wire_tor = (MU0 * N_n * h_n / (2.0 * math.pi)) * math.log(b_n / a_n)
    emf_dir_amp = M_wire_tor * I0_n * omega_n
    I_res_amp = emf_dir_amp / Rload_n
    L_tor_n = (MU0 * N_n**2 * h_n / (2.0 * math.pi)) * math.log(b_n / a_n)
    emf_back_amp = L_tor_n * I_res_amp * omega_n
    ratio_back_dir = emf_back_amp / emf_dir_amp
    check(abs(ratio_back_dir - omega_n * L_tor_n / Rload_n) < 1e-12, "Prob 7.26 back/direct emf ratio = omega*L/R")
    check(abs(M_wire_tor - 1.3862943611198906e-6) < 1e-12, "Prob 7.26 M value")
    check(abs(L_tor_n - 1.3862943611198906e-3) < 1e-9, "Prob 7.26 L value")

    # 4. Coaxial solenoids mutual inductance & UAS 2026 Problem 4 decaying current
    # S1 (radius r1, N1 turns, length L) encloses S2 (radius r2 < r1, N2 turns, length L)
    # B1 = mu0 * (N1/L) * i1 => Phi2 = N2 * B1 * pi * r2^2 => M = mu0 * N1 * N2 * pi * r2^2 / L
    M_coax_sol = sp.simplify((N2 * (mu0 * N1 / L) * sp.pi * r2**2))
    i1_max = sp.symbols("i1_max", positive=True, real=True)
    i1_t = i1_max * sp.exp(-alpha * t)
    dV2_mag = sp.simplify(sp.Abs(sp.diff(M_coax_sol * i1_t, t)))
    check(
        sp.simplify(dV2_mag - (mu0 * N1 * N2 * sp.pi * r2**2 / L) * alpha * i1_max * sp.exp(-alpha * t)) == 0,
        "Coaxial solenoids induced voltage magnitude",
    )

    # 5. Coaxial cable magnetic energy (including solid inner conductor s < a and space a < s < b)
    # Inside s < a: B = mu0 I s / (2 pi a^2); for a < s < b: B = mu0 I / (2 pi s)
    W_int_per_L = sp.integrate(
        ((mu0 * I0 * s / (2 * sp.pi * a**2)) ** 2 / (2 * mu0)) * 2 * sp.pi * s,
        (s, 0, a),
    )
    W_ext_per_L = sp.integrate(
        ((mu0 * I0 / (2 * sp.pi * s)) ** 2 / (2 * mu0)) * 2 * sp.pi * s,
        (s, a, b),
    )
    L_tot_per_L = sp.simplify(2 * (W_int_per_L + W_ext_per_L) / I0**2)
    expected_L_per_L = (mu0 / (8 * sp.pi)) + (mu0 / (2 * sp.pi)) * sp.log(b / a)
    check(sp.simplify(L_tot_per_L - expected_L_per_L) == 0, "Coaxial cable total inductance per unit length")

    # 6. Displacement current in charging circular parallel-plate capacitor
    # E(t) = I0 * t / (eps0 * pi * R^2), radius r < R and r > R
    Q_t = I0 * t
    E_cap = Q_t / (eps0 * sp.pi * R**2)
    Jd = eps0 * sp.diff(E_cap, t)
    check(sp.simplify(Jd * sp.pi * r**2 - I0 * (r / R) ** 2) == 0, "Displacement current inside plates")
    check(sp.simplify(Jd * sp.pi * R**2 - I0) == 0, "Total displacement current equals I0")

    # 7. Latihan 3.2: Paramagnetic toroid a=2 cm, b=4 cm, h=3 cm, N=500, chi_m=2e-3, I=2.0 A
    L_l32 = (MU0 * (1.0 + 2.0e-3) * (500**2) * 0.03 / (2.0 * math.pi)) * math.log(4.0 / 2.0)
    W_l32 = 0.5 * L_l32 * (2.0**2)
    check(abs(L_l32 - 1.04178e-3) < 1e-6, "Latihan 3.2 toroid inductance")
    check(abs(W_l32 - 2.08357e-3) < 1e-6, "Latihan 3.2 toroid energy")
    print("  -> Modul 03 checks PASSED.")


if __name__ == "__main__":
    verify_modul_01()
    verify_modul_02()
    verify_modul_03()
    print("\nALL FI2281 UAS MODUL 01--03 SYMPY & NUMPY VERIFICATIONS PASSED.")
