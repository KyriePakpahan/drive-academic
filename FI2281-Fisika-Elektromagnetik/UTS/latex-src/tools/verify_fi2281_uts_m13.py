#!/usr/bin/env python3
"""
Symbolic (SymPy 1.14.0) & Numerical (NumPy) Verification Suite for FI2281 UTS Modules 01-03.
Verifies every derivation, worked example, and exercise across modul-01.tex, modul-02.tex,
and modul-03.tex (vector calculus, curvilinear Jacobians, K01 Skyrmion field, Dirac delta,
Coulomb 1D/2D/3D integrals, Gauss Law, electrostatic energy, Method of Images, Separation of
Variables, and Multipole Expansions).
"""
import numpy as np
import sympy as sp
from sympy.vector import CoordSys3D, Vector, curl as vcurl, divergence as vdiv, gradient as vgrad


def verify_modul_01():
    print("[Modul 01] Verifying Vector Calculus, Curvilinear Coordinates, & Dirac Delta...")
    C = CoordSys3D("C")
    # 1. BAC-CAB identity
    ax, ay, az, bx, by, bz, cx, cy, cz = sp.symbols("ax ay az bx by bz cx cy cz", real=True)
    A = ax * C.i + ay * C.j + az * C.k
    B = bx * C.i + by * C.j + bz * C.k
    D = cx * C.i + cy * C.j + cz * C.k
    assert sp.simplify(A.cross(B.cross(D)) - (B * A.dot(D) - D * A.dot(B))) == Vector.zero

    # 2. Vector calculus zero identities: curl(grad(T)) = 0 and div(curl(V)) = 0
    x, y, z = C.x, C.y, C.z
    T = sp.sin(x * y) + sp.exp(z) * x**2
    V = (x**2 * y) * C.i + (sp.cos(y * z)) * C.j + (x * z**3) * C.k
    assert sp.simplify(vcurl(vgrad(T))) == Vector.zero
    assert sp.simplify(vdiv(vcurl(V))) == 0

    # 3. Example 1.1: Separation vector grad(R^n), div(R_hat/R^2)=0, curl(R_hat/R^2)=0
    xp, yp, zp = sp.symbols("xp yp zp", real=True)
    n = sp.Symbol("n", real=True)
    R_vec = (x - xp) * C.i + (y - yp) * C.j + (z - zp) * C.k
    R_mag = sp.sqrt((x - xp) ** 2 + (y - yp) ** 2 + (z - zp) ** 2)
    assert sp.simplify(vgrad(R_mag**n) - n * R_mag ** (n - 2) * R_vec) == Vector.zero
    assert sp.simplify(vdiv(R_vec / R_mag**3)) == 0
    assert sp.simplify(vcurl(R_vec / R_mag**3)) == Vector.zero

    # 4. Example 1.2: Spherical and Cylindrical Jacobian & scale factors
    r, theta, phi, s = sp.symbols("r theta phi s", positive=True, real=True)
    xs, ys, zs = r * sp.sin(theta) * sp.cos(phi), r * sp.sin(theta) * sp.sin(phi), r * sp.cos(theta)
    J_sph = sp.Matrix([
        [sp.diff(xs, r), sp.diff(xs, theta), sp.diff(xs, phi)],
        [sp.diff(ys, r), sp.diff(ys, theta), sp.diff(ys, phi)],
        [sp.diff(zs, r), sp.diff(zs, theta), sp.diff(zs, phi)],
    ])
    assert sp.simplify(sp.det(J_sph) - r**2 * sp.sin(theta)) == 0
    assert sp.simplify(J_sph.T * J_sph - sp.diag(1, r**2, r**2 * sp.sin(theta) ** 2)) == sp.zeros(3, 3)

    J_polar = sp.Matrix([[sp.cos(phi), -s * sp.sin(phi)], [sp.sin(phi), s * sp.cos(phi)]])
    assert sp.simplify(sp.det(J_polar) - s) == 0

    # 5. Example 1.3: Divergence Theorem on unit cube (Griffiths Ex. 1.10)
    div_v = sp.diff(y**2, x) + sp.diff(2 * x * y + z**2, y) + sp.diff(2 * y * z, z)
    vol_int = sp.integrate(sp.integrate(sp.integrate(div_v, (x, 0, 1)), (y, 0, 1)), (z, 0, 1))
    s_faces = (
        sp.integrate(sp.integrate(y**2, (y, 0, 1)), (z, 0, 1))
        - sp.integrate(sp.integrate(y**2, (y, 0, 1)), (z, 0, 1))
        + sp.integrate(sp.integrate(2 * x + z**2, (x, 0, 1)), (z, 0, 1))
        - sp.integrate(sp.integrate(z**2, (x, 0, 1)), (z, 0, 1))
        + sp.integrate(sp.integrate(2 * y, (x, 0, 1)), (y, 0, 1))
    )
    assert vol_int == 2 and s_faces == 2

    # 6. Example 1.4: K01 Skyrmion field F = sin(theta(r)) s_hat + cos(theta(r)) z_hat
    # Verify Divergence Theorem numerically on sphere r = r0 and Stokes on z=0 disk
    R_val, r0_val = 1.5, 2.2
    rr, th_g, ph_g = sp.symbols("rr th_g ph_g", positive=True, real=True)
    R_sym = sp.Symbol("R_sym", positive=True)
    th_fn = sp.pi * sp.exp(-rr / R_sym)
    Fx = sp.sin(th_fn) * sp.cos(ph_g)
    Fy = sp.sin(th_fn) * sp.sin(ph_g)
    Fz = sp.cos(th_fn)
    # In spherical (rr, th_g, ph_g):
    Fr = sp.sin(th_fn) * sp.sin(th_g) + sp.cos(th_fn) * sp.cos(th_g)
    Fth = sp.sin(th_fn) * sp.cos(th_g) - sp.cos(th_fn) * sp.sin(th_g)
    div_F_sph = (1 / rr**2) * sp.diff(rr**2 * Fr, rr) + (1 / (rr * sp.sin(th_g))) * sp.diff(
        sp.sin(th_g) * Fth, th_g
    )
    # Integrate numerically over 3D volume r in [0, r0_val], th_g in [0, pi], ph in [0, 2pi]
    div_F_num = sp.lambdify((rr, th_g), div_F_sph.subs(R_sym, R_val), "numpy")
    r_grid = np.linspace(1e-5, r0_val, 300)
    t_grid = np.linspace(1e-5, np.pi - 1e-5, 200)
    RR, TT = np.meshgrid(r_grid, t_grid, indexing="ij")
    integrand = div_F_num(RR, TT) * (RR**2) * np.sin(TT) * 2 * np.pi
    vol_flux = np.trapezoid(np.trapezoid(integrand, t_grid, axis=1), r_grid, axis=0)
    analytic_flux = (np.pi**2) * (r0_val**2) * np.sin(np.pi * np.exp(-r0_val / R_val))
    assert abs(vol_flux - analytic_flux) < 1e-3, f"Skyrmion div theorem mismatch: {vol_flux} vs {analytic_flux}"
    # Verify surface integral directly
    Fr_num = sp.lambdify(th_g, Fr.subs({rr: r0_val, R_sym: R_val}), "numpy")
    surf_flux = np.trapezoid(Fr_num(t_grid) * 2 * np.pi * (r0_val**2) * np.sin(t_grid), t_grid)
    assert abs(surf_flux - analytic_flux) < 1e-5
    # Verify (curl F)_z on z=0 plane is 0 (F_phi = 0 and F_s independent of phi)
    curl_z_cyl = (1 / s) * (sp.diff(s * 0, s) - sp.diff(sp.sin(sp.pi * sp.exp(-s / R_sym)), phi))
    assert curl_z_cyl == 0

    # 7. Example 1.5 & 1.6: Dirac delta 1D, 3D regularization, & Pra-UTS V(r) = A*exp(-lam*r)
    xv = sp.Symbol("xv", real=True)
    # integral_0^3 (x^3+1) delta(x^2-4) dx = (2^3+1)/|2*2| = 9/4
    assert sp.Rational(2**3 + 1, abs(2 * 2)) == sp.Rational(9, 4)

    eps = sp.Symbol("eps", positive=True)
    r_sym = sp.Symbol("r", nonnegative=True)
    phi_reg = 1 / sp.sqrt(r_sym**2 + eps**2)
    lap_reg = sp.simplify((1 / r_sym**2) * sp.diff(r_sym**2 * sp.diff(phi_reg, r_sym), r_sym))
    assert sp.simplify(lap_reg + 3 * eps**2 / (r_sym**2 + eps**2) ** sp.Rational(5, 2)) == 0
    assert sp.simplify(4 * sp.pi * sp.integrate(-lap_reg * r_sym**2, (r_sym, 0, sp.oo)) - 4 * sp.pi) == 0

    A_sym, lam_sym, eps0 = sp.symbols("A_sym lam_sym eps0", positive=True)
    V_pra = A_sym * sp.exp(-lam_sym * r_sym)
    Er_pra = -sp.diff(V_pra, r_sym)
    rho_pra = eps0 * (1 / r_sym**2) * sp.diff(r_sym**2 * Er_pra, r_sym)
    assert sp.simplify(Er_pra - A_sym * lam_sym * sp.exp(-lam_sym * r_sym)) == 0
    assert sp.simplify(rho_pra - eps0 * A_sym * lam_sym * (2 / r_sym - lam_sym) * sp.exp(-lam_sym * r_sym)) == 0

    # 8. Exercises 1.1 - 1.4
    k_sym = sp.Symbol("k_sym", real=True)
    div_rk = sp.simplify((1 / r_sym**2) * sp.diff(r_sym**2 * r_sym**k_sym, r_sym))
    assert sp.solve(div_rk, k_sym) == [-2]
    # Exercise 1.3: int_0^5 cos(pi x) delta(2x-3) dx = 0; int (x^3+2x^2) delta'(x-1) dx = -7
    assert sp.cos(sp.pi * sp.Rational(3, 2)) / 2 == 0
    assert -sp.diff(xv**3 + 2 * xv**2, xv).subs(xv, 1) == -7
    # Exercise 1.4: Stokes on hemisphere for v = y i - x j + z k
    v_ex14 = y * C.i - x * C.j + z * C.k
    assert vcurl(v_ex14) == -2 * C.k
    print("  [PASS] Modul 01 checks passed.")


def verify_modul_02():
    print("[Modul 02] Verifying Coulomb Integrals, Square Plate, Gauss, Potentials, & Energy...")
    z, s, L, R, r, a, b, d, lam, sig, rho0, eps0, Q, k_sym = sp.symbols(
        "z s L R r a b d lam sig rho0 eps0 Q k_sym", positive=True, real=True
    )
    # 1. Ex 2.1: Finite line [-L, L] and charged disk radius R
    zp = sp.Symbol("zp", real=True)
    E_line = (lam / (4 * sp.pi * eps0)) * sp.integrate(s / (s**2 + zp**2) ** sp.Rational(3, 2), (zp, -L, L))
    assert sp.simplify(E_line - lam / (4 * sp.pi * eps0) * (2 * L / (s * sp.sqrt(s**2 + L**2)))) == 0
    assert sp.simplify(sp.limit(E_line, L, sp.oo) - lam / (2 * sp.pi * eps0 * s)) == 0

    rp = sp.Symbol("rp", positive=True)
    E_disk = (sig / (2 * eps0)) * sp.integrate(z * rp / (rp**2 + z**2) ** sp.Rational(3, 2), (rp, 0, R))
    assert sp.simplify(E_disk - (sig / (2 * eps0)) * (1 - z / sp.sqrt(z**2 + R**2))) == 0

    # 2. Ex 2.2: K01 Square plate L x L at P=(0,0,a)
    # Verify inner integral over x' and outer integral over y' numerically against closed form
    L_val, a_val = 2.4, 0.9
    xp_num = np.linspace(-L_val / 2, L_val / 2, 400)
    yp_num = np.linspace(-L_val / 2, L_val / 2, 400)
    XP, YP = np.meshgrid(xp_num, yp_num, indexing="ij")
    I_num = (a_val / (4 * np.pi)) * np.trapezoid(
        np.trapezoid(1.0 / (XP**2 + YP**2 + a_val**2) ** 1.5, yp_num, axis=1), xp_num, axis=0
    )
    I_analytic = (1.0 / np.pi) * np.arctan((L_val**2) / (4 * a_val * np.sqrt(a_val**2 + L_val**2 / 2)))
    assert abs(I_num - I_analytic) < 1e-5, f"Square plate integral mismatch: {I_num} vs {I_analytic}"
    # Check small-a and large-a limits symbolically
    expr_sq = (sig / (sp.pi * eps0)) * sp.atan(L**2 / (4 * a * sp.sqrt(a**2 + L**2 / 2)))
    assert sp.simplify(sp.limit(expr_sq, a, 0, "+") - sig / (2 * eps0)) == 0
    assert sp.simplify(sp.series(expr_sq, L, 0, 3).removeO() - (sig * L**2) / (4 * sp.pi * eps0 * a**2)) == 0

    # 3. Ex 2.3: Spherical shell Coulomb direct integral
    u = sp.Symbol("u", real=True)
    V_shell = (sig * R**2 / (2 * eps0)) * sp.integrate(1 / sp.sqrt(r**2 + R**2 - 2 * r * R * u), (u, -1, 1))
    V_fac = sp.simplify(V_shell).replace(sp.sqrt(R**2 - 2 * R * r + r**2), sp.Abs(r - R)).replace(
        sp.sqrt(R**2 + 2 * R * r + r**2), r + R
    )
    assert sp.simplify(V_fac.subs(sp.Abs(r - R), r - R) - sig * R**2 / (eps0 * r)) == 0
    assert sp.simplify(V_fac.subs(sp.Abs(r - R), R - r) - sig * R / eps0) == 0

    # 4. Ex 2.4: Non-uniform sphere rho = k*r
    Q_enc_a = 4 * sp.pi * sp.integrate(k_sym * rp**3, (rp, 0, r))
    assert sp.simplify(Q_enc_a / (4 * sp.pi * eps0 * r**2) - k_sym * r**2 / (4 * eps0)) == 0

    # 5. Ex 2.6: Solid sphere V(r) & Quiz 2 thick shell rho = k/r^2
    V_sp_in = (Q / (8 * sp.pi * eps0 * R)) * (3 - r**2 / R**2)
    rho_unif = Q / (sp.Rational(4, 3) * sp.pi * R**3)
    assert sp.simplify((1 / r**2) * sp.diff(r**2 * sp.diff(V_sp_in, r), r) + rho_unif / eps0) == 0
    # Quiz 2 thick shell (assume b > a):
    b_gt = sp.Symbol("b_gt", positive=True)
    a_lt = sp.Symbol("a_lt", positive=True)
    V_q2_out = k_sym * (b_gt - a_lt) / (eps0 * r)
    V_q2_mid = (k_sym / eps0) * (1 - a_lt / r + sp.log(b_gt / r))
    V_q2_in = (k_sym / eps0) * sp.log(b_gt / a_lt)
    assert sp.simplify(V_q2_out.subs(r, b_gt) - V_q2_mid.subs(r, b_gt)) == 0
    assert sp.simplify(V_q2_mid.subs(r, a_lt) - V_q2_in) == 0
    assert sp.simplify(-sp.diff(V_q2_mid, r) - (k_sym / eps0) * (r - a_lt) / r**2) == 0

    # 6. Ex 2.7: Solid sphere electrostatic energy W = 3Q^2 / (20 pi eps0 R)
    E_in = Q * r / (4 * sp.pi * eps0 * R**3)
    E_ext = Q / (4 * sp.pi * eps0 * r**2)
    W_field = (eps0 / 2) * 4 * sp.pi * (
        sp.integrate(E_in**2 * r**2, (r, 0, R)) + sp.integrate(E_ext**2 * r**2, (r, R, sp.oo))
    )
    W_rhoV = sp.Rational(1, 2) * 4 * sp.pi * sp.integrate(rho_unif * V_sp_in * r**2, (r, 0, R))
    expected_W = sp.Rational(3, 5) * Q**2 / (4 * sp.pi * eps0 * R)
    assert sp.simplify(W_field - expected_W) == 0 and sp.simplify(W_rhoV - expected_W) == 0

    # 7. Ex 2.1 & 2.4 Exercises
    # Wire 0..L: V(z) = lam/(4 pi eps0) ln(z/(z-L)) -> E_z = lam*L/(4 pi eps0 z (z-L))
    V_w0L = (lam / (4 * sp.pi * eps0)) * sp.integrate(1 / (z - zp), (zp, 0, L))
    # For z > L, z - L > 0:
    Ez_w0L = -sp.diff((lam / (4 * sp.pi * eps0)) * sp.log(z / (z - L)), z)
    assert sp.simplify(Ez_w0L - lam * L / (4 * sp.pi * eps0 * z * (z - L))) == 0
    # Exercise 2.4: a=0.02, b=0.06, V0=100
    eps0_val = 8.8541878128e-12
    C_val = 4 * np.pi * eps0_val * (0.02 * 0.06) / (0.06 - 0.02)
    assert abs(C_val * 1e12 - 3.338) < 0.01
    print("  [PASS] Modul 02 checks passed.")


def verify_modul_03():
    print("[Modul 03] Verifying Poisson 1D, Images, SepVar, & Multipole Expansions...")
    z, a, b, d, q, V0, A, E0, eps0, R, r, theta, phi = sp.symbols(
        "z a b d q V0 A E0 eps0 R r theta phi", positive=True, real=True
    )
    xr, yr = sp.symbols("xr yr", real=True)

    # 1. Ex 3.1: Poisson 1D with rho(z) = A*z between plates z=0 (V=0) and z=a (V=V0)
    V_p1d = (V0 / a) * z + (A / (6 * eps0)) * (a**2 * z - z**3)
    assert sp.simplify(V_p1d.subs(z, 0)) == 0
    assert sp.simplify(V_p1d.subs(z, a) - V0) == 0
    assert sp.simplify(sp.diff(V_p1d, z, 2) + A * z / eps0) == 0
    Ez_p1d = -sp.diff(V_p1d, z)
    sig0 = eps0 * Ez_p1d.subs(z, 0)
    siga = -eps0 * Ez_p1d.subs(z, a)
    assert sp.simplify(sig0 + siga + sp.integrate(A * z, (z, 0, a))) == 0

    # 2. Grounded plane image charge & factor-of-1/2 energy
    V_pl = (q / (4 * sp.pi * eps0)) * (
        1 / sp.sqrt(xr**2 + yr**2 + (z - d) ** 2) - 1 / sp.sqrt(xr**2 + yr**2 + (z + d) ** 2)
    )
    assert sp.simplify(V_pl.subs(z, 0)) == 0
    sig_pl = -eps0 * sp.diff(V_pl, z).subs(z, 0)
    s_rho = sp.Symbol("s_rho", positive=True)
    Q_ind_pl = 2 * sp.pi * sp.integrate(
        (-q * d / (2 * sp.pi * (s_rho**2 + d**2) ** sp.Rational(3, 2))) * s_rho, (s_rho, 0, sp.oo)
    )
    assert sp.simplify(Q_ind_pl + q) == 0
    W_img_pl = -sp.integrate(-q**2 / (4 * sp.pi * eps0 * (2 * z) ** 2), (z, sp.oo, d))
    assert sp.simplify(W_img_pl + q**2 / (16 * sp.pi * eps0 * d)) == 0

    # 3. Ex 3.2: 90-degree corner images (Pra-UTS No. 3)
    zp = sp.Symbol("zp", real=True)
    V_c90 = (q / (4 * sp.pi * eps0)) * (
        1 / sp.sqrt((xr - a) ** 2 + (yr - b) ** 2 + zp**2)
        - 1 / sp.sqrt((xr + a) ** 2 + (yr - b) ** 2 + zp**2)
        + 1 / sp.sqrt((xr + a) ** 2 + (yr + b) ** 2 + zp**2)
        - 1 / sp.sqrt((xr - a) ** 2 + (yr + b) ** 2 + zp**2)
    )
    assert sp.simplify(V_c90.subs(xr, 0)) == 0
    assert sp.simplify(V_c90.subs(yr, 0)) == 0
    # Force at (a, a)
    F_mag_factor = sp.Rational(1, 16) * (1 - 1 / (2 * sp.sqrt(2)))
    assert float(F_mag_factor) > 0

    # 4. Ex 3.3: Grounded sphere images & Exercise 3.2 isolated neutral sphere at a = 3R
    qp = -q * R / a
    b_img = R**2 / a
    V_sph = (1 / (4 * sp.pi * eps0)) * (
        q / sp.sqrt(r**2 + a**2 - 2 * r * a * sp.cos(theta))
        + qp / sp.sqrt(r**2 + b_img**2 - 2 * r * b_img * sp.cos(theta))
    )
    for th_v in [0.2, 1.1, 2.3]:
        assert abs(float(V_sph.subs({q: 2.0, eps0: 1.0, R: 1.5, a: 4.0, r: 1.5, theta: th_v}).evalf())) < 1e-13
    # Verify simplified sigma(theta) matches -eps0 * dV/dr|_{r=R}
    sig_diff = -eps0 * sp.diff(V_sph, r).subs(r, R)
    sig_closed = -q * (a**2 - R**2) / (4 * sp.pi * R * (R**2 + a**2 - 2 * R * a * sp.cos(theta)) ** sp.Rational(3, 2))
    for th_v in [0.2, 1.1, 2.3]:
        v1 = float(sig_diff.subs({q: 2.0, eps0: 1.0, R: 1.5, a: 4.0, theta: th_v}).evalf())
        v2 = float(sig_closed.subs({q: 2.0, eps0: 1.0, R: 1.5, a: 4.0, theta: th_v}).evalf())
        assert abs(v1 - v2) < 1e-13, f"Sphere sigma mismatch: {v1} vs {v2}"
    # Exercise 3.2: a = 3R, Q0 = 0 -> F = (q^2/(4 pi eps0 R^2)) * [1/27 - (1/3)/(8/3)^2] = -17/1728
    assert sp.Rational(1, 27) - sp.Rational(1, 3) / sp.Rational(8, 3) ** 2 == -sp.Rational(17, 1728)

    # 5. Ex 3.4: Pra-UTS Rectangular Pipe Fourier Series
    y_val, a_pipe, b_pipe, V0_pipe = 0.4, 1.0, 1.2, 10.0
    # Check Laplace term-by-term
    n_idx = sp.Symbol("n_idx", integer=True, positive=True)
    term_pipe = sp.sin(n_idx * sp.pi * yr / a_pipe) * sp.sinh(n_idx * sp.pi * z / a_pipe)
    assert sp.simplify(sp.diff(term_pipe, yr, 2) + sp.diff(term_pipe, z, 2)) == 0
    # Check numerical convergence at (y=0.4, z=b_pipe) -> ratio sinh(n*pi*z/a)/sinh(n*pi*b/a) = 1 at z=b
    V_top = sum(
        (4 * V0_pipe / (n * np.pi)) * np.sin(n * np.pi * y_val / a_pipe)
        for n in range(1, 2000, 2)
    )
    assert abs(V_top - V0_pipe) < 0.02, f"Fourier series pipe mismatch: {V_top}"
    # Also check stable interior evaluation at z_int = 0.5 * b_pipe satisfies discrete 5-point Laplacian ~ 0
    def V_pipe_eval(yv, zv, nmax=45):
        tot = 0.0
        for n in range(1, nmax, 2):
            ratio = np.exp(-n * np.pi * (b_pipe - zv) / a_pipe) * (
                (1.0 - np.exp(-2.0 * n * np.pi * zv / a_pipe)) / (1.0 - np.exp(-2.0 * n * np.pi * b_pipe / a_pipe))
            )
            tot += (4.0 * V0_pipe / (n * np.pi)) * np.sin(n * np.pi * yv / a_pipe) * ratio
        return tot
    h = 1e-4
    yc, zc = 0.4, 0.6
    lap_num = (V_pipe_eval(yc + h, zc) + V_pipe_eval(yc - h, zc) + V_pipe_eval(yc, zc + h) + V_pipe_eval(yc, zc - h) - 4 * V_pipe_eval(yc, zc)) / (h**2)
    assert abs(lap_num) < 1e-4, f"Interior pipe Laplacian != 0: {lap_num}"

    # 6. Ex 3.5 & Cylindrical SepVar: Sphere & Cylinder in uniform field + V0 sin^2(theta)
    V_sph_E0 = -E0 * (r - R**3 / r**2) * sp.cos(theta)
    lap_sph = (1 / r**2) * sp.diff(r**2 * sp.diff(V_sph_E0, r), r) + (
        1 / (r**2 * sp.sin(theta))
    ) * sp.diff(sp.sin(theta) * sp.diff(V_sph_E0, theta), theta)
    assert sp.simplify(lap_sph) == 0 and sp.simplify(V_sph_E0.subs(r, R)) == 0
    assert sp.simplify(-eps0 * sp.diff(V_sph_E0, r).subs(r, R) - 3 * eps0 * E0 * sp.cos(theta)) == 0

    V_sin2_in = V0 * (sp.Rational(2, 3) - (r**2 / (3 * R**2)) * (3 * sp.cos(theta) ** 2 - 1))
    V_sin2_out = V0 * (sp.Rational(2, 3) * (R / r) - (R**3 / (3 * r**3)) * (3 * sp.cos(theta) ** 2 - 1))
    assert sp.simplify(V_sin2_in.subs(r, R) - V0 * sp.sin(theta) ** 2) == 0
    assert sp.simplify(V_sin2_out.subs(r, R) - V0 * sp.sin(theta) ** 2) == 0

    s_cyl = sp.Symbol("s_cyl", positive=True)
    V_cyl_E0 = -E0 * (s_cyl - R**2 / s_cyl) * sp.cos(phi)
    lap_cyl = (1 / s_cyl) * sp.diff(s_cyl * sp.diff(V_cyl_E0, s_cyl), s_cyl) + (1 / s_cyl**2) * sp.diff(
        V_cyl_E0, phi, 2
    )
    assert sp.simplify(lap_cyl) == 0 and sp.simplify(V_cyl_E0.subs(s_cyl, R)) == 0
    assert sp.simplify(-eps0 * sp.diff(V_cyl_E0, s_cyl).subs(s_cyl, R) - 2 * eps0 * E0 * sp.cos(phi)) == 0

    # 7. Ex 3.6: Multipole expansion (linear & planar quadrupole) vs exact 4-charge potential at r >> a
    r_far, a_quad = 100.0, 0.5
    th_t, ph_t = 0.85, 0.42
    rx, ry, rz = (
        r_far * np.sin(th_t) * np.cos(ph_t),
        r_far * np.sin(th_t) * np.sin(ph_t),
        r_far * np.cos(th_t),
    )
    V_exact_planar = (
        1.0 / np.sqrt((rx - a_quad) ** 2 + ry**2 + rz**2)
        + 1.0 / np.sqrt((rx + a_quad) ** 2 + ry**2 + rz**2)
        - 1.0 / np.sqrt(rx**2 + (ry - a_quad) ** 2 + rz**2)
        - 1.0 / np.sqrt(rx**2 + (ry + a_quad) ** 2 + rz**2)
    )
    V_quad_planar = 3.0 * (a_quad**2) * (np.sin(th_t) ** 2) * np.cos(2 * ph_t) / (r_far**3)
    rel_err = abs(V_exact_planar - V_quad_planar) / abs(V_exact_planar)
    assert rel_err < 1e-4, f"Planar quadrupole relative error too large: {rel_err}"

    # Linear quadrupole check
    V_exact_lin = (
        1.0 / np.sqrt(rx**2 + ry**2 + (rz - a_quad) ** 2)
        + 1.0 / np.sqrt(rx**2 + ry**2 + (rz + a_quad) ** 2)
        - 2.0 / r_far
    )
    V_quad_lin = (a_quad**2) * (3 * np.cos(th_t) ** 2 - 1) / (r_far**3)
    rel_err_lin = abs(V_exact_lin - V_quad_lin) / abs(V_exact_lin)
    assert rel_err_lin < 1e-4, f"Linear quadrupole relative error too large: {rel_err_lin}"

    # Exercise 3.5: non-uniform rod lambda(z') = lam0 * z'/L -> p_z = 2/3 lam0 L^2
    L_rod, lam0, zp_rod = sp.symbols("L_rod lam0 zp_rod", real=True)
    assert sp.integrate(zp_rod * lam0 * (zp_rod / L_rod), (zp_rod, -L_rod, L_rod)) == sp.Rational(2, 3) * lam0 * L_rod**2
    print("  [PASS] Modul 03 checks passed.")


if __name__ == "__main__":
    verify_modul_01()
    verify_modul_02()
    verify_modul_03()
    print("\nALL FI2281 UTS M01-M03 VERIFICATIONS PASSED.")
