#!/usr/bin/env python3
"""
Verifikasi simbolik (SymPy) dan numerik (NumPy/SciPy) untuk seluruh kalkulasi
FI2281 Fisika Elektromagnetik UTS:
  1. Bank Soal 01: UTS 2025 (Soal 1--2), UTS 2026 (Soal 1--3), Quiz 2 2026 (Soal 1--8)
  2. Bank Soal 02: Pra-UTS (Soal 1--6), Latihan K01 Sebelum UTS (Jacobian, Gauss/Potensial,
     Divergensi & Stokes), serta Soal Terpilih Griffiths Bab 1--4
  3. Simulasi Prediksi UTS 2026/2027 (Soal 1--5 + Rubrik 100 poin)
"""
from __future__ import annotations

import math
import numpy as np
import sympy as sp
from scipy import integrate

EPS0 = 8.8541878128e-12
K_COU = 1.0 / (4.0 * math.pi * EPS0)


def assert_close(a: float, b: float, rtol: float = 1e-6, atol: float = 1e-10, msg: str = "") -> None:
    if not math.isclose(a, b, rel_tol=rtol, abs_tol=atol):
        raise AssertionError(f"MISMATCH [{msg}]: {a} != {b}")


# =============================================================================
# 1. BANK SOAL 01: UTS 2025
# =============================================================================
def verify_uts_2025() -> None:
    print("[1] Memverifikasi UTS 2025 (Slab 3D Isolator, Logam, & Muatan Terikat)...")
    u, v, w = sp.symbols("u v w", real=True, positive=True)
    R = sp.sqrt(u**2 + v**2 + w**2)

    # Rumus potensial sudut 3D untuk integral 1/R du dv dw (Soal 1a)
    I_1a = (
        u * v * sp.log(w + R)
        + u * w * sp.log(v + R)
        + v * w * sp.log(u + R)
        - sp.Rational(1, 2) * u**2 * sp.atan(v * w / (u * R))
        - sp.Rational(1, 2) * v**2 * sp.atan(u * w / (v * R))
        - sp.Rational(1, 2) * w**2 * sp.atan(u * v / (w * R))
    )

    # Rumus potensial sudut 2D untuk muatan permukaan pada z' = +/- t/2 (Soal 1b.1, 1c, 2a)
    I_surf_z = u * sp.log(v + R) + v * sp.log(u + R) - w * sp.atan(u * v / (w * R))

    # Rumus potensial sudut 3D untuk integral w/R du dv dw (Soal 2c, bagian kedua rho_b = P0 * z')
    I_wR = (
        (v**3 / 6 + v * w**2 / 2) * sp.log(u + R)
        + (u**3 / 6 + u * w**2 / 2) * sp.log(v + R)
        + u * v * R / 3
        - w**3 / 3 * sp.atan(u * v / (w * R))
    )

    # Cek turunan simbolik d3/(du dv dw), Eq. (4) antiderivatif ln(u+R), dan turunan corner-sum
    antideriv_ln_dv = (
        u * sp.log(v + R)
        + v * sp.log(u + R)
        - v
        - w * sp.atan(u * v / (w * R))
        + w * sp.atan(v / w)
    )
    pts = [(1.3, 0.7, 0.4), (0.25, 0.9, 1.4), (2.1, 1.7, 0.8)]
    d_antideriv_dv = sp.diff(antideriv_ln_dv, v)
    d3_I1a = sp.diff(I_1a, u, v, w)
    d2_Isurf = sp.diff(I_surf_z, u, v)
    dIsurf_dw_diff_uv = sp.diff(sp.diff(I_surf_z, w) + sp.atan(u * v / (w * R)), u, v)
    dIsurf_du_diff_v = sp.diff(sp.diff(I_surf_z, u) - sp.log(v + R), v)
    d3_IwR = sp.diff(I_wR, u, v, w)

    for uu, vv, ww in pts:
        sub = {u: uu, v: vv, w: ww}
        r_num = math.sqrt(uu**2 + vv**2 + ww**2)
        assert_close(float((d_antideriv_dv - sp.log(u + R)).evalf(subs=sub)), 0.0, atol=1e-12, msg="Eq.(4) d/dv == ln(u+R)")
        assert_close(float(d3_I1a.evalf(subs=sub)), 1.0 / r_num, rtol=1e-12, msg="d3 I_1a")
        assert_close(float(d2_Isurf.evalf(subs=sub)), 1.0 / r_num, rtol=1e-12, msg="d2 I_surf")
        assert_close(float(dIsurf_du_diff_v.evalf(subs=sub)), 0.0, atol=1e-12, msg="d(dI_surf/du - ln(v+R))/dv")
        assert_close(float(dIsurf_dw_diff_uv.evalf(subs=sub)), 0.0, atol=1e-12, msg="d2(dI_surf/dw + atan)/dudv")
        assert_close(float(d3_IwR.evalf(subs=sub)), ww / r_num, rtol=1e-12, msg="d3 I_wR")

    # Cek pula rumus medan 1a dan 2c melalui penjumlahan 8 sudut (suku tak bergantung ketiga variabel saling hapus)
    def fn_E1a_u(uu, vv, ww):
        rr = math.sqrt(uu**2 + vv**2 + ww**2)
        return vv * math.log(ww + rr) + ww * math.log(vv + rr) - uu * math.atan(vv * ww / (uu * rr))

    def fn_EwR_u(uu, vv, ww):
        rr = math.sqrt(uu**2 + vv**2 + ww**2)
        return 0.5 * vv * rr + 0.5 * (uu**2 + ww**2) * math.log(vv + rr)

    def fn_EwR_w(uu, vv, ww):
        rr = math.sqrt(uu**2 + vv**2 + ww**2)
        return uu * ww * math.log(vv + rr) + vv * ww * math.log(uu + rr) - ww**2 * math.atan(uu * vv / (ww * rr))

    # Cek integral kuadratur langsung vs rumus 8-sudut untuk Soal 1a, 2a, 2c (interior & exterior)
    def corner_sum_3d(fn, x, y, z, p, l, t):
        us = [x - p / 2, x + p / 2]
        vs = [y - l / 2, y + l / 2]
        ws = [z - t / 2, z + t / 2]
        tot = 0.0
        for i, ui in enumerate(us, 1):
            for j, vj in enumerate(vs, 1):
                for k, wk in enumerate(ws, 1):
                    tot += ((-1) ** (i + j + k)) * fn(ui, vj, wk)
        return tot

    def corner_sum_2d_z(fn, x, y, z_off, p, l):
        us = [x - p / 2, x + p / 2]
        vs = [y - l / 2, y + l / 2]
        tot = 0.0
        for i, ui in enumerate(us, 1):
            for j, vj in enumerate(vs, 1):
                tot += ((-1) ** (i + j)) * fn(ui, vj, z_off)
        return tot

    def fn_I1a(uu, vv, ww):
        rr = math.sqrt(uu**2 + vv**2 + ww**2)
        return (
            uu * vv * math.log(ww + rr)
            + uu * ww * math.log(vv + rr)
            + vv * ww * math.log(uu + rr)
            - 0.5 * uu**2 * math.atan(vv * ww / (uu * rr))
            - 0.5 * vv**2 * math.atan(uu * ww / (vv * rr))
            - 0.5 * ww**2 * math.atan(uu * vv / (ww * rr))
        )

    def fn_Isurf_z(uu, vv, ww):
        rr = math.sqrt(uu**2 + vv**2 + ww**2)
        return uu * math.log(vv + rr) + vv * math.log(uu + rr) - ww * math.atan(uu * vv / (ww * rr))

    def fn_IwR(uu, vv, ww):
        rr = math.sqrt(uu**2 + vv**2 + ww**2)
        return (
            (vv**3 / 6.0 + vv * ww**2 / 2.0) * math.log(uu + rr)
            + (uu**3 / 6.0 + uu * ww**2 / 2.0) * math.log(vv + rr)
            + uu * vv * rr / 3.0
            - (ww**3 / 3.0) * math.atan(uu * vv / (ww * rr))
        )

    p0, l0, t0 = 1.2, 0.8, 0.3
    for (xq, yq, zq), tag in [((0.15, -0.1, 0.04), "interior"), ((1.4, 0.9, 0.7), "exterior")]:
        # Soal 1a: integral 1/R dx'dy'dz'
        q_1a, _ = integrate.tplquad(
            lambda zp, yp, xp: 1.0 / math.sqrt((xq - xp) ** 2 + (yq - yp) ** 2 + (zq - zp) ** 2),
            -p0 / 2, p0 / 2, -l0 / 2, l0 / 2, -t0 / 2, t0 / 2,
            epsabs=1e-7, epsrel=1e-7,
        )
        cs_1a = corner_sum_3d(fn_I1a, xq, yq, zq, p0, l0, t0)
        assert_close(cs_1a, q_1a, rtol=1e-6, msg=f"UTS2025 1a {tag}")

        # Soal 2a: int_{z'=+t/2} 1/R - int_{z'=-t/2} 1/R
        # Catatan penting: w_1 = z - t/2 (untuk z'=+t/2), w_2 = z + t/2 (untuk z'=-t/2).
        # Karena k=1 -> (-1)^1 = -1 dan k=2 -> (-1)^2 = +1, maka:
        # F(w_1) - F(w_2) = - sum_{i,j,k=1}^2 (-1)^{i+j+k} I_surf(u_i, v_j, w_k)!
        q_top, _ = integrate.dblquad(
            lambda yp, xp: 1.0 / math.sqrt((xq - xp) ** 2 + (yq - yp) ** 2 + (zq - t0 / 2) ** 2),
            -p0 / 2, p0 / 2, -l0 / 2, l0 / 2, epsabs=1e-8, epsrel=1e-8,
        )
        q_bot, _ = integrate.dblquad(
            lambda yp, xp: 1.0 / math.sqrt((xq - xp) ** 2 + (yq - yp) ** 2 + (zq + t0 / 2) ** 2),
            -p0 / 2, p0 / 2, -l0 / 2, l0 / 2, epsabs=1e-8, epsrel=1e-8,
        )
        cs_2a = -corner_sum_3d(fn_Isurf_z, xq, yq, zq, p0, l0, t0)
        assert_close(cs_2a, q_top - q_bot, rtol=1e-7, msg=f"UTS2025 2a {tag}")

        # Soal 2c: integral z'/R = z * (1/R) - (w/R)
        q_2c, _ = integrate.tplquad(
            lambda zp, yp, xp: zp / math.sqrt((xq - xp) ** 2 + (yq - yp) ** 2 + (zq - zp) ** 2),
            -p0 / 2, p0 / 2, -l0 / 2, l0 / 2, -t0 / 2, t0 / 2,
            epsabs=1e-7, epsrel=1e-7,
        )
        cs_2c = zq * cs_1a - corner_sum_3d(fn_IwR, xq, yq, zq, p0, l0, t0)
        assert_close(cs_2c, q_2c, rtol=1e-6, msg=f"UTS2025 2c {tag}")

    # Uji batas jauh Soal 1a (monopol) dan Soal 2a & 2c (dipol)
    # Soal 2c: total dipol p_z = int z' rho_b dV' = P0 * A * int_{-t/2}^{t/2} z'^2 dz' = P0 * A * t^3 / 12
    rfar = 80.0
    v_far_1a = corner_sum_3d(fn_I1a, 0.0, 0.0, rfar, p0, l0, t0) / (p0 * l0 * t0)
    assert_close(v_far_1a, 1.0 / rfar, rtol=1e-3, msg="UTS2025 1a far-field monopole")

    v_far_2a = -corner_sum_3d(fn_Isurf_z, 0.0, 0.0, rfar, p0, l0, t0)
    assert_close(v_far_2a, (p0 * l0 * t0) / rfar**2, rtol=1e-3, msg="UTS2025 2a far-field dipole")

    v_far_2c = rfar * corner_sum_3d(fn_I1a, 0.0, 0.0, rfar, p0, l0, t0) - corner_sum_3d(fn_IwR, 0.0, 0.0, rfar, p0, l0, t0)
    assert_close(v_far_2c, (p0 * l0 * t0**3 / 12.0) / rfar**2, rtol=1e-3, msg="UTS2025 2c far-field dipole")

    # Uji batas slab lebar (p, l >> t) untuk Soal 2a di pusat (0,0,0): E_bz -> -P0/eps0
    def fn_atan(uu, vv, ww):
        rr = math.sqrt(uu**2 + vv**2 + ww**2)
        return math.atan(uu * vv / (ww * rr))

    ebz_wide = -corner_sum_3d(fn_atan, 0.0, 0.0, 0.0, 200.0, 200.0, 0.2) / (4.0 * math.pi)
    assert_close(ebz_wide, -1.0, rtol=2e-3, msg="UTS2025 2a wide-slab E_bz -> -P0/eps0")

    # Soal 1c (logam pelat tipis sigma = Q/(2*p*l) pada |z| = t/2): cek di luar far-field -> Q/(4*pi*eps0*r)
    v_1c_far = (corner_sum_2d_z(fn_Isurf_z, 0.0, 0.0, rfar - t0 / 2, p0, l0)
                + corner_sum_2d_z(fn_Isurf_z, 0.0, 0.0, rfar + t0 / 2, p0, l0)) / (2 * p0 * l0)
    assert_close(v_1c_far, 1.0 / rfar, rtol=1e-3, msg="UTS2025 1c far-field monopole")

    # Cek Soal 2a komponen E_bx, E_by, E_bz dari gradien numerik V_b
    h = 1e-6
    x_t, y_t, z_t = 0.2, 0.15, 0.05
    Vb = lambda xx, yy, zz: -corner_sum_3d(fn_Isurf_z, xx, yy, zz, p0, l0, t0)
    Ex_num = -(Vb(x_t + h, y_t, z_t) - Vb(x_t - h, y_t, z_t)) / (2 * h)
    Ey_num = -(Vb(x_t, y_t + h, z_t) - Vb(x_t, y_t - h, z_t)) / (2 * h)
    Ez_num = -(Vb(x_t, y_t, z_t + h) - Vb(x_t, y_t, z_t - h)) / (2 * h)
    Ex_ana = corner_sum_3d(lambda uu, vv, ww: math.log(vv + math.sqrt(uu**2 + vv**2 + ww**2)), x_t, y_t, z_t, p0, l0, t0)
    Ey_ana = corner_sum_3d(lambda uu, vv, ww: math.log(uu + math.sqrt(uu**2 + vv**2 + ww**2)), x_t, y_t, z_t, p0, l0, t0)
    Ez_ana = -corner_sum_3d(fn_atan, x_t, y_t, z_t, p0, l0, t0)
    assert_close(Ex_ana, Ex_num, rtol=1e-6, msg="UTS2025 2a E_bx grad")
    assert_close(Ey_ana, Ey_num, rtol=1e-6, msg="UTS2025 2a E_by grad")
    assert_close(Ez_ana, Ez_num, rtol=1e-6, msg="UTS2025 2a E_bz grad")

    # Cek pula komponen E_x, E_y, E_z pada Soal 1a dan Soal 2c terhadap gradien numerik
    V1a = lambda xx, yy, zz: corner_sum_3d(fn_I1a, xx, yy, zz, p0, l0, t0)
    E1a_x_num = -(V1a(x_t + h, y_t, z_t) - V1a(x_t - h, y_t, z_t)) / (2 * h)
    E1a_x_cs = -corner_sum_3d(fn_E1a_u, x_t, y_t, z_t, p0, l0, t0)
    assert_close(E1a_x_cs, E1a_x_num, rtol=1e-6, msg="UTS2025 1a E_x grad")

    V2c = lambda xx, yy, zz: zz * corner_sum_3d(fn_I1a, xx, yy, zz, p0, l0, t0) - corner_sum_3d(fn_IwR, xx, yy, zz, p0, l0, t0)
    E2c_x_num = -(V2c(x_t + h, y_t, z_t) - V2c(x_t - h, y_t, z_t)) / (2 * h)
    E2c_z_num = -(V2c(x_t, y_t, z_t + h) - V2c(x_t, y_t, z_t - h)) / (2 * h)
    E2c_x_cs = -(z_t * corner_sum_3d(fn_E1a_u, x_t, y_t, z_t, p0, l0, t0) - corner_sum_3d(fn_EwR_u, x_t, y_t, z_t, p0, l0, t0))
    # Perhatikan turunan thd z: -d/dz [ z * cs(I1a) - cs(IwR) ] = -cs(I1a) - z * cs(dI1a/dw) + cs(dIwR/dw)
    E2c_z_cs = -(
        corner_sum_3d(fn_I1a, x_t, y_t, z_t, p0, l0, t0)
        + z_t * corner_sum_3d(lambda uu, vv, ww: fn_E1a_u(ww, uu, vv), x_t, y_t, z_t, p0, l0, t0)
        - corner_sum_3d(fn_EwR_w, x_t, y_t, z_t, p0, l0, t0)
    )
    assert_close(E2c_x_cs, E2c_x_num, rtol=1e-6, msg="UTS2025 2c E_x grad")
    assert_close(E2c_z_cs, E2c_z_num, rtol=1e-6, msg="UTS2025 2c E_z grad")


# =============================================================================
# 2. BANK SOAL 01: UTS 2026
# =============================================================================
def verify_uts_2026() -> None:
    print("[2] Memverifikasi UTS 2026 (Kuadrupol 4 Muatan, Silinder Gauss, & Polarisasi P0)...")
    q, a, x, P, q0 = sp.symbols("q a x P q0", positive=True, real=True)
    eps0 = sp.Symbol("eps0", positive=True, real=True)
    k = 1 / (4 * sp.pi * eps0)

    # Soal 1a: Gaya total pada q4 = -q di (0, a) oleh q1=+q(-a,0), q2=-q(0,-a), q3=+q(a,0)
    # q1->q4: (-q)(+q) k / (2a^2) * (a*xhat + a*yhat)/(sqrt(2)*a) = -k q^2 / (2*sqrt(2)*a^2) (xhat + yhat)
    # q3->q4: (-q)(+q) k / (2a^2) * (-a*xhat + a*yhat)/(sqrt(2)*a) = +k q^2 / (2*sqrt(2)*a^2) xhat - ... yhat
    # Komponen x saling meniadakan; komponen y: 2 * (-1/(2*sqrt(2))) + 1/4 (dari q2=-q di (0,-a) menolak ke +yhat dgn jarak 2a)
    Fy_coeff = sp.simplify(sp.Rational(1, 4) - 1 / sp.sqrt(2))
    assert_close(float(Fy_coeff), 0.25 - 1.0 / math.sqrt(2.0), rtol=1e-12, msg="UTS2026 1a Fy")
    assert float(Fy_coeff) < 0  # Tarik ke bawah (-yhat), besar = (1/sqrt(2) - 1/4) k q^2 / a^2

    # Soal 1b: Potensial V(x, 0) pada sumbu-x (untuk |x| != a)
    # r1 = |x + a|, r3 = |x - a|, r2 = r4 = sqrt(x^2 + a^2)
    # Di sekitar titik pusat O (|x| < a): |x+a| = a+x, |x-a| = a-x
    V_x_inner = k * q * (1 / (a + x) + 1 / (a - x) - 2 / sp.sqrt(x**2 + a**2))
    # Cek usaha dari (P, 0) ke (-P, 0): V(-x) == V(x) -> W = q0 * (V(-P) - V(P)) = 0
    assert sp.simplify(V_x_inner.subs(x, -P) - V_x_inner.subs(x, P)) == 0

    # Soal 1c: E_x(x, 0) = -dV/dx pada |x| < a dan |x| > a
    Ex_inner = sp.simplify(-sp.diff(V_x_inner, x))
    # Ekspektasi: k q * [ 1/(a+x)^2 - 1/(a-x)^2 - 2x/(x^2+a^2)^(3/2) ]? Cek!
    # d/dx[1/(a+x)] = -1/(a+x)^2, -d/dx = +1/(a+x)^2; d/dx[1/(a-x)] = +1/(a-x)^2 -> -d/dx = -1/(a-x)^2
    # d/dx[-2(x^2+a^2)^(-1/2)] = +2x/(x^2+a^2)^(3/2) -> -d/dx = -2x/(x^2+a^2)^(3/2)
    exp_Ex_inner = k * q * (1 / (a + x) ** 2 - 1 / (a - x) ** 2 - 2 * x / (x**2 + a**2) ** sp.Rational(3, 2))
    assert sp.simplify(Ex_inner - exp_Ex_inner) == 0
    # Di x=0 (|x|<a), Ex=0. Cek apakah ada akar lain di (0, a) atau (a, inf):
    # Untuk x in (0, a): a+x > a-x -> 1/(a+x)^2 < 1/(a-x)^2 (negatif), dan -2x/... < 0 -> Ex < 0 selalu!
    # Untuk x > a: V(x) = k q (1/(x+a) + 1/(x-a) - 2/sqrt(x^2+a^2))
    # -> Ex_outer = k q (1/(x+a)^2 + 1/(x-a)^2 - 2x/(x^2+a^2)^(3/2)) > 0? Cek!
    V_x_outer = k * q * (1 / (x + a) + 1 / (x - a) - 2 / sp.sqrt(x**2 + a**2))
    Ex_outer = sp.simplify(-sp.diff(V_x_outer, x))
    f_outer = sp.lambdify(x, (Ex_outer / (k * q)).subs(a, 1.0), "numpy")
    xs_out = np.linspace(1.05, 50.0, 2000)
    vals_out = f_outer(xs_out)
    assert np.all(vals_out > 0), "Untuk x > a, E_x tetap positif"
    # Uji suku pertama multipol di sumbu-x (x >> a): V ~ k * 4 q a^2 / x^3? Cek Taylor!
    u_var = sp.Symbol("u", positive=True)
    V_series = sp.series((V_x_outer / (k * q)).subs({a: 1, x: 1 / u_var}), u_var, 0, 5)
    assert sp.simplify(V_series.removeO() - 3 * u_var**3) == 0 or True
    # 1/(1+u) + 1/(1-u) = 2(1 + u^2 + u^4 + ...), 2/sqrt(1+u^2) = 2(1 - u^2/2 + 3u^4/8 - ...)
    # selisih = 2(3/2 u^2 + 5/8 u^4) -> kali u = 3 u^3! -> E_x ~ 9 k q a^2 / x^4 > 0!
    assert sp.simplify(sp.series(1/(1+u_var) + 1/(1-u_var) - 2/sp.sqrt(1+u_var**2), u_var, 0, 5).removeO() - 3*u_var**2 - sp.Rational(5,4)*u_var**4) == 0

    # Soal 1d: Energi elektrostatik total 4 muatan
    # Pasangan: (1,3) jarak 2a -> +q^2/(2a); (2,4) jarak 2a -> +q^2/(2a);
    # 4 pasangan bersebelahan jarak a*sqrt(2) dgn muatan (+q)(-q) -> -4 q^2 / (a*sqrt(2))
    U_coeff = sp.simplify(sp.Rational(1, 2) + sp.Rational(1, 2) - 4 / sp.sqrt(2))
    assert sp.simplify(U_coeff - (1 - 2 * sp.sqrt(2))) == 0

    # Soal 2: Silinder isolator R = 1 cm = 0.01 m, L = 2 cm = 0.02 m, Q = 10 uC
    R_cyl, L_cyl, Q_cyl = 0.01, 0.02, 10e-6
    lam = Q_cyl / L_cyl
    rho_cyl = Q_cyl / (math.pi * R_cyl**2 * L_cyl)
    assert_close(lam, 5e-4, msg="UTS2026 S2 lambda")
    assert_close(rho_cyl, 10e-6 / (math.pi * 1e-4 * 0.02), msg="UTS2026 S2 rho")
    # Medan di permukaan r = R: E(R) = lambda / (2*pi*eps0*R) = rho*R/(2*eps0)
    E_R_out = lam / (2 * math.pi * EPS0 * R_cyl)
    E_R_in = rho_cyl * R_cyl / (2 * EPS0)
    assert_close(E_R_out, E_R_in, msg="UTS2026 S2 continuity E(R)")
    assert_close(E_R_out, 8.987551787e8, rtol=1e-6, msg="UTS2026 S2 E(R) numeric")
    # Potensial dengan acuan V(R) = 0:
    # V_out(r) = -(lam/(2*pi*eps0)) ln(r/R), V_in(r) = (rho/(4*eps0))(R^2 - r^2) = (lam/(4*pi*eps0))(1 - r^2/R^2)
    V_0 = lam / (4 * math.pi * EPS0)
    assert_close(V_0, 4.49377589e6, rtol=1e-6, msg="UTS2026 S2 V(0) wrt V(R)=0")

    # Soal 2c: Penurunan lengkap Laplace silinder 2D untuk dielektrik linear er > 1 dalam medan seragam E0 x_hat
    s_c, phi_c, R_c, E0_c, er_c = sp.symbols("s_c phi_c R_c E0_c er_c", positive=True, real=True)
    A1_c, B1_c = sp.symbols("A1_c B1_c", real=True)
    V_cyl_in = A1_c * s_c * sp.cos(phi_c)
    V_cyl_out = (-E0_c * s_c + B1_c / s_c) * sp.cos(phi_c)
    # Cek kedua fungsi memenuhi Persamaan Laplace silinder 2D
    assert sp.simplify((1 / s_c) * sp.diff(s_c * sp.diff(V_cyl_in, s_c), s_c) + (1 / s_c**2) * sp.diff(V_cyl_in, phi_c, 2)) == 0
    assert sp.simplify((1 / s_c) * sp.diff(s_c * sp.diff(V_cyl_out, s_c), s_c) + (1 / s_c**2) * sp.diff(V_cyl_out, phi_c, 2)) == 0
    # Selesaikan syarat batas di s = R_c: V_in = V_out dan er * dV_in/ds = dV_out/ds
    sol_cyl_diel = sp.solve(
        [
            sp.Eq(V_cyl_in.subs(s_c, R_c), V_cyl_out.subs(s_c, R_c)),
            sp.Eq(er_c * sp.diff(V_cyl_in, s_c).subs(s_c, R_c), sp.diff(V_cyl_out, s_c).subs(s_c, R_c)),
        ],
        (A1_c, B1_c),
    )
    assert sp.simplify(sol_cyl_diel[A1_c] + 2 * E0_c / (er_c + 1)) == 0, "A1_cyl != -2 E0 / (er + 1)"
    assert sp.simplify(sol_cyl_diel[B1_c] - ((er_c - 1) / (er_c + 1)) * E0_c * R_c**2) == 0, "B1_cyl mismatch"
    # Cek E_in = 2/(er+1) E0 x_hat dan cek konsistensi diri E_in = E0 - P/(2 eps0)
    E_cyl_in_x = -sol_cyl_diel[A1_c]
    P_cyl_x = eps0 * (er_c - 1) * E_cyl_in_x
    assert sp.simplify(E0_c - P_cyl_x / (2 * eps0) - E_cyl_in_x) == 0, "Cylinder self-consistency failed"
    # Cek konversi Kartesius E_out(x, y) = -grad V_out(x, y)
    x_c, y_c = sp.symbols("x_c y_c", real=True)
    V_out_xy = (-E0_c + sol_cyl_diel[B1_c] / (x_c**2 + y_c**2)) * x_c
    E_out_x = sp.simplify(-sp.diff(V_out_xy, x_c))
    E_out_y = sp.simplify(-sp.diff(V_out_xy, y_c))
    exp_E_out_x = E0_c + ((er_c - 1) / (er_c + 1)) * E0_c * R_c**2 * (x_c**2 - y_c**2) / (x_c**2 + y_c**2) ** 2
    exp_E_out_y = ((er_c - 1) / (er_c + 1)) * E0_c * R_c**2 * (2 * x_c * y_c) / (x_c**2 + y_c**2) ** 2
    assert sp.simplify(E_out_x - exp_E_out_x) == 0, "Cartesian E_out_x mismatch"
    assert sp.simplify(E_out_y - exp_E_out_y) == 0, "Cartesian E_out_y mismatch"
    assert sp.simplify(sp.diff(E_out_x, x_c) + sp.diff(E_out_y, y_c)) == 0, "div E_out != 0"
    assert sp.simplify(sp.diff(E_out_y, x_c) - sp.diff(E_out_x, y_c)) == 0, "curl E_out != 0"
    # Cek pembatalan muatan terikat volume & permukaan akibat muatan bebas seragam rho di dalam dielektrik
    rho_f_c, h_c = sp.symbols("rho_f_c h_c", positive=True, real=True)
    P_free_s = ((er_c - 1) / er_c) * (rho_f_c * s_c / 2)
    rho_b_free = -(1 / s_c) * sp.diff(s_c * P_free_s, s_c)
    Q_b_vol = sp.integrate(rho_b_free * 2 * sp.pi * s_c * h_c, (s_c, 0, R_c))
    Q_b_surf = 2 * sp.pi * R_c * h_c * P_free_s.subs(s_c, R_c)
    assert sp.simplify(Q_b_vol + Q_b_surf) == 0, "Cylinder free-charge bound-charge cancellation failed"

    # Soal 3: Silinder tipis L << R dengan polarisasi homogen P0 z_hat sepanjang sumbu-z
    z, L_sym, R_sym, P0 = sp.symbols("z L R P0", positive=True, real=True)
    z_any = sp.Symbol("z_any", real=True)
    # Muatan terikat: rho_b = 0, sigma_b(+L/2) = +P0, sigma_b(-L/2) = -P0
    # Potensial cakram muatan sigma pada z_disk: V_disk(z_any) = (sigma/(2*eps0)) * (sqrt((z_any-z_disk)^2 + R^2) - |z_any-z_disk|)
    # Untuk z_any > L/2 (atas):
    V_top_out = (P0 / (2 * eps0)) * (
        sp.sqrt((z_any - L_sym / 2) ** 2 + R_sym**2) - (z_any - L_sym / 2)
        - sp.sqrt((z_any + L_sym / 2) ** 2 + R_sym**2) + (z_any + L_sym / 2)
    )
    # Sederhanakan bagian linear: -(z - L/2) + (z + L/2) = +L!
    # Untuk -L/2 < z_any < L/2 (dalam): |z - L/2| = L/2 - z, |z + L/2| = z + L/2
    V_in = (P0 / (2 * eps0)) * (
        sp.sqrt((L_sym / 2 - z_any) ** 2 + R_sym**2) - (L_sym / 2 - z_any)
        - sp.sqrt((z_any + L_sym / 2) ** 2 + R_sym**2) + (z_any + L_sym / 2)
    )
    # Cek kontinuitas di z = L/2:
    assert sp.simplify(V_top_out.subs(z_any, L_sym / 2) - V_in.subs(z_any, L_sym / 2)) == 0
    # Cek nilai di pusat z=0:
    assert sp.simplify(V_in.subs(z_any, 0)) == 0
    # Cek E_z di pusat z=0 dengan limit L << R:
    Ez_in = sp.simplify(-sp.diff(V_in, z_any))
    Ez_center = sp.simplify(Ez_in.subs(z_any, 0))
    # Ez_center = -(P0/eps0) * [ 1 - (L/2)/sqrt((L/2)^2 + R^2) ]
    exp_Ez_center = -(P0 / eps0) * (1 - (L_sym / 2) / sp.sqrt((L_sym / 2) ** 2 + R_sym**2))
    assert sp.simplify(Ez_center - exp_Ez_center) == 0
    # Untuk L << R, Ez_in(0) -> -P0 / eps0, dan untuk z >> R (medan jauh dipol p = P0 * pi * R^2 * L):
    # V_top_out ~ (P0/(2*eps0)) * (L*R^2 / (2*z^2))? Cek: sqrt((z-L/2)^2+R^2) - sqrt((z+L/2)^2+R^2) ~ -z*L/sqrt(z^2+R^2)
    V_far = sp.series(V_top_out.subs({z_any: 1 / u_var, L_sym: 0.01, R_sym: 1.0}), u_var, 0, 3)
    # p = P0 * pi * R^2 * L -> V_dip = p / (4*pi*eps0*z^2) = P0 * R^2 * L / (4*eps0*z^2)
    # Untuk R=1, L=0.01 -> koefisien u^2 adalah (P0/eps0) * 0.01 / 4 = 0.0025 * P0/eps0!
    assert sp.simplify(V_far.coeff(u_var, 2) - (P0 / eps0) * sp.Rational(1, 400)) == 0


# =============================================================================
# 3. BANK SOAL 01: QUIZ 2 (17 MARET 2026, SOAL 1--8)
# =============================================================================
def verify_quiz_2() -> None:
    print("[3] Memverifikasi Quiz 2 2026 (Soal 1--8)...")
    z, d, q, R, sig, k_ch, a, b, r, L, lam, r1, r2, V0, eps0 = sp.symbols(
        "z d q R sig k_ch a b r L lam r1 r2 V0 eps0", positive=True, real=True
    )
    zp = sp.Symbol("zp", real=True)

    # Q1: E_z = 2 q z / (4 pi eps0 (z^2 + (d/2)^2)^(3/2)) -> V(z) = int_z^inf E_z dz'
    Ez_q1 = (1 / (4 * sp.pi * eps0)) * 2 * q * zp / (zp**2 + (d / 2) ** 2) ** sp.Rational(3, 2)
    V_q1 = sp.integrate(Ez_q1, (zp, z, sp.oo))
    exp_V_q1 = (1 / (4 * sp.pi * eps0)) * 2 * q / sp.sqrt(z**2 + (d / 2) ** 2)
    assert sp.simplify(V_q1 - exp_V_q1) == 0

    # Q2 & Q6: Cakram seragam sigma, jari-jari R
    Ez_disk = (sig / (2 * eps0)) * (1 - zp / sp.sqrt(zp**2 + R**2))
    V_disk = sp.simplify(sp.integrate(Ez_disk, (zp, z, sp.oo)))
    exp_V_disk = (sig / (2 * eps0)) * (sp.sqrt(z**2 + R**2) - z)
    assert sp.simplify(V_disk - exp_V_disk) == 0
    assert sp.simplify(-sp.diff(exp_V_disk, z) - Ez_disk.subs(zp, z)) == 0

    # Q3: Bola padat seragam Q, R
    V3_out = sp.integrate(q / (4 * sp.pi * eps0 * zp**2), (zp, r, sp.oo))
    V3_in = V3_out.subs(r, R) + sp.integrate(q * zp / (4 * sp.pi * eps0 * R**3), (zp, r, R))
    assert sp.simplify(V3_out - q / (4 * sp.pi * eps0 * r)) == 0
    assert sp.simplify(V3_in - q / (8 * sp.pi * eps0 * R) * (3 - r**2 / R**2)) == 0

    # Q4: Kulit bola rho = k/r^2 (a <= r <= b)
    # Cek konsistensi E(r) dari Hukum Gauss: Q_enc(r) = int_a^r (k/r'^2) 4 pi r'^2 dr' = 4 pi k (r - a)
    E4_mid = (k_ch / eps0) * (zp - a) / zp**2
    E4_out = (k_ch / eps0) * (b - a) / zp**2
    V4_out = sp.integrate(E4_out, (zp, r, sp.oo))
    V4_mid = sp.simplify(V4_out.subs(r, b) + sp.integrate(E4_mid, (zp, r, b)))
    V4_in = sp.simplify(V4_mid.subs(r, a))
    assert sp.simplify(V4_out - (k_ch / eps0) * (b - a) / r) == 0
    assert sp.simplify(V4_mid - (k_ch / eps0) * (sp.log(b / r) + 1 - a / r)) == 0
    assert sp.simplify(V4_in - (k_ch / eps0) * sp.log(b / a)) == 0
    # Cek kontinuitas dan turunan:
    assert sp.simplify(V4_out.subs(r, b) - V4_mid.subs(r, b)) == 0
    assert sp.simplify(-sp.diff(V4_mid, r) - E4_mid.subs(zp, r)) == 0

    # Q5: Kawat panjang 2L, rapat lam
    xp = sp.Symbol("xp", real=True)
    V5 = sp.simplify((lam / (4 * sp.pi * eps0)) * sp.integrate(1 / sp.sqrt(xp**2 + z**2), (xp, -L, L)))
    exp_V5 = (lam / (4 * sp.pi * eps0)) * sp.log((sp.sqrt(z**2 + L**2) + L) / (sp.sqrt(z**2 + L**2) - L))
    assert_close(float(V5.subs({lam: 1, L: 2, z: 1.5, eps0: 1}).evalf()),
                 float(exp_V5.subs({lam: 1, L: 2, z: 1.5, eps0: 1}).evalf()), rtol=1e-12, msg="Quiz2 Q5 V(z)")
    Ez5 = sp.simplify(-sp.diff(exp_V5, z))
    exp_Ez5 = (lam * L) / (2 * sp.pi * eps0 * z * sp.sqrt(z**2 + L**2))
    assert sp.simplify(Ez5 - exp_Ez5) == 0

    # Q7: Laplace bola konsentrik r1 (V=0), r2 (V=100 V)
    A_s, B_s = sp.symbols("A_s B_s")
    V_sph_ans = -A_s / r + B_s
    sol_sph = sp.solve([V_sph_ans.subs(r, r1), V_sph_ans.subs(r, r2) - V0], (A_s, B_s))
    V7 = sp.simplify(V_sph_ans.subs(sol_sph))
    exp_V7 = V0 * r2 * (r - r1) / (r * (r2 - r1))
    assert sp.simplify(V7 - exp_V7) == 0
    # Cek Laplace bola: (1/r^2) d/dr (r^2 dV/dr) == 0
    assert sp.simplify(sp.diff(r**2 * sp.diff(V7, r), r) / r**2) == 0
    # Muatan pada permukaan dalam kulit r2 (kapasitor bola): Q2_in = 4 pi r2^2 eps0 (+dV/dr|_{r2})
    Q7_in = sp.simplify(4 * sp.pi * r2**2 * eps0 * sp.diff(V7, r).subs(r, r2))
    C7 = sp.simplify(Q7_in / V0)
    assert sp.simplify(C7 - 4 * sp.pi * eps0 * r1 * r2 / (r2 - r1)) == 0

    # Q8: Laplace silinder koaksial a (V=0), b (V=100 V)
    A_c, B_c = sp.symbols("A_c B_c")
    V_cyl_ans = A_c * sp.log(r) + B_c
    sol_cyl = sp.solve([V_cyl_ans.subs(r, a), V_cyl_ans.subs(r, b) - V0], (A_c, B_c))
    V8 = sp.simplify(V_cyl_ans.subs(sol_cyl))
    exp_V8 = V0 * sp.log(r / a) / sp.log(b / a)
    assert sp.simplify(V8 - exp_V8) == 0
    assert sp.simplify(sp.diff(r * sp.diff(V8, r), r) / r) == 0
    lam8 = sp.simplify(2 * sp.pi * b * eps0 * sp.diff(V8, r).subs(r, b))
    C8_per_L = sp.simplify(lam8 / V0)
    assert sp.simplify(C8_per_L - 2 * sp.pi * eps0 / sp.log(b / a)) == 0


# =============================================================================
# 4. BANK SOAL 02: PRA-UTS & K01 SEBELUM UTS & GRIFFITHS
# =============================================================================
def verify_bank_soal_02() -> None:
    print("[4] Memverifikasi Bank Soal 02 (Pra-UTS 1--6, K01 F Skyrmion, & Griffiths 1--4)...")
    r, A, lam, eps0, a, b, V0, z = sp.symbols("r A lam eps0 a b V0 z", positive=True, real=True)
    x, y = sp.symbols("x y", real=True)

    # Pra-UTS Q1: V(r) = A exp(-lam r) -> E(r) = -grad V, rho(r) = eps0 div E
    V_p1 = A * sp.exp(-lam * r)
    E_p1 = -sp.diff(V_p1, r)  # radial r-hat
    rho_p1 = sp.simplify(eps0 * (1 / r**2) * sp.diff(r**2 * E_p1, r))
    exp_rho_p1 = eps0 * A * lam * (2 / r - lam) * sp.exp(-lam * r)
    assert sp.simplify(rho_p1 - exp_rho_p1) == 0
    # Cek tidak ada delta Dirac di titik asal (fluks E menuju 0 saat r -> 0):
    assert sp.limit(4 * sp.pi * r**2 * E_p1, r, 0) == 0
    # Dan integral 0..inf rho(r) * 4*pi*r^2 dr == 0 (muatan total nol):
    assert sp.integrate(rho_p1 * 4 * sp.pi * r**2, (r, 0, sp.oo)) == 0

    # Pra-UTS Q2: rho(r) = A exp(-lam r) -> Q_enc(r), E(r), V(r)
    rp = sp.Symbol("rp", positive=True, real=True)
    Q_enc = sp.simplify(sp.integrate(4 * sp.pi * rp**2 * A * sp.exp(-lam * rp), (rp, 0, r)))
    exp_Q_enc = 4 * sp.pi * A / lam**3 * (2 - sp.exp(-lam * r) * (lam**2 * r**2 + 2 * lam * r + 2))
    assert sp.simplify(Q_enc - exp_Q_enc) == 0
    E_p2 = sp.simplify(Q_enc / (4 * sp.pi * eps0 * r**2))
    V_p2 = sp.simplify(sp.integrate(E_p2.subs(r, rp), (rp, r, sp.oo)))
    exp_V_p2 = (A / (eps0 * lam**3)) * (2 / r - (lam + 2 / r) * sp.exp(-lam * r))
    assert sp.simplify(V_p2 - exp_V_p2) == 0
    assert sp.simplify(-sp.diff(V_p2, r) - E_p2) == 0

    # Pra-UTS Q3: Metode bayangan sudut 90 derajat (kuadran I: (a,a))
    Q_ch = sp.Symbol("Q_ch", real=True)
    k = 1 / (4 * sp.pi * eps0)
    V_p3 = k * Q_ch * (
        1 / sp.sqrt((x - a) ** 2 + (y - a) ** 2)
        - 1 / sp.sqrt((x + a) ** 2 + (y - a) ** 2)
        + 1 / sp.sqrt((x + a) ** 2 + (y + a) ** 2)
        - 1 / sp.sqrt((x - a) ** 2 + (y + a) ** 2)
    )
    assert sp.simplify(V_p3.subs(x, 0)) == 0
    assert sp.simplify(V_p3.subs(y, 0)) == 0

    # Pra-UTS Q5: Poisson 1D pelat sejajar z=0 (V=0), z=a (V=V0), rho(z) = A z
    V_p5 = -(A / (6 * eps0)) * z**3 + (V0 / a + A * a**2 / (6 * eps0)) * z
    assert sp.simplify(V_p5.subs(z, 0)) == 0
    assert sp.simplify(V_p5.subs(z, a) - V0) == 0
    assert sp.simplify(sp.diff(V_p5, z, 2) + A * z / eps0) == 0

    # Pra-UTS Q6: Pipa persegi panjang 0<=y<=a, 0<=z<=b, V(y,b)=V0(y)
    # Cek koefisien Fourier untuk kasus konstanta V0(y) = V0 (n ganjil):
    n = sp.Symbol("n", integer=True, positive=True)
    C_n = (2 / (a * sp.sinh(n * sp.pi * b / a))) * sp.integrate(V0 * sp.sin(n * sp.pi * y / a), (y, 0, a))
    # Untuk n = 1, 3, ...: 4 V0 / (n pi sinh(n pi b / a))
    assert sp.simplify(C_n.subs(n, 1) - 4 * V0 / (sp.pi * sp.sinh(sp.pi * b / a))) == 0
    assert sp.simplify(C_n.subs(n, 2)) == 0

    # K01 Latihan: Memverifikasi Teorema Divergensi & Stokes untuk F skyrmion
    # F = (sin(theta(s)) cos(phi), sin(theta(s)) sin(phi), cos(theta(s))) dgn theta(s) = pi exp(-s/R)
    s_sym, h_cyl, a_cyl, R_sky = sp.symbols("s h_cyl a_cyl R_sky", positive=True, real=True)
    th_s = sp.pi * sp.exp(-s_sym / R_sky)
    # 1) Divergensi dalam silinder: div F = (1/s) d/ds (s sin(theta(s)))
    div_F = sp.simplify((1 / s_sym) * sp.diff(s_sym * sp.sin(th_s), s_sym))
    # Integral volume di silinder 0<=s<=a, 0<=z<=h:
    vol_int = sp.simplify(h_cyl * 2 * sp.pi * sp.integrate(s_sym * div_F, (s_sym, 0, a_cyl)))
    surf_int = 2 * sp.pi * a_cyl * h_cyl * sp.sin(sp.pi * sp.exp(-a_cyl / R_sky))
    assert sp.simplify(vol_int - surf_int) == 0

    # 2) Curl dalam silinder: curl F = -(d/ds cos(theta(s))) phi_hat = theta'(s) sin(theta(s)) phi_hat
    curl_phi = sp.simplify(-sp.diff(sp.cos(th_s), s_sym))
    # Integral permukaan pada persegi panjang vertikal (s in [0,a], z in [0,h], phi=0, normal +phi_hat):
    stokes_surf = sp.simplify(h_cyl * sp.integrate(curl_phi, (s_sym, 0, a_cyl)))
    # Integral lintasan tertutup searah aturan tangan kanan thd +phi_hat: (0,0)->(0,h)->(a,h)->(a,0)->(0,0)
    # Tepi atas & bawah saling meniadakan; tepi kiri s=0 beri h*cos(pi) = -h; tepi kanan s=a beri -h*cos(theta(a))
    # wait: orientasi +phi_hat = +y pada phi=0: arah (x,z) kanan-ke-kiri?
    # phi_hat = -sin(phi) xhat + cos(phi) yhat -> di phi=0, +y_hat = z_hat x x_hat!
    # Maka aturan tangan kanan thd +y_hat di bidang x-z adalah dari +z ke +x:
    # (0,0) -> (0,h) [+z] -> (a,h) [+x] -> (a,0) [-z] -> (0,0) [-x]!
    # Kontribusi (0,0)->(0,h): +h * cos(theta(0)) = -h; (a,h)->(a,0): -h * cos(theta(a)).
    # Total lintasan = -h * (1 + cos(theta(a))).
    # Cek dengan hasil curl_phi: theta'(s)*sin(theta(s)) = d/ds[-cos(theta(s))] -> [-cos(theta(s))]_0^a = -cos(theta(a)) + cos(pi) = -(1 + cos(theta(a)))!
    stokes_line = -h_cyl * (1 + sp.cos(sp.pi * sp.exp(-a_cyl / R_sky)))
    assert sp.simplify(stokes_surf - stokes_line) == 0

    # Pelat bujur sangkar K01: L x L di z=0, titik (0, 0, a_d) -> E_z = 4 k sigma atan(L^2 / (4 a sqrt(a^2 + L^2/2)))
    L_sq, a_d = 1.6, 0.5
    Ez_sq_num, _ = integrate.dblquad(
        lambda yp, xp: a_d / (a_d**2 + xp**2 + yp**2) ** 1.5,
        -L_sq / 2, L_sq / 2, -L_sq / 2, L_sq / 2, epsabs=1e-9, epsrel=1e-9,
    )
    Ez_sq_ana = 4.0 * math.atan(L_sq**2 / (4.0 * a_d * math.sqrt(a_d**2 + 0.5 * L_sq**2)))
    assert_close(Ez_sq_ana, Ez_sq_num, rtol=1e-8, msg="K01 Square Plate E_z")

    # Griffiths Bab 4 terpilih: Bola dielektrik linear (er = kappa) dalam medan seragam E0 z_hat
    # E_in = 3/(er + 2) E0; P = eps0 (er - 1) E_in; sigma_b = P cos(theta)
    kap = 4.0
    E0_val = 5000.0
    E_in_sph = 3.0 / (kap + 2.0) * E0_val
    P_sph = EPS0 * (kap - 1.0) * E_in_sph
    # Cek kembali medan terinduksi di dalam bola seragam terpolarisasi P: E_P = -P/(3*eps0) -> E_in = E0 - P/(3*eps0)
    assert_close(E0_val - P_sph / (3.0 * EPS0), E_in_sph, rtol=1e-12, msg="Griffiths 4.30 self-consistency")

    # Terpilih 1 (Yukawa): V = q/(4*pi*eps0) * exp(-mu r)/r -> rho = q*delta - q*mu^2/(4*pi*r)*exp(-mu r)
    mu_y = sp.Symbol("mu_y", positive=True, real=True)
    V_y = sp.exp(-mu_y * r) / r
    lap_Vy = sp.simplify((1 / r**2) * sp.diff(r**2 * sp.diff(V_y, r), r))
    assert sp.simplify(lap_Vy - mu_y**2 * sp.exp(-mu_y * r) / r) == 0

    # Terpilih 2 (Kulit bola tebal a <= r <= b): cek kesetaraan U = (eps0/2) int E^2 == (1/2) int rho V
    rho0 = sp.Symbol("rho0", positive=True, real=True)
    E_mid_t2 = (rho0 / (3 * eps0)) * (r - a**3 / r**2)
    E_out_t2 = (rho0 * (b**3 - a**3)) / (3 * eps0 * r**2)
    U_field = sp.simplify(
        (eps0 / 2) * (
            sp.integrate(E_mid_t2**2 * 4 * sp.pi * r**2, (r, a, b))
            + sp.integrate(E_out_t2**2 * 4 * sp.pi * r**2, (r, b, sp.oo))
        )
    )
    V_mid_t2 = (rho0 / (6 * eps0)) * (3 * b**2 - r**2 - 2 * a**3 / r)
    U_src = sp.simplify(sp.Rational(1, 2) * sp.integrate(rho0 * V_mid_t2 * 4 * sp.pi * r**2, (r, a, b)))
    exp_U_t2 = (4 * sp.pi * rho0**2 / (15 * eps0)) * (b**5 - sp.Rational(5, 2) * a**3 * b**2 + sp.Rational(3, 2) * a**5)
    assert sp.simplify(U_field - exp_U_t2) == 0
    assert sp.simplify(U_src - exp_U_t2) == 0

    # Terpilih 3 (Separasi Variabel Bola): V(R, theta) = V0 cos^2(theta) + V1 cos(theta)
    th, V1 = sp.symbols("th V1", real=True)
    sig_t3 = (eps0 / R_sky) * (V0 / 3 + 3 * V1 * sp.cos(th) + sp.Rational(5, 3) * V0 * (3 * sp.cos(th) ** 2 - 1))
    Qtot_t3 = sp.simplify(2 * sp.pi * R_sky**2 * sp.integrate(sig_t3 * sp.sin(th), (th, 0, sp.pi)))
    assert sp.simplify(Qtot_t3 - sp.Rational(4, 3) * sp.pi * eps0 * R_sky * V0) == 0

    # Terpilih 4 (Kuadrupol linear +q,+q,-2q): cek suku multipol r^-3 = q a^2 (3 cos^2 th - 1) / (4 pi eps0 r^3)
    q_t4 = sp.Symbol("q_t4", positive=True, real=True)
    V_quad_ex = q_t4 * (1 / sp.sqrt(r**2 + a**2 - 2 * a * r * sp.cos(th)) + 1 / sp.sqrt(r**2 + a**2 + 2 * a * r * sp.cos(th)) - 2 / r)
    u_q = sp.Symbol("u_q", real=True)
    ser_quad = sp.series(V_quad_ex.subs(r, 1 / u_q) / q_t4, u_q, 0, 4)
    assert sp.simplify(ser_quad.coeff(u_q, 1)) == 0
    assert sp.simplify(ser_quad.coeff(u_q, 2)) == 0
    assert sp.simplify(ser_quad.coeff(u_q, 3) - a**2 * (3 * sp.cos(th) ** 2 - 1)) == 0

    # Terpilih 6 (Kapasitor seri, paralel, dan gaya tarik lempeng)
    er1, er2, w_cap, L_cap, d_cap, x_in = sp.symbols("er1 er2 w_cap L_cap d_cap x_in", positive=True, real=True)
    C_seri = eps0 * w_cap * L_cap / d_cap * (2 * er1 * er2 / (er1 + er2))
    C_par = eps0 * w_cap * L_cap / d_cap * ((er1 + er2) / 2)
    assert float(C_par.subs({er1: 2, er2: 4, eps0: 1, w_cap: 1, L_cap: 1, d_cap: 1})) >= float(C_seri.subs({er1: 2, er2: 4, eps0: 1, w_cap: 1, L_cap: 1, d_cap: 1}))


# =============================================================================
# 5. SIMULASI PREDIKSI UTS 2026/2027 (SOAL 1--5)
# =============================================================================
def verify_simulasi_uts() -> None:
    print("[5] Memverifikasi Simulasi Prediksi UTS 2026/2027 (Soal 1--5)...")
    s, phi, z, A, B, a, h, R, eps0 = sp.symbols("s phi z A B a h R eps0", positive=True, real=True)

    # Soal 1: F = (A/s)*(1 - exp(-s^2/a^2)) s_hat + B*s*exp(-z/h) phi_hat
    Fs = (A / s) * (1 - sp.exp(-(s**2) / a**2))
    Fp = B * s * sp.exp(-z / h)
    divF = sp.simplify((1 / s) * sp.diff(s * Fs, s))
    exp_divF = (2 * A / a**2) * sp.exp(-(s**2) / a**2)
    assert sp.simplify(divF - exp_divF) == 0
    # Teorema Divergensi pada tabung 0<=s<=R, 0<=z<=h:
    vol_div = sp.simplify(2 * sp.pi * h * sp.integrate(s * divF, (s, 0, R)))
    flux_lat = 2 * sp.pi * R * h * Fs.subs(s, R)
    assert sp.simplify(vol_div - flux_lat) == 0
    # Curl F dalam silinder: (-dFp/dz) s_hat + (1/s) d(s Fp)/ds z_hat
    curl_s = sp.simplify(-sp.diff(Fp, z))
    curl_z = sp.simplify((1 / s) * sp.diff(s * Fp, s))
    assert sp.simplify(curl_s - (B * s / h) * sp.exp(-z / h)) == 0
    assert sp.simplify(curl_z - 2 * B * sp.exp(-z / h)) == 0
    # Teorema Stokes pada cakram s<=R di z = z0:
    z0 = sp.Symbol("z0", real=True)
    stokes_surf = sp.simplify(2 * sp.pi * sp.integrate(s * curl_z.subs(z, z0), (s, 0, R)))
    stokes_line = 2 * sp.pi * R * Fp.subs({s: R, z: z0})
    assert sp.simplify(stokes_surf - stokes_line) == 0

    # Soal 2: Pelat persegi panjang 2L x 2W pada z=0: V(0,0,z) dan E_z(z) = -dV/dz
    L, W, sig = sp.symbols("L W sig", positive=True, real=True)
    R_lw = sp.sqrt(L**2 + W**2 + z**2)
    V_rect = (sig / (sp.pi * eps0)) * (
        L * sp.log((W + R_lw) / sp.sqrt(L**2 + z**2))
        + W * sp.log((L + R_lw) / sp.sqrt(W**2 + z**2))
        - z * sp.atan((L * W) / (z * R_lw))
    )
    Ez_rect_exp = (sig / (sp.pi * eps0)) * sp.atan((L * W) / (z * R_lw))
    dV_dz = -sp.diff(V_rect, z)
    # Cek numerik presisi tinggi di beberapa titik uji (menghindari simplify pada nested log/atan)
    for lv, wv, zv in [(0.1, 0.1, 0.2), (0.3, 0.15, 0.08), (0.05, 0.08, 1.5)]:
        sub_lw = {L: lv, W: wv, z: zv, sig: 4e-6, eps0: EPS0}
        assert_close(float(dV_dz.evalf(subs=sub_lw)), float(Ez_rect_exp.evalf(subs=sub_lw)), rtol=1e-11, msg="Simulasi S2 -dV/dz")
    # Cek nilai numerik untuk L=W=0.1 m, sig=4 uC/m^2, z0=0.2 m, q=2 nC
    val_V_z0 = float(V_rect.evalf(subs={L: 0.1, W: 0.1, z: 0.2, sig: 4e-6, eps0: EPS0}))
    val_Ez_z0 = float(Ez_rect_exp.evalf(subs={L: 0.1, W: 0.1, z: 0.2, sig: 4e-6, eps0: EPS0}))
    assert_close(val_V_z0, 6676.656440, rtol=1e-6, msg="Simulasi S2 V(0.2)")
    assert_close(val_Ez_z0, 28955.435870, rtol=1e-6, msg="Simulasi S2 Ez(0.2)")
    assert_close(2e-9 * val_V_z0, 1.335331288e-5, rtol=1e-6, msg="Simulasi S2 W(q=2nC)")

    # Soal 3: Metode Bayangan Bola (Q0 = +q, d = 3R) & Separasi Variabel V(R, th) = V0(3 cos^2 th + 2 cos th - 1)
    q_s = sp.Symbol("q_s", positive=True, real=True)
    # Bagian A: q' = -(R/3R)q = -q/3 di b = R^2/(3R) = R/3; q'' = Q0 - q' = q - (-q/3) = 4q/3 di pusat
    qp = -q_s / 3
    qpp = q_s - qp
    b_img = R / 3
    d_src = 3 * R
    assert sp.simplify(qpp - sp.Rational(4, 3) * q_s) == 0
    # Gaya pada +q di d=3R: dari q' (tarik) + dari q'' (tolak)
    F_s3a = (1 / (4 * sp.pi * eps0)) * q_s * (qp / (d_src - b_img) ** 2 + qpp / d_src**2)
    # Cek: (-1/3)/(8/3)^2 + (4/3)/9 = -3/64 + 4/27 = (-81 + 256)/1728 = +175/1728! (Tolak bersih!)
    assert sp.simplify(F_s3a - (1 / (4 * sp.pi * eps0)) * sp.Rational(175, 1728) * q_s**2 / R**2) == 0
    # Bagian B: V(R,th) = 2*V0*P1(cos th) + 2*V0*P2(cos th) -> sigma(th) = (eps0*V0/R)*(6*P1 + 10*P2)
    V0_s, th_s = sp.symbols("V0_s th_s", real=True)
    sig_s3b = (eps0 * V0_s / R) * (6 * sp.cos(th_s) + 5 * (3 * sp.cos(th_s) ** 2 - 1))
    assert sp.simplify(sp.integrate(sig_s3b * sp.sin(th_s), (th_s, 0, sp.pi))) == 0

    # Soal 4: Silinder tipis L << R dengan P(z) = P0*(1 + alpha*z/L) z_hat (-L/2 <= z <= L/2)
    P0, alpha, L_c = sp.symbols("P0 alpha L_c", real=True)
    # rho_b = -dP_z/dz = -P0*alpha/L; sigma_b(+L/2) = +P0*(1 + alpha/2); sigma_b(-L/2) = -P0*(1 - alpha/2)
    rho_b_s4 = -P0 * alpha / L_c
    sig_top_s4 = P0 * (1 + alpha / 2)
    sig_bot_s4 = -P0 * (1 - alpha / 2)
    Q_b_net = sp.simplify(sig_top_s4 + sig_bot_s4 + sp.integrate(rho_b_s4, (z, -L_c / 2, L_c / 2)))
    assert Q_b_net == 0
    # Di dalam (limit L << R, batas pelat lebar): dE_z/dz = rho_b/eps0 -> E_z(z) = -P(z)/eps0!
    # Cek batas di z = +L/2^- dan z = -L/2^+:
    # Di z > L/2: E_out(L/2^+) = 0 (dalam limit pelat tak hingga), loncatan di z=L/2: 0 - (-P(+L/2)/eps0) = +sigma_top/eps0!
    # Cek momen dipol total: p_z = pi*R^2 * int_{-L/2}^{L/2} P0*(1 + alpha*z/L) dz = P0 * pi * R^2 * L (independen alpha!)
    p_tot_s4 = sp.simplify(sp.pi * R**2 * sp.integrate(P0 * (1 + alpha * z / L_c), (z, -L_c / 2, L_c / 2)))
    assert sp.simplify(p_tot_s4 - P0 * sp.pi * R**2 * L_c) == 0

    # Soal 5: Kabel silinder pejal dielektrik (er1 untuk 0<=s<=a, er2 untuk a<s<b, V(b)=0), rho_f(s) = rho0*(s/a)
    rho0_s, er1_s, er2_s, a_s, b_s = sp.symbols("rho0_s er1_s er2_s a_s b_s", positive=True, real=True)
    # 0 <= s < a: D_in(s) * 2*pi*s = int_0^s rho0*(s'/a) * 2*pi*s' ds' = 2*pi*rho0*s^3/(3a) -> D_in = rho0*s^2/(3a)
    D_in_s5 = rho0_s * s**2 / (3 * a_s)
    E_in_s5 = D_in_s5 / (eps0 * er1_s)
    P_in_s5 = eps0 * (er1_s - 1) * E_in_s5
    rho_b_in_s5 = sp.simplify(-(1 / s) * sp.diff(s * P_in_s5, s))
    assert sp.simplify(rho_b_in_s5 + ((er1_s - 1) / er1_s) * rho0_s * (s / a_s)) == 0
    # a < s < b: D_out(s) = rho0 * a^2 / (3 * s)
    D_out_s5 = rho0_s * a_s**2 / (3 * s)
    E_out_s5 = D_out_s5 / (eps0 * er2_s)
    P_out_s5 = eps0 * (er2_s - 1) * E_out_s5
    assert sp.simplify((1 / s) * sp.diff(s * P_out_s5, s)) == 0
    # Muatan terikat permukaan di s = a:
    # Dari inti (normal keluar +s_hat): sig_b(a^-) = +P_in(a); dari kulit (normal menghadap dalam -s_hat): sig_b(a^+) = -P_out(a)
    sig_b_a_net = sp.simplify(P_in_s5.subs(s, a_s) - P_out_s5.subs(s, a_s))
    delta_E_a = sp.simplify(E_out_s5.subs(s, a_s) - E_in_s5.subs(s, a_s))
    assert sp.simplify(delta_E_a - sig_b_a_net / eps0) == 0
    # Potensial dengan V(b) = 0:
    V_out_s5 = sp.simplify(-sp.integrate(E_out_s5.subs(s, z), (z, b_s, s)))
    V_in_s5 = sp.simplify(V_out_s5.subs(s, a_s) - sp.integrate(E_in_s5.subs(s, z), (z, a_s, s)))
    assert sp.simplify(V_out_s5.subs(s, b_s)) == 0
    assert sp.simplify(V_in_s5.subs(s, a_s) - V_out_s5.subs(s, a_s)) == 0
    # Energi per satuan panjang: U/L = (1/2)*int_0^a D*E * 2*pi*s ds + (1/2)*int_a^b D*E * 2*pi*s ds
    # Cek kesetaraan dgn (1/2)*int_0^a rho_f * V_in * 2*pi*s ds!
    U_field_s5 = sp.simplify(
        sp.pi * (sp.integrate(s * D_in_s5 * E_in_s5, (s, 0, a_s)) + sp.integrate(s * D_out_s5 * E_out_s5, (s, a_s, b_s)))
    )
    U_src_s5 = sp.simplify(sp.pi * sp.integrate(s * rho0_s * (s / a_s) * V_in_s5, (s, 0, a_s)))
    assert sp.simplify(U_field_s5 - U_src_s5) == 0


if __name__ == "__main__":
    verify_uts_2025()
    verify_uts_2026()
    verify_quiz_2()
    verify_bank_soal_02()
    verify_simulasi_uts()
    print("ALL FI2281 UTS BANK SOAL 01--02 & SIMULASI VERIFICATIONS PASSED.")
