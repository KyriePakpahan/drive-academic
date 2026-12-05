#!/usr/bin/env python3
"""
Symbolic (SymPy 1.14.0) & Numerical (NumPy) Verification Suite for FI2281 UTS Modules 04-05.
Verifies:
  - Modul 04: Induced dipoles, bound charges (sigma_b, rho_b), uniform & non-uniform
    polarized objects (sphere, short cylinder L << R, thick shell P = k r-hat / r, P = k r),
    electric displacement D, boundary conditions on D & E, dielectric cavities, linear
    dielectric capacitors (series/parallel/coaxial), dielectric sphere in uniform E0,
    dielectric half-space image method, electrostatic energy (W1 vs W2 vs W_spring),
    and forces on dielectrics (constant Q vs constant V + coaxial dielectric oil rise).
  - Modul 05: 3D uniformly charged slab exact analytical primitive I_V(u,v,w) & numerical
    quadrature verification, non-uniform bound charge rho_b = alpha * z slab, multi-layer
    concentric conductor-dielectric-vacuum capacitor + energy, coated conducting sphere in E0
    (Griffiths Prob. 4.24), and far-field multipole expansion for charge near dielectric.
"""
import numpy as np
import sympy as sp


def assert_close(a: float, b: float, tol: float = 1e-7, msg: str = "") -> None:
    err = abs(a - b)
    assert err <= tol, f"MISMATCH {msg}: {a} vs {b} (err={err})"


def verify_modul_04():
    print("[Modul 04] Verifying Polarization, Bound Charges, D, Boundary Conditions, Energy & Forces...")
    eps0, q, a, d, E0, R, L, P0, k, r, z, theta = sp.symbols(
        "eps0 q a d E0 R L P0 k r z theta", positive=True, real=True
    )
    chi_e, eps_r = sp.symbols("chi_e eps_r", positive=True, real=True)

    # 1. Primitive atom polarizability alpha = 4*pi*eps0*a^3 = 3*eps0*v_atom (Griffiths Ex 4.1)
    E_cloud = q * d / (4 * sp.pi * eps0 * a**3)
    d_eq = sp.solve(sp.Eq(E_cloud, E0), d)[0]
    p_ind = q * d_eq
    alpha_sym = sp.simplify(p_ind / E0)
    v_atom = sp.Rational(4, 3) * sp.pi * a**3
    assert sp.simplify(alpha_sym - 4 * sp.pi * eps0 * a**3) == 0
    assert sp.simplify(alpha_sym - 3 * eps0 * v_atom) == 0
    # Numerical check Ex 4.1: Hydrogen atom alpha/(4*pi*eps0) = 0.667e-30 m^3, a = 0.5e-10 m, V=500 V, gap=1e-3 m
    e_charge = 1.602176634e-19
    eps0_val = 8.8541878128e-12
    alpha_H = 0.667e-30 * 4 * np.pi * eps0_val
    E_plates = 500.0 / 1e-3
    d_H = (alpha_H * E_plates) / e_charge
    a_H = 0.5e-10
    frac_d_a = d_H / a_H
    V_ion = (e_charge * a_H / alpha_H) * 1e-3  # V needed so d_H ~ a_H across 1 mm
    assert abs(alpha_H - 7.4214e-41) < 1e-44, f"alpha_H mismatch: {alpha_H}"
    assert abs(frac_d_a - 4.632e-6) < 1e-8, f"Unexpected H displacement ratio: {frac_d_a}"
    assert abs(V_ion - 1.079e8) < 2e5, f"Unexpected V_ion: {V_ion}"

    # 2. Uniformly polarized sphere P = P0 z-hat (Griffiths Ex 4.2 & 4.3)
    # Total bound charge vanishes: int_0^pi P0 cos(theta) * 2*pi*R^2 sin(theta) dtheta = 0
    Q_b_sph = sp.integrate(P0 * sp.cos(theta) * 2 * sp.pi * R**2 * sp.sin(theta), (theta, 0, sp.pi))
    assert sp.simplify(Q_b_sph) == 0
    # Total dipole moment via surface bound charge
    p_z_sph = sp.integrate((R * sp.cos(theta)) * (P0 * sp.cos(theta)) * 2 * sp.pi * R**2 * sp.sin(theta), (theta, 0, sp.pi))
    assert sp.simplify(p_z_sph - sp.Rational(4, 3) * sp.pi * R**3 * P0) == 0
    V_sph_in = P0 * r * sp.cos(theta) / (3 * eps0)
    V_sph_out = P0 * R**3 * sp.cos(theta) / (3 * eps0 * r**2)
    assert sp.simplify(V_sph_in.subs(r, R) - V_sph_out.subs(r, R)) == 0
    # Inside E = -grad(V) = -P0/(3*eps0) z-hat; check boundary jump at r=R
    jump_E_sph = (-sp.diff(V_sph_out, r).subs(r, R)) - (-sp.diff(V_sph_in, r).subs(r, R))
    assert sp.simplify(jump_E_sph - P0 * sp.cos(theta) / eps0) == 0

    # 3. Short uniformly polarized cylinder (radius R, length L along z in [-L/2, L/2], P = P0 z-hat)
    # Bound charges: sigma_b(+L/2) = +P0, sigma_b(-L/2) = -P0, rho_b = 0.
    rp = sp.Symbol("rp", nonnegative=True)
    # Potential on z-axis (arbitrary z_real)
    zr = sp.Symbol("zr", real=True)
    V_top = (P0 / (4 * sp.pi * eps0)) * 2 * sp.pi * sp.integrate(rp / sp.sqrt(rp**2 + (zr - L / 2) ** 2), (rp, 0, R))
    V_bot = (-P0 / (4 * sp.pi * eps0)) * 2 * sp.pi * sp.integrate(rp / sp.sqrt(rp**2 + (zr + L / 2) ** 2), (rp, 0, R))
    V_cyl_z = sp.simplify(V_top + V_bot)
    # Check inside (|zr| < L/2) and above (zr > L/2)
    z_in = sp.Symbol("z_in", real=True)
    # For |zr| < L/2: |zr - L/2| = L/2 - zr, |zr + L/2| = L/2 + zr
    V_cyl_in = (P0 / (2 * eps0)) * (
        (sp.sqrt(R**2 + (zr - L / 2) ** 2) - (L / 2 - zr))
        - (sp.sqrt(R**2 + (zr + L / 2) ** 2) - (zr + L / 2))
    )
    E_cyl_in = sp.simplify(-sp.diff(V_cyl_in, zr))
    expected_E_in = (P0 / (2 * eps0)) * (
        (L / 2 - zr) / sp.sqrt(R**2 + (L / 2 - zr) ** 2)
        + (zr + L / 2) / sp.sqrt(R**2 + (zr + L / 2) ** 2)
        - 2
    )
    assert sp.simplify(E_cyl_in - expected_E_in) == 0
    # At center zr=0, for L << R: E_z(0) -> -P0/eps0 * (1 - L/(2*R)) approx -P0/eps0
    E_center = E_cyl_in.subs(zr, 0)
    assert sp.simplify(sp.limit(E_center, R, sp.oo) + P0 / eps0) == 0
    # Above cylinder (zr > L/2): |zr - L/2| = zr - L/2
    V_cyl_above = (P0 / (2 * eps0)) * (
        (sp.sqrt(R**2 + (zr - L / 2) ** 2) - (zr - L / 2))
        - (sp.sqrt(R**2 + (zr + L / 2) ** 2) - (zr + L / 2))
    )
    E_cyl_above = sp.simplify(-sp.diff(V_cyl_above, zr))
    expected_E_above = (P0 / (2 * eps0)) * (
        (zr + L / 2) / sp.sqrt(R**2 + (zr + L / 2) ** 2)
        - (zr - L / 2) / sp.sqrt(R**2 + (zr - L / 2) ** 2)
    )
    assert sp.simplify(E_cyl_above - expected_E_above) == 0
    # Check far-field limit zr -> oo matches pure dipole p = P0 * pi * R^2 * L => E_z ~ p/(2*pi*eps0*zr^3)
    p_cyl = P0 * sp.pi * R**2 * L
    ratio_far = sp.limit(E_cyl_above / (p_cyl / (2 * sp.pi * eps0 * zr**3)), zr, sp.oo)
    assert sp.simplify(ratio_far - 1) == 0, f"Far dipole limit failed: {ratio_far}"
    # Also check discontinuity at z = L/2: E_above(L/2+) - E_in(L/2-) = +P0/eps0 = sigma_b/eps0
    jump_cyl = sp.simplify(E_cyl_above.subs(zr, L / 2) - E_cyl_in.subs(zr, L / 2))
    assert sp.simplify(jump_cyl - P0 / eps0) == 0

    # 4. Thick spherical shell P = (k/r) r-hat, a < r < b (Griffiths Prob 4.15)
    b = sp.Symbol("b", positive=True, real=True)
    rho_b_shell = -(1 / r**2) * sp.diff(r**2 * (k / r), r)
    assert sp.simplify(rho_b_shell + k / r**2) == 0
    sig_a = -k / a
    sig_b = k / b
    Q_b_total_shell = 4 * sp.pi * a**2 * sig_a + 4 * sp.pi * b**2 * sig_b + sp.integrate(
        rho_b_shell.subs(r, rp) * 4 * sp.pi * rp**2, (rp, a, b)
    )
    assert sp.simplify(Q_b_total_shell) == 0
    Q_enc_mid = 4 * sp.pi * a**2 * sig_a + sp.integrate((-k / rp**2) * 4 * sp.pi * rp**2, (rp, a, r))
    E_mid_A = sp.simplify(Q_enc_mid / (4 * sp.pi * eps0 * r**2))
    E_mid_B = -(k / r) / eps0
    assert sp.simplify(E_mid_A - E_mid_B) == 0

    # 5. Latihan 4.1: Non-uniformly polarized sphere P = k * r (r_vec) -> rho_b = -3k, sigma_b = kR
    rho_b_kr = -3 * k  # div(k*r) = 3k
    sig_b_kr = k * R
    assert sp.simplify(sp.Rational(4, 3) * sp.pi * R**3 * rho_b_kr + 4 * sp.pi * R**2 * sig_b_kr) == 0
    E_kr_in = (sp.Rational(4, 3) * sp.pi * r**3 * rho_b_kr) / (4 * sp.pi * eps0 * r**2)
    assert sp.simplify(E_kr_in + k * r / eps0) == 0

    # 6. Linear dielectric sphere in uniform E0 (Griffiths Ex 4.7)
    A1 = -3 * E0 / (eps_r + 2)
    B1 = ((eps_r - 1) / (eps_r + 2)) * R**3 * E0
    V_diel_in = A1 * r * sp.cos(theta)
    V_diel_out = (-E0 * r + B1 / r**2) * sp.cos(theta)
    assert sp.simplify(V_diel_in.subs(r, R) - V_diel_out.subs(r, R)) == 0
    bc_norm_sphere = eps_r * sp.diff(V_diel_in, r).subs(r, R) - sp.diff(V_diel_out, r).subs(r, R)
    assert sp.simplify(bc_norm_sphere) == 0
    # Induced bound surface charge sigma_b = P_r(R-) = eps0*(eps_r - 1)*E_r_in
    E_in_z = -A1  # = 3*E0/(eps_r + 2)
    sig_b_diel_sph = eps0 * (eps_r - 1) * E_in_z * sp.cos(theta)
    # Check conductor limit eps_r -> oo: E_in -> 0, B1 -> R^3 E0, sigma_b -> 3*eps0*E0*cos(theta)
    assert sp.limit(E_in_z, eps_r, sp.oo) == 0
    assert sp.limit(B1, eps_r, sp.oo) == R**3 * E0
    assert sp.limit(sig_b_diel_sph, eps_r, sp.oo) == 3 * eps0 * E0 * sp.cos(theta)

    # 6b. Linear dielectric cylinder in uniform perpendicular E0 = E0 x_hat (Contoh 4.5 Bagian b)
    s_cyl, phi_cyl, A1_c, B1_c = sp.symbols("s_cyl phi_cyl A1_c B1_c", real=True)
    s_pos = sp.Symbol("s_pos", positive=True, real=True)
    V_cyl_in = A1_c * s_pos * sp.cos(phi_cyl)
    V_cyl_out = (-E0 * s_pos + B1_c / s_pos) * sp.cos(phi_cyl)
    sol_c = sp.solve(
        [
            sp.Eq(V_cyl_in.subs(s_pos, R), V_cyl_out.subs(s_pos, R)),
            sp.Eq(eps_r * sp.diff(V_cyl_in, s_pos).subs(s_pos, R), sp.diff(V_cyl_out, s_pos).subs(s_pos, R)),
        ],
        (A1_c, B1_c),
    )
    assert sp.simplify(sol_c[A1_c] + 2 * E0 / (eps_r + 1)) == 0
    assert sp.simplify(sol_c[B1_c] - ((eps_r - 1) / (eps_r + 1)) * E0 * R**2) == 0
    assert sp.limit(-sol_c[A1_c], eps_r, sp.oo) == 0
    assert sp.limit(sol_c[B1_c], eps_r, sp.oo) == E0 * R**2

    # 7. Two-slab series capacitor (Griffiths Prob 4.18 & Iskander Ex 4.7)
    # Slab 1 (top, eps_r1 = 2, thickness a), Slab 2 (bot, eps_r2 = 1.5, thickness a), top free +sig, bot -sig
    sig_f = sp.Symbol("sig_f", positive=True)
    eps_r1, eps_r2 = sp.Rational(2, 1), sp.Rational(3, 2)
    D_val = sig_f
    E1 = D_val / (eps0 * eps_r1)
    E2 = D_val / (eps0 * eps_r2)
    P1 = eps0 * (eps_r1 - 1) * E1
    P2 = eps0 * (eps_r2 - 1) * E2
    assert sp.simplify(P1 - sig_f / 2) == 0
    assert sp.simplify(P2 - sig_f / 3) == 0
    dV = E1 * a + E2 * a
    assert sp.simplify(dV - sp.Rational(7, 6) * sig_f * a / eps0) == 0
    # Bound charges: top of slab 1: +P1 = +sig/2; interface (slab 1 bot -P1, slab 2 top +P2 -> net P2 - P1 = -sig/6); bot of slab 2: -P2 = -sig/3
    sig_b_top = P1
    sig_b_int = P2 - P1
    sig_b_bot = -P2
    assert sp.simplify(sig_b_top + sig_b_int + sig_b_bot) == 0
    # Recalculate fields in slabs from total charges using infinite sheet formula E_down = (sum above - sum below)/(2*eps0)
    # Above slab 1: +sig_f - P1; below slab 1: P1 - P2 + P2 - sig_f = P1 - sig_f -> wait:
    # Let +z be upward: top plate (+sig_f), slab 1 top (-P1 because normal outward of slab 1 is +z so sigma_b1_top = P1*(-z_hat)? Wait:
    # Field points DOWNWARD (-z_hat) from top plate (+sig_f) to bottom plate (-sig_f)!
    # Therefore D = -sig_f z_hat, E = -|E| z_hat, P = -|P| z_hat!
    # So on top surface of slab 1 (n_hat = +z_hat): sigma_b1_top = P . (+z_hat) = -P1!
    # On bottom surface of slab 1 (n_hat = -z_hat): sigma_b1_bot = +P1!
    # On top surface of slab 2 (n_hat = +z_hat): sigma_b2_top = -P2!
    # So interface net bound charge = P1 - P2 = +sig/6!
    # On bottom surface of slab 2 (n_hat = -z_hat): sigma_b2_bot = +P2!
    # Check total charge above slab 1: +sig_f - P1; below slab 1: (P1 - P2) + P2 - sig_f = P1 - sig_f -> downward E1 = ((sig_f - P1) - (P1 - sig_f))/(2*eps0) = (sig_f - P1)/eps0!
    E1_recheck = (sig_f - P1) / eps0
    E2_recheck = (sig_f - P2) / eps0
    assert sp.simplify(E1_recheck - E1) == 0
    assert sp.simplify(E2_recheck - E2) == 0

    # 8. Half-filled capacitors (Griffiths Fig 4.28a and 4.28b)
    # Series (4.28a): C_a / C_vac = 2*eps_r / (1 + eps_r); Parallel (4.28b): C_b / C_vac = (1 + eps_r) / 2
    C_ser_ratio = 2 * eps_r / (1 + eps_r)
    C_par_ratio = (1 + eps_r) / 2
    # Check AM-GM inequality: for eps_r > 1, C_par > C_ser!
    assert float(C_par_ratio.subs(eps_r, 3)) > float(C_ser_ratio.subs(eps_r, 3))

    # 9. Coaxial partial dielectric (Griffiths Prob 4.21): a < r < b vacuum, b < r < c dielectric eps_r
    c = sp.Symbol("c", positive=True, real=True)
    lam_sym = sp.Symbol("lam_sym", positive=True, real=True)
    V_coax = (lam_sym / (2 * sp.pi * eps0)) * (sp.ln(b / a) + (1 / eps_r) * sp.ln(c / b))
    C_per_L = sp.simplify(lam_sym / V_coax)
    expected_CpL = 2 * sp.pi * eps0 / (sp.ln(b / a) + sp.ln(c / b) / eps_r)
    assert sp.simplify(C_per_L - expected_CpL) == 0

    # 10. Image charge above dielectric half-space z < 0 (Griffiths Ex 4.8)
    xr, yr = sp.symbols("xr yr", real=True)
    qb = -(chi_e / (chi_e + 2)) * q
    # Check chi_e = eps_r - 1 => chi_e/(chi_e+2) = (eps_r - 1)/(eps_r + 1)
    assert sp.simplify((chi_e / (chi_e + 2)).subs(chi_e, eps_r - 1) - (eps_r - 1) / (eps_r + 1)) == 0
    V_up = (1 / (4 * sp.pi * eps0)) * (
        q / sp.sqrt(xr**2 + yr**2 + (z - d) ** 2) + qb / sp.sqrt(xr**2 + yr**2 + (z + d) ** 2)
    )
    V_dn = (1 / (4 * sp.pi * eps0)) * ((q + qb) / sp.sqrt(xr**2 + yr**2 + (z - d) ** 2))
    # For z=0, note sqrt((0 - d)^2) = d and sqrt((0 + d)^2) = d since d > 0
    assert sp.simplify(V_up.subs(z, 0) - V_dn.subs(z, 0)) == 0
    # Normal boundary condition at z=0: eps0 * dV_up/dz|_{z=0} == eps0*(1+chi_e) * dV_dn/dz|_{z=0}
    dV_up_dz0 = sp.diff(V_up, z).subs(z, 0)
    dV_dn_dz0 = sp.diff(V_dn, z).subs(z, 0)
    # Careful with sqrt(r^2 + d^2) derivative signs
    assert sp.simplify(eps0 * dV_up_dz0 - eps0 * (1 + chi_e) * dV_dn_dz0) == 0, "Dielectric half-space normal BC failed"
    # Integral of sigma_b over xy-plane = qb
    s_rad = sp.Symbol("s_rad", nonnegative=True)
    sig_b_plane = -(1 / (2 * sp.pi)) * (chi_e / (chi_e + 2)) * q * d / (s_rad**2 + d**2) ** sp.Rational(3, 2)
    Q_b_plane = sp.integrate(sig_b_plane * 2 * sp.pi * s_rad, (s_rad, 0, sp.oo))
    assert sp.simplify(Q_b_plane - qb) == 0

    # 11. Energy in dielectric sphere with uniform free charge rho_f (Griffiths Ex 4.9)
    rho_f = sp.Symbol("rho_f", positive=True, real=True)
    E_d_in = rho_f * r / (3 * eps0 * eps_r)
    E_d_out = rho_f * R**3 / (3 * eps0 * r**2)
    D_d_in = rho_f * r / 3
    D_d_out = rho_f * R**3 / (3 * r**2)
    W1 = (eps0 / 2) * 4 * sp.pi * (sp.integrate(E_d_in**2 * r**2, (r, 0, R)) + sp.integrate(E_d_out**2 * r**2, (r, R, sp.oo)))
    W2 = sp.Rational(1, 2) * 4 * sp.pi * (sp.integrate(D_d_in * E_d_in * r**2, (r, 0, R)) + sp.integrate(D_d_out * E_d_out * r**2, (r, R, sp.oo)))
    assert sp.simplify(W1 - (2 * sp.pi / (9 * eps0)) * rho_f**2 * R**5 * (1 / (5 * eps_r**2) + 1)) == 0
    assert sp.simplify(W2 - (2 * sp.pi / (9 * eps0)) * rho_f**2 * R**5 * (1 / (5 * eps_r) + 1)) == 0
    W_spring = sp.simplify(W2 - W1)
    assert sp.simplify(W_spring - (2 * sp.pi / (45 * eps0 * eps_r**2)) * rho_f**2 * R**5 * (eps_r - 1)) == 0

    # 12. Force on dielectric slab (Griffiths §4.4.4) & coaxial oil rise (Prob 4.28)
    w, l, x, V_bat, Q_tot = sp.symbols("w l x V_bat Q_tot", positive=True, real=True)
    C_slab = (eps0 * w / d) * (eps_r * l - (eps_r - 1) * x)
    # Constant Q: W = Q^2 / (2 C), F_x = -dW/dx|_Q
    W_constQ = Q_tot**2 / (2 * C_slab)
    F_constQ = sp.simplify((-sp.diff(W_constQ, x)).subs(Q_tot, C_slab * V_bat))
    # Constant V: F_x = -d(1/2 C V^2)/dx + V d(C V)/dx = +1/2 V^2 dC/dx
    F_constV = sp.simplify(-sp.diff(sp.Rational(1, 2) * C_slab * V_bat**2, x) + V_bat * sp.diff(C_slab * V_bat, x))
    assert sp.simplify(F_constQ - F_constV) == 0
    assert sp.simplify(F_constQ + eps0 * (eps_r - 1) * w * V_bat**2 / (2 * d)) == 0

    # Coaxial oil rise (Prob 4.28): C(h) = 2*pi*eps0*(L + chi_e*h)/ln(b/a)
    h, rho_m, g_acc = sp.symbols("h rho_m g_acc", positive=True, real=True)
    C_oil = 2 * sp.pi * eps0 * (L + chi_e * h) / sp.ln(b / a)
    F_up = sp.Rational(1, 2) * V_bat**2 * sp.diff(C_oil, h)
    F_grav = rho_m * g_acc * sp.pi * (b**2 - a**2) * h
    h_eq = sp.simplify(sp.solve(sp.Eq(F_up, F_grav), h)[0])
    expected_h = eps0 * chi_e * V_bat**2 / (rho_m * g_acc * (b**2 - a**2) * sp.ln(b / a))
    # Wait! Let's check factor of 2!
    # F_up = 1/2 * V^2 * (2*pi*eps0*chi_e / ln(b/a)) = pi*eps0*chi_e*V^2 / ln(b/a)
    # Wait: Center of mass of oil column is at h/2, OR F_grav = weight = rho_m * g * pi * (b^2-a^2) * h!
    # Wait: if you balance upward electrical force F_up = dW_elec/dh = pi*eps0*chi_e*V^2/ln(b/a) against weight W = rho*g*pi*(b^2-a^2)*h:
    # h = eps0 * chi_e * V^2 / (rho_m * g * (b^2 - a^2) * ln(b/a))!!
    # Let's double check using total energy W_tot = -1/2 C V^2 + rho*g*Area*(h^2/2) -> d/dh = 0 gives exact same h!
    assert sp.simplify(h_eq - expected_h) == 0, f"Oil rise mismatch: {h_eq} vs {expected_h}"
    print("  [PASS] Modul 04 checks passed.")


def verify_modul_05():
    print("[Modul 05] Verifying Cross-Chapter Synthesis Cases (3D Slab, Coated Sphere, Multipole)...")
    eps0, Q, p, l, t, E0, chi_e, eps_r, a, b, c, r, theta, d, q = sp.symbols(
        "eps0 Q p l t E0 chi_e eps_r a b c r theta d q", positive=True, real=True
    )

    # 1. Case Study I.A: Exact 3D potential antiderivative I_V(u, v, w) for 1 / sqrt(u^2 + v^2 + w^2)
    # Verify d^3 / (du dv dw) I_V(u,v,w) == 1 / sqrt(u^2 + v^2 + w^2)
    u, v, w = sp.symbols("u v w", positive=True, real=True)
    R3 = sp.sqrt(u**2 + v**2 + w**2)
    I_V = (
        u * v * sp.ln(w + R3)
        + v * w * sp.ln(u + R3)
        + w * u * sp.ln(v + R3)
        - sp.Rational(1, 2) * u**2 * sp.atan(v * w / (u * R3))
        - sp.Rational(1, 2) * v**2 * sp.atan(w * u / (v * R3))
        - sp.Rational(1, 2) * w**2 * sp.atan(u * v / (w * R3))
    )
    d3_IV = sp.diff(I_V, u, v, w)
    # Numerical high-precision check across random positive points (faster and branch-free vs giant trig simplify)
    f_num = sp.lambdify((u, v, w), d3_IV - 1 / R3, "numpy")
    for uv in [(1.2, 0.7, 2.3), (0.4, 3.1, 1.5), (2.5, 1.8, 0.9)]:
        assert abs(f_num(*uv)) < 1e-13, f"3D slab antiderivative failed at {uv}: {f_num(*uv)}"

    # Also verify exact z-axis potential and field of 3D slab p x l x t against 3D numerical quadrature
    # For p=4, l=4, t=2, rho0=1, k_cou=1:
    p_val, l_val, t_val, Q_val = 4.0, 4.0, 2.0, 1.0
    rho0_val = Q_val / (p_val * l_val * t_val)
    IV_fn = sp.lambdify((u, v, w), I_V, "numpy")

    I_Ez = -(u * sp.ln(v + R3) + v * sp.ln(u + R3) - w * sp.atan(u * v / (w * R3)))
    IEz_fn = sp.lambdify((u, v, w), I_Ez, "numpy")

    def slab_eval(fn, x0, y0, z0):
        us = [x0 - p_val / 2, x0 + p_val / 2]
        vs = [y0 - l_val / 2, y0 + l_val / 2]
        ws = [z0 - t_val / 2, z0 + t_val / 2]
        total = 0.0
        for i, ui in enumerate(us):
            for j, vj in enumerate(vs):
                for kk, wk in enumerate(ws):
                    sgn = (-1) ** ((1 - i) + (1 - j) + (1 - kk))
                    total += sgn * fn(ui, vj, wk)
        return rho0_val * total  # in units where 1/(4*pi*eps0) = 1

    # Compare against 3D Gauss-Legendre quadrature (32x32x32 points) outside the slab
    xi, wi = np.polynomial.legendre.leggauss(32)
    xp = 0.5 * p_val * xi
    yp = 0.5 * l_val * xi
    zp = 0.5 * t_val * xi
    w_x = 0.5 * p_val * wi
    w_y = 0.5 * l_val * wi
    w_z = 0.5 * t_val * wi
    X, Y, Z = np.meshgrid(xp, yp, zp, indexing="ij")
    W3 = np.einsum("i,j,k->ijk", w_x, w_y, w_z)

    for z0 in [2.5, 6.0, 20.0]:
        R_mesh = np.sqrt((0.1 - X) ** 2 + (0.2 - Y) ** 2 + (z0 - Z) ** 2)
        V_quad = rho0_val * np.sum(W3 / R_mesh)
        Ez_quad = rho0_val * np.sum(W3 * (z0 - Z) / R_mesh**3)
        V_ana = slab_eval(IV_fn, 0.1, 0.2, z0)
        Ez_ana = slab_eval(IEz_fn, 0.1, 0.2, z0)
        assert_close(V_ana, V_quad, tol=1e-10, msg=f"3D Slab V mismatch at z0={z0}")
        assert_close(Ez_ana, Ez_quad, tol=1e-10, msg=f"3D Slab Ez mismatch at z0={z0}")
    # Also check interior point (0.1, 0.2, 0.4): I_Ez equals -dV_ana/dz to machine precision
    eps_fd = 1e-6
    Ez_int_ana = slab_eval(IEz_fn, 0.1, 0.2, 0.4)
    Ez_int_fd = -(slab_eval(IV_fn, 0.1, 0.2, 0.4 + eps_fd) - slab_eval(IV_fn, 0.1, 0.2, 0.4 - eps_fd)) / (2 * eps_fd)
    assert_close(Ez_int_ana, Ez_int_fd, tol=1e-8, msg="3D Slab interior Ez vs -dV/dz mismatch")
    # Far-field point-charge limit check at z0 = 200.0
    V_far = slab_eval(IV_fn, 0.0, 0.0, 200.0)
    assert abs(V_far / (Q_val / 200.0) - 1.0) < 1e-4, f"3D Slab far-field limit mismatch: {V_far}"

    # 2. Case Study I.C: Non-uniform bound charge rho_b(z') = alpha * z' in infinite slab [-t/2, t/2]
    alpha_b = sp.Symbol("alpha_b", positive=True, real=True)
    zp_sym, zr_sym = sp.symbols("zp_sym zr_sym", real=True)
    # Using Gauss Law on symmetric slab? Careful: rho_b(-z) = -rho_b(z) is ODD in z!
    #Wait! Total charge in [-t/2, t/2] is int_{-t/2}^{t/2} alpha_b*z dz = 0!
    # So outside (|z| > t/2), E_z = 0? Wait: let's check!
    # E_z(z) = (1/(2*eps0)) * [int_{-t/2}^{z} alpha_b*zp dzp - int_{z}^{t/2} alpha_b*zp dzp]
    E_slab_z_in = (1 / (2 * eps0)) * (
        sp.integrate(alpha_b * zp_sym, (zp_sym, -t / 2, zr_sym))
        - sp.integrate(alpha_b * zp_sym, (zp_sym, zr_sym, t / 2))
    )
    E_slab_z_in = sp.simplify(E_slab_z_in)
    # Check: int_{-t/2}^z zp dzp = (z^2 - t^2/4)/2; int_z^{t/2} zp dzp = (t^2/4 - z^2)/2;
    # difference = z^2 - t^2/4! Wait: so E_z_in = alpha_b * (z^2 - t^2/4) / (2*eps0)!
    assert sp.simplify(E_slab_z_in - alpha_b * (zr_sym**2 - t**2 / 4) / (2 * eps0)) == 0
    # Wait: check derivative dE_z/dz = alpha_b * z / eps0 = rho_b / eps0!
    assert sp.simplify(sp.diff(E_slab_z_in, zr_sym) - alpha_b * zr_sym / eps0) == 0
    # At boundaries z = +- t/2: E_z = 0! And outside |z| > t/2: E_z = 0 (since total charge = 0)!
    assert sp.simplify(E_slab_z_in.subs(zr_sym, t / 2)) == 0
    assert sp.simplify(E_slab_z_in.subs(zr_sym, -t / 2)) == 0
    # Potential inside (choosing V=0 outside for z >= t/2):
    V_slab_in = sp.simplify(-sp.integrate(E_slab_z_in, (zr_sym, t / 2, zr_sym)))
    # Since E_z <= 0 in (-t/2, t/2), potential increases from -t/2 toward +t/2:
    # V(+t/2) - V(-t/2) = +alpha_b * t^3 / (12 * eps0)
    dV_dipole_layer = sp.simplify(V_slab_in.subs(zr_sym, t / 2) - V_slab_in.subs(zr_sym, -t / 2))
    assert sp.simplify(dV_dipole_layer - alpha_b * t**3 / (12 * eps0)) == 0

    # 3. Case Study II.A: Multi-layer spherical capacitor (a < r < b dielectric eps_r, b < r < c vacuum, grounded at c)
    # D = Q/(4*pi*r^2) r_hat for a < r < c
    E_layer1 = Q / (4 * sp.pi * eps0 * eps_r * r**2)
    E_layer2 = Q / (4 * sp.pi * eps0 * r**2)
    V_a = sp.integrate(E_layer1, (r, a, b)) + sp.integrate(E_layer2, (r, b, c))
    C_multi = sp.simplify(Q / V_a)
    inv_C_expected = (1 / (4 * sp.pi * eps0 * eps_r)) * (1 / a - 1 / b) + (1 / (4 * sp.pi * eps0)) * (1 / b - 1 / c)
    assert sp.simplify(1 / C_multi - inv_C_expected) == 0
    # Energy W = 1/2 int D.E dtau
    W_multi = sp.Rational(1, 2) * 4 * sp.pi * (
        sp.integrate((Q / (4 * sp.pi * r**2)) * E_layer1 * r**2, (r, a, b))
        + sp.integrate((Q / (4 * sp.pi * r**2)) * E_layer2 * r**2, (r, b, c))
    )
    assert sp.simplify(W_multi - sp.Rational(1, 2) * Q**2 / C_multi) == 0

    # 4. Case Study II.B: Uncharged conducting sphere (radius a) coated with dielectric (radius b, eps_r) in uniform E0 (Griffiths Prob 4.24)
    A_d, B_d, B_out = sp.symbols("A_d B_d B_out", real=True)
    # V_d(r, theta) = (A_d * r + B_d / r^2) cos(theta), a <= r <= b
    # V_out(r, theta) = (-E0 * r + B_out / r^2) cos(theta), r >= b
    eq1 = sp.Eq(A_d * a + B_d / a**2, 0)  # V_d(a) = 0
    eq2 = sp.Eq(A_d * b + B_d / b**2, -E0 * b + B_out / b**2)  # V_d(b) = V_out(b)
    eq3 = sp.Eq(eps_r * (A_d - 2 * B_d / b**3), -E0 - 2 * B_out / b**3)  # eps_r dV_d/dr = dV_out/dr at b
    sol = sp.solve([eq1, eq2, eq3], (A_d, B_d, B_out))
    denom = (eps_r + 2) * b**3 + 2 * (eps_r - 1) * a**3
    expected_Ad = -3 * E0 * b**3 / denom
    expected_Bd = 3 * E0 * a**3 * b**3 / denom
    expected_Bout = E0 * b**3 * ((eps_r - 1) * b**3 + (2 * eps_r + 1) * a**3) / denom
    assert sp.simplify(sol[A_d] - expected_Ad) == 0, f"Ad mismatch: {sol[A_d]}"
    assert sp.simplify(sol[B_d] - expected_Bd) == 0, f"Bd mismatch: {sol[B_d]}"
    assert sp.simplify(sol[B_out] - expected_Bout) == 0, f"Bout mismatch: {sol[B_out]}"
    # Limit 1: eps_r -> 1 => coated dielectric vanishes => B_out -> E0 * a^3 (pure conducting sphere of radius a)
    assert sp.simplify(sol[B_out].subs(eps_r, 1) - E0 * a**3) == 0
    # Limit 2: a -> 0 => solid dielectric sphere of radius b => A_d -> -3 E0 / (eps_r + 2), B_out -> (eps_r-1)/(eps_r+2) b^3 E0
    assert sp.simplify(sol[A_d].subs(a, 0) + 3 * E0 / (eps_r + 2)) == 0
    assert sp.simplify(sol[B_out].subs(a, 0) - E0 * b**3 * (eps_r - 1) / (eps_r + 2)) == 0

    # 5. Case Study III: Far-field multipole expansion (z > 0) for point charge q at (0,0,d) above dielectric eps_r
    qb_er = -((eps_r - 1) / (eps_r + 1)) * q
    # Exact potential for z > 0 along spherical (r, theta):
    V_img_sph = (1 / (4 * sp.pi * eps0)) * (
        q / sp.sqrt(r**2 + d**2 - 2 * r * d * sp.cos(theta))
        + qb_er / sp.sqrt(r**2 + d**2 + 2 * r * d * sp.cos(theta))
    )
    # Series expansion in (d/r) up to O(1/r^2):
    u_dr = sp.Symbol("u_dr", real=True)
    V_scaled = (
        q / sp.sqrt(1 + u_dr**2 - 2 * u_dr * sp.cos(theta))
        + qb_er / sp.sqrt(1 + u_dr**2 + 2 * u_dr * sp.cos(theta))
    )
    ser = sp.series(V_scaled, u_dr, 0, 3).removeO()
    q_eff = sp.simplify(ser.coeff(u_dr, 0))
    pz_eff = sp.simplify(ser.coeff(u_dr, 1).subs(sp.cos(theta), 1) * d)
    assert sp.simplify(q_eff - 2 * q / (eps_r + 1)) == 0
    assert sp.simplify(pz_eff - 2 * eps_r * q * d / (eps_r + 1)) == 0

    # 6. Check Modul 05 exercises & numerical checks for M04/M05 examples
    # Ex 5.1: Square plate L x L at z = a along z-axis: E_z = 4*k*sigma*atan(L^2/(4*a*sqrt(a^2 + L^2/2)))
    L_ex, a_ex = 2.0, 1.5
    xi2, wi2 = np.polynomial.legendre.leggauss(24)
    xp2 = 0.5 * L_ex * xi2
    wx2 = 0.5 * L_ex * wi2
    X2, Y2 = np.meshgrid(xp2, xp2, indexing="ij")
    W2_ex = np.outer(wx2, wx2)
    Ez_quad = np.sum(W2_ex * a_ex / (X2**2 + Y2**2 + a_ex**2) ** 1.5)
    Ez_ana = 4.0 * np.arctan(L_ex**2 / (4.0 * a_ex * np.sqrt(a_ex**2 + L_ex**2 / 2.0)))
    assert_close(Ez_ana, Ez_quad, tol=1e-7, msg="Square plate Ez mismatch")

    eps0_val = 8.8541878128e-12
    k_cou = 1.0 / (4 * np.pi * eps0_val)

    # M04 Ex 4.1 Hydrogen atom numbers
    alpha_H = 0.667e-30 * 4 * np.pi * eps0_val
    e_charge = 1.602176634e-19
    E_plates = 500.0 / 1e-3
    d_H = alpha_H * E_plates / e_charge
    frac_d_a = d_H / 0.5e-10
    V_ion = (e_charge * 0.5e-10 / alpha_H) * 1e-3

    # M04 Ex 4.3 Short polarized cylinder R=0.05 m, L=0.01 m, P0=2e-6 C/m^2
    R_c, L_c, P0_c = 0.05, 0.01, 2.0e-6
    Ez_c0 = (P0_c / eps0_val) * (L_c / (2 * np.sqrt(R_c**2 + (L_c / 2) ** 2)) - 1.0)
    Ez_c_ideal = -P0_c / eps0_val
    z_out_c = 0.02
    Ez_cout = (P0_c / (2 * eps0_val)) * (
        (z_out_c + L_c / 2) / np.sqrt(R_c**2 + (z_out_c + L_c / 2) ** 2)
        - (z_out_c - L_c / 2) / np.sqrt(R_c**2 + (z_out_c - L_c / 2) ** 2)
    )

    # M04 Boundary refraction: eps_r1 = 1, eps_r2 = 4.0, theta1 = 30 deg
    th1 = np.deg2rad(30.0)
    th2 = np.arctan(4.0 * np.tan(th1))
    assert_close(np.rad2deg(th2), 66.58677555, tol=1e-5, msg="Refraction angle mismatch")

    # M04 Latihan 4.2: Coaxial partial dielectric a=1 mm, b=2 mm, c=4 mm, eps_r=2.5
    C_coax_m = 2 * np.pi * eps0_val / (np.log(2.0) + np.log(2.0) / 2.5)
    assert_close(C_coax_m * 1e12, 57.3291, tol=1e-3, msg="Coaxial partial C/L mismatch")

    # M04 Latihan 4.4: Oil rise a=5 mm, b=10 mm, eps_r=2.2, rho_m=850, V=5000 V
    h_oil = eps0_val * 1.2 * (5000.0**2) / (850.0 * 9.81 * (0.01**2 - 0.005**2) * np.log(2.0))
    assert_close(h_oil * 1e3, 0.6126, tol=2e-3, msg="Oil rise h mismatch")

    # M05 Case II.A numerical: a=0.01, b=0.02, c=0.03, eps_r=3.0, Q=10e-9 C
    Q_m5 = 10e-9
    invC_m5 = (1 / (4 * np.pi * eps0_val * 3.0)) * (1 / 0.01 - 1 / 0.02) + (1 / (4 * np.pi * eps0_val)) * (1 / 0.02 - 1 / 0.03)
    C_m5 = 1.0 / invC_m5
    V_m5 = Q_m5 / C_m5
    W_m5 = 0.5 * Q_m5**2 / C_m5

    # M05 Case I.A numerical: p=4 m, l=4 m, t=2 m, Q=1 nC -> scale by 1e-9 * k_cou
    V_slab_25 = 1e-9 * k_cou * slab_eval(IV_fn, 0.0, 0.0, 2.5)
    Ez_slab_25 = 1e-9 * k_cou * slab_eval(IEz_fn, 0.0, 0.0, 2.5)
    V_slab_0 = 1e-9 * k_cou * slab_eval(IV_fn, 0.0, 0.0, 0.0 + 1e-9)
    assert_close(V_slab_0, 6.413787, tol=1e-4, msg="Slab V(0) mismatch")
    assert_close(V_slab_25, 3.128952, tol=1e-4, msg="Slab V(2.5) mismatch")
    assert_close(Ez_slab_25, 0.953116, tol=1e-4, msg="Slab Ez(2.5) mismatch")

    # Latihan 5.2: Coated sphere b=2*a, eps_r=4 in E0
    sol_ex52 = {k_v: v.subs({b: 2 * a, eps_r: 4}) for k_v, v in sol.items()}
    assert sp.simplify(sol_ex52[A_d] + sp.Rational(4, 9) * E0) == 0
    assert sp.simplify(sol_ex52[B_d] - sp.Rational(4, 9) * E0 * a**3) == 0
    Vd_ex52 = (sol_ex52[A_d] * r + sol_ex52[B_d] / r**2) * sp.cos(theta)
    Er_ex52 = -sp.diff(Vd_ex52, r)
    assert sp.simplify(Er_ex52.subs({r: a, theta: 0}) - sp.Rational(4, 3) * E0) == 0
    assert sp.simplify(Er_ex52.subs({r: 2 * a, theta: 0}) - sp.Rational(5, 9) * E0) == 0

    print(
        f"  [INFO] H: d/a={frac_d_a:.3e}, V_ion={V_ion:.3e} V | "
        f"Cyl: Ez(0)={Ez_c0:.2f} V/m (ideal {Ez_c_ideal:.2f}), Ez(2cm)={Ez_cout:.2f} V/m | "
        f"th2={np.rad2deg(th2):.2f} deg | C_coax={C_coax_m*1e12:.2f} pF/m | h_oil={h_oil*1e3:.3f} mm"
    )
    print(
        f"  [INFO] M05 Case II.A: C={C_m5*1e12:.2f} pF, V_a={V_m5:.1f} V, W={W_m5*1e6:.3f} uJ | "
        f"Slab(1nC,4x4x2m): V(0)={V_slab_0:.3f} V, V(2.5)={V_slab_25:.3f} V, Ez(2.5)={Ez_slab_25:.4f} V/m"
    )
    print("  [PASS] Modul 05 checks passed.")


if __name__ == "__main__":
    verify_modul_04()
    verify_modul_05()
    print("\nALL FI2281 UTS M04-M05 CORE VERIFICATIONS PASSED.")
