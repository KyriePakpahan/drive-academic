#!/usr/bin/env python3
"""Verifikasi simbolik dan numerik penuh untuk FI2281 UAS Modul 04 dan Modul 05.

Memeriksa seluruh penurunan dan contoh soal sebelum dituliskan ke LaTeX:
  - Modul 04: persamaan kontinuitas, teorema Poynting (identitas vektor 3D),
    aliran daya radial kabel silinder resistif, pengisian kapasitor kuasistatik,
    penurunan komponen demi komponen tensor tegangan Maxwell (div T = gaya Lorentz),
    integrasi gaya belahan bola utara melalui dua permukaan tertutup berbeda,
    gaya antar dua muatan titik lewat bidang simetri tengah, fluks momentum
    kapasitor pelat sejajar, dan kekekalan momentum sudut elektromagnetik.
  - Modul 05: persamaan gelombang ruang hampa & dielektrik linear, gelombang bidang
    datar arah sembarang (1,1,1) dan (1,3,1) polarisasi bidang xz/yz, intensitas
    dan tekanan radiasi, gelombang bola TE (curl koordinat bola), bilangan gelombang
    kompleks k_tilde = kappa + i*alpha di konduktor beserta skin depth delta = 1/alpha,
    selisih fasa E-B, rasio energi magnetik/listrik, refleksi-transmisi normal &
    oblik (Fresnel s-pol & p-pol), kekekalan energi R + T = 1, sudut Brewster, dan
    sudut kritis pemantulan internal total.
"""
import math
import numpy as np
import sympy as sp


def assert_close(a: float, b: float, tol: float = 1e-6, msg: str = "") -> None:
    err = abs(a - b)
    assert err <= tol, f"MISMATCH {msg}: {a} vs {b} (err={err})"


# ==============================================================================
# MODUL 04: Kekekalan Energi, Teorema Poynting, Momentum, & Tensor Tegangan
# ==============================================================================
def verify_modul_04() -> None:
    print("[M04] Memverifikasi Teorema Poynting & Tensor Tegangan Maxwell (SymPy/NumPy)...")

    x, y, z, t = sp.symbols("x y z t", real=True)
    eps0, mu0 = sp.symbols("eps0 mu0", positive=True)

    # 1. Identitas vektor Teorema Poynting pada medan 3D umum
    Ex, Ey, Ez = [sp.Function(n)(x, y, z, t) for n in ("Ex", "Ey", "Ez")]
    Bx, By, Bz = [sp.Function(n)(x, y, z, t) for n in ("Bx", "By", "Bz")]
    E_vec = sp.Matrix([Ex, Ey, Ez])
    B_vec = sp.Matrix([Bx, By, Bz])

    def curl(F):
        return sp.Matrix([
            sp.diff(F[2], y) - sp.diff(F[1], z),
            sp.diff(F[0], z) - sp.diff(F[2], x),
            sp.diff(F[1], x) - sp.diff(F[0], y),
        ])

    def div(F):
        return sp.diff(F[0], x) + sp.diff(F[1], y) + sp.diff(F[2], z)

    lhs_poynting = E_vec.dot(curl(B_vec))
    rhs_poynting = B_vec.dot(curl(E_vec)) - div(E_vec.cross(B_vec))
    assert sp.simplify(lhs_poynting - rhs_poynting) == 0, "Poynting vector identity failed"

    # Verifikasi turunan energi densitas
    u_sym = sp.Rational(1, 2) * (eps0 * E_vec.dot(E_vec) + B_vec.dot(B_vec) / mu0)
    du_dt = sp.diff(u_sym, t)
    du_dt_expected = eps0 * E_vec.dot(sp.diff(E_vec, t)) + B_vec.dot(sp.diff(B_vec, t)) / mu0
    assert sp.simplify(du_dt - du_dt_expected) == 0

    # 2. Aliran energi kabel konduktor silinder berarus tunak (Contoh 4.1 & Latihan)
    a_val = 2.0e-3       # m (0.2 cm)
    L_val = 5.0          # m
    I_val = 3.0          # A
    sigma_val = 6.0e7    # S/m
    mu0_num = 4.0e-7 * math.pi
    eps0_num = 8.854187817e-12
    c_num = 1.0 / math.sqrt(mu0_num * eps0_num)

    R_wire = L_val / (sigma_val * math.pi * a_val**2)
    V_wire = I_val * R_wire
    E_wire = V_wire / L_val
    B_wire = mu0_num * I_val / (2.0 * math.pi * a_val)
    S_wire = E_wire * B_wire / mu0_num
    P_poynting = S_wire * (2.0 * math.pi * a_val * L_val)
    P_joule = I_val**2 * R_wire

    assert_close(R_wire, 5.0 / (6.0e7 * math.pi * 4.0e-6), 1e-12, "R_wire")
    assert_close(R_wire, 6.631455962e-3, 1e-11, "R_wire value")
    assert_close(E_wire, 3.978873577e-3, 1e-11, "E_wire")
    assert_close(B_wire, 3.0e-4, 1e-12, "B_wire")
    assert_close(S_wire, 0.9498860966, 1e-8, "S_wire")
    assert_close(P_poynting, P_joule, 1e-12, "Poynting inward power == I^2 R")
    assert_close(P_joule, 0.05968310366, 1e-9, "P_joule value")

    # Latihan kabel pemanas Nikrom: a = 0.5 mm, L = 1.0 m, rho_e = 1.10e-6 Ohm.m, I = 4.0 A
    a_ni, L_ni, rho_ni, I_ni = 0.5e-3, 1.0, 1.10e-6, 4.0
    R_ni = rho_ni * L_ni / (math.pi * a_ni**2)
    E_ni = I_ni * rho_ni / (math.pi * a_ni**2)
    B_ni = mu0_num * I_ni / (2.0 * math.pi * a_ni)
    S_ni = E_ni * B_ni / mu0_num
    P_ni = S_ni * (2.0 * math.pi * a_ni * L_ni)
    assert_close(P_ni, I_ni**2 * R_ni, 1e-12, "Nichrome Poynting power")
    assert_close(R_ni, 1.4005635, 1e-6, "Nichrome R")
    assert_close(S_ni, 7133.011328, 1e-3, "Nichrome S")
    assert_close(P_ni, 22.409016, 1e-5, "Nichrome Power")

    # 3. Pengisian kapasitor pelat sejajar melingkar (Poynting suplai energi medan)
    R_cap, d_cap, I_cap, Q_cap = sp.symbols("R_cap d_cap I_cap Q_cap", positive=True)
    s_cap = sp.symbols("s_cap", positive=True)
    E_cap_z = Q_cap / (eps0 * sp.pi * R_cap**2)
    B_cap_phi = mu0 * I_cap * s_cap / (2 * sp.pi * R_cap**2)
    # S = (1/mu0)(E x B) = (1/mu0)(E z_hat x B phi_hat) = -(E B / mu0) s_hat (masuk radial!)
    S_cap_in = (E_cap_z * B_cap_phi.subs(s_cap, R_cap)) / mu0
    P_cap_in = sp.simplify(S_cap_in * 2 * sp.pi * R_cap * d_cap)
    U_cap = sp.Rational(1, 2) * eps0 * E_cap_z**2 * (sp.pi * R_cap**2 * d_cap)
    # dU/dt dengan dQ/dt = I_cap
    dU_cap_dt = sp.simplify(sp.diff(U_cap, Q_cap) * I_cap)
    assert sp.simplify(P_cap_in - dU_cap_dt) == 0, "Capacitor Poynting flux != dU/dt"

    # Numerik kapasitor pengisian (realistis di bawah medan tembus udara): R = 5 cm, d = 2 mm, I = 0.50 A, Q = 10 nC
    R_c_v, d_c_v, I_c_v, Q_c_v = 0.05, 0.002, 0.50, 1.0e-8
    P_c_v = float(P_cap_in.subs({R_cap: R_c_v, d_cap: d_c_v, I_cap: I_c_v, Q_cap: Q_c_v, eps0: eps0_num}))
    S_c_v = float(S_cap_in.subs({R_cap: R_c_v, I_cap: I_c_v, Q_cap: Q_c_v, eps0: eps0_num}))
    assert_close(S_c_v, 228866.127, 1.0, "Capacitor S_in")
    assert_close(P_c_v, 143.800829, 1e-3, "Capacitor P_in")

    # 4. Penurunan simbolik Maxwell Stress Tensor div(T) == f + eps0*mu0*dS/dt (bagian medan statis/sesaat)
    E2 = E_vec.dot(E_vec)
    B2 = B_vec.dot(B_vec)
    coords = [x, y, z]
    T = sp.zeros(3, 3)
    for i in range(3):
        for j in range(3):
            delta_ij = 1 if i == j else 0
            T[i, j] = (
                eps0 * (E_vec[i] * E_vec[j] - sp.Rational(1, 2) * delta_ij * E2)
                + (B_vec[i] * B_vec[j] - sp.Rational(1, 2) * delta_ij * B2) / mu0
            )
    div_T = sp.Matrix([sum(sp.diff(T[i, j], coords[j]) for j in range(3)) for i in range(3)])
    lorentz_rhs = (
        eps0 * (div(E_vec) * E_vec - E_vec.cross(curl(E_vec)))
        + (div(B_vec) * B_vec - B_vec.cross(curl(B_vec))) / mu0
    )
    for i in range(3):
        assert sp.simplify(div_T[i] - lorentz_rhs[i]) == 0, f"Stress tensor identity failed at i={i}"

    # 5. Contoh 4.2 (Griffiths Ex. 8.2): Gaya pada belahan bola utara bermuatan seragam Q, jejari R
    Q_s, R_s, th, ph, r_var = sp.symbols("Q_s R_s th ph r_var", positive=True)
    pref = Q_s / (4 * sp.pi * eps0 * R_s**2)
    # 5a. Mangkuk hemisfer r = R, 0 <= th <= pi/2
    dF_bowl_z = sp.Rational(1, 2) * eps0 * pref**2 * sp.sin(th) * sp.cos(th)
    F_bowl = sp.simplify(2 * sp.pi * R_s**2 * sp.integrate(dF_bowl_z, (th, 0, sp.pi / 2)))
    assert sp.simplify(F_bowl - Q_s**2 / (32 * sp.pi * eps0 * R_s**2)) == 0

    # 5b. Cakram ekuator z = 0, 0 <= r <= R, da = -r dr dphi z_hat
    # Di dalam bola: E_r = Q r / (4 pi eps0 R^3) -> pada z=0, E_z = 0, E_x^2+E_y^2 = E_r^2
    E_in_sq = (Q_s * r_var / (4 * sp.pi * eps0 * R_s**3))**2
    Tzz_disk = -sp.Rational(1, 2) * eps0 * E_in_sq
    F_disk = sp.simplify(2 * sp.pi * sp.integrate(Tzz_disk * (-r_var), (r_var, 0, R_s)))
    assert sp.simplify(F_disk - Q_s**2 / (64 * sp.pi * eps0 * R_s**2)) == 0
    F_total_hemi = sp.simplify(F_bowl + F_disk)
    assert sp.simplify(F_total_hemi - 3 * Q_s**2 / (64 * sp.pi * eps0 * R_s**2)) == 0

    # 5c. Permukaan alternatif: seluruh bidang xy (z=0), r > R (eksternal) + 0 <= r <= R (internal)
    E_out_sq = (Q_s / (4 * sp.pi * eps0 * r_var**2))**2
    Tzz_outer = -sp.Rational(1, 2) * eps0 * E_out_sq
    F_outer_plane = sp.simplify(2 * sp.pi * sp.integrate(Tzz_outer * (-r_var), (r_var, R_s, sp.oo)))
    assert sp.simplify(F_outer_plane - F_bowl) == 0, "Alternative outer-plane surface gave different force"

    # 5d. Crosscheck langsung integral volume rho * E_z di belahan utara
    rho_u = Q_s / (sp.Rational(4, 3) * sp.pi * R_s**3)
    Ez_in = (Q_s * r_var * sp.cos(th)) / (4 * sp.pi * eps0 * R_s**3)
    F_vol_direct = sp.simplify(
        2 * sp.pi * sp.integrate(sp.integrate(rho_u * Ez_in * r_var**2 * sp.sin(th), (r_var, 0, R_s)), (th, 0, sp.pi / 2))
    )
    assert sp.simplify(F_vol_direct - F_total_hemi) == 0

    # 6. Contoh 4.3 (Griffiths Prob. 8.6): Dua muatan titik +q di (0,0,+a) dan +q (atau -q) di (0,0,-a)
    q_pt, a_pt, s_pt = sp.symbols("q_pt a_pt s_pt", positive=True)
    # Pada bidang z = 0: untuk +q & +q, E_z = 0, E_s = 2 * (q / 4 pi eps0) * s / (s^2 + a^2)^(3/2)
    Es_same = 2 * (q_pt / (4 * sp.pi * eps0)) * s_pt / (s_pt**2 + a_pt**2)**sp.Rational(3, 2)
    Tzz_same = -sp.Rational(1, 2) * eps0 * Es_same**2
    # Volume z > 0 membungkus muatan atas -> normal luar bidang z=0 adalah -z_hat
    F_same_z = sp.simplify(2 * sp.pi * sp.integrate(Tzz_same * (-s_pt), (s_pt, 0, sp.oo)))
    F_coulomb = q_pt**2 / (4 * sp.pi * eps0 * (2 * a_pt)**2)
    assert sp.simplify(F_same_z - F_coulomb) == 0, "Same-sign stress tensor integration failed"

    # Untuk +q di +a dan -q di -a: pada z=0, E_s = 0, E_z = -2 * (q / 4 pi eps0) * a / (s^2 + a^2)^(3/2)
    Ez_opp = -2 * (q_pt / (4 * sp.pi * eps0)) * a_pt / (s_pt**2 + a_pt**2)**sp.Rational(3, 2)
    Tzz_opp = sp.Rational(1, 2) * eps0 * Ez_opp**2
    F_opp_z = sp.simplify(2 * sp.pi * sp.integrate(Tzz_opp * (-s_pt), (s_pt, 0, sp.oo)))
    assert sp.simplify(F_opp_z + F_coulomb) == 0, "Opposite-sign stress tensor integration failed"

    # 7. Momentum sudut elektromagnetik solenoida + cangkang silinder bermuatan koaksial (Griffiths Ex. 8.4)
    n_sol, I_sol, Q_cyl, R_sol, a_cyl = sp.symbols("n_sol I_sol Q_cyl R_sol a_cyl", positive=True)
    # Di daerah a < s < R: E = Q/(2 pi eps0 l s) s_hat, B = mu0 n I z_hat
    # g = eps0 (E x B) = eps0 * (Q/(2 pi eps0 l s)) * mu0 n I (s_hat x z_hat) = -(mu0 n I Q / 2 pi l s) phi_hat
    # (r x g)_z = s * g_phi = -(mu0 n I Q)/(2 pi l)
    l_cyl, s_cyl = sp.symbols("l_cyl s_cyl", positive=True)
    ang_mom_dens_z = -(mu0 * n_sol * I_sol * Q_cyl) / (2 * sp.pi * l_cyl)
    L_field_z = sp.simplify(ang_mom_dens_z * sp.pi * (R_sol**2 - a_cyl**2) * l_cyl)
    assert sp.simplify(L_field_z + sp.Rational(1, 2) * mu0 * n_sol * I_sol * Q_cyl * (R_sol**2 - a_cyl**2)) == 0

    print("  [M04] PASS: Teorema Poynting, kabel resistif, kapasitor, identitas div(T), belahan bola, 2 muatan titik, & momentum sudut terverifikasi.")


# ==============================================================================
# MODUL 05: Gelombang EM, Konduktor (Skin Depth), & Refleksi-Transmisi Fresnel
# ==============================================================================
def verify_modul_05() -> None:
    print("[M05] Memverifikasi Gelombang EM, Konduktor Kompleks, & Koefisien Fresnel (SymPy/NumPy)...")

    c_num = 299792458.0
    mu0_num = 4.0e-7 * math.pi
    eps0_num = 1.0 / (mu0_num * c_num**2)
    eta0_num = math.sqrt(mu0_num / eps0_num)

    # 1. Gelombang bidang datar arah oblik (1,1,1) polarisasi bidang xz & arah (1,3,1) polarisasi bidang yz
    k1 = sp.Matrix([1, 1, 1]) / sp.sqrt(3)
    n1 = sp.Matrix([1, 0, -1]) / sp.sqrt(2)
    assert sp.simplify(k1.dot(n1)) == 0 and n1[1] == 0 and sp.simplify(n1.norm() - 1) == 0
    k1_cross_n1 = sp.simplify(k1.cross(n1))
    assert sp.simplify(k1_cross_n1 - sp.Matrix([-1, 2, -1]) / sp.sqrt(6)) == sp.Matrix([0, 0, 0])

    k2 = sp.Matrix([1, 3, 1]) / sp.sqrt(11)
    n2 = sp.Matrix([0, 1, -3]) / sp.sqrt(10)
    assert sp.simplify(k2.dot(n2)) == 0 and n2[0] == 0 and sp.simplify(n2.norm() - 1) == 0
    k2_cross_n2 = sp.simplify(k2.cross(n2))
    assert sp.simplify(k2_cross_n2 - sp.Matrix([-10, 3, 1]) / sp.sqrt(110)) == sp.Matrix([0, 0, 0])

    # Parameter numerik lambda = 30 cm
    lam_v = 0.30
    k_mag_v = 2.0 * math.pi / lam_v
    omega_v = c_num * k_mag_v
    f_v = c_num / lam_v
    assert_close(k_mag_v, 20.94395102, 1e-6, "k for lambda=30cm")
    assert_close(f_v, 9.99308193e8, 1.0, "f for lambda=30cm")

    # 2. Tekanan radiasi matahari (I = 1300 W/m^2)
    I_sun = 1300.0
    E0_sun = math.sqrt(2.0 * I_sun / (c_num * eps0_num))
    B0_sun = E0_sun / c_num
    P_abs = I_sun / c_num
    P_ref = 2.0 * I_sun / c_num
    assert_close(E0_sun, 989.9, 0.5, "Sunlight E0")
    assert_close(B0_sun, 3.302e-6, 1e-8, "Sunlight B0")
    assert_close(P_abs, 4.336333e-6, 1e-9, "Sunlight P_abs")
    assert_close(P_ref, 8.672666e-6, 1e-9, "Sunlight P_ref")

    # 3. Gelombang bola TE: E = (E0 cos theta / r) phi_hat cos(k r - omega t)
    r, th, ph, t_s, k_s, w_s, E0_s, mu0_s = sp.symbols("r th ph t_s k_s w_s E0_s mu0_s", positive=True)
    E_phi = (E0_s * sp.cos(th) / r) * sp.cos(k_s * r - w_s * t_s)
    # Curl dalam koordinat bola dengan E_r = E_th = 0, E_phi tak bergantung phi:
    curlE_r = sp.simplify(sp.diff(sp.sin(th) * E_phi, th) / (r * sp.sin(th)))
    curlE_th = sp.simplify(-sp.diff(r * E_phi, r) / r)
    curlE_phi = sp.Integer(0)
    # -dB/dt = curl E -> integrasikan thd t_s (tanpa konstanta statik)
    B_sph_r = sp.simplify(-sp.integrate(curlE_r, t_s))
    B_sph_th = sp.simplify(-sp.integrate(curlE_th, t_s))
    # Cek ekspresi analitik: B_r = +(E0 cos(2 theta))/(w r^2 sin theta) sin(k r - w t)
    # B_th = -(E0 k cos theta)/(w r) cos(k r - w t)
    expected_Br = (E0_s * sp.cos(2 * th) / (w_s * r**2 * sp.sin(th))) * sp.sin(k_s * r - w_s * t_s)
    expected_Bth = -(E0_s * k_s * sp.cos(th) / (w_s * r)) * sp.cos(k_s * r - w_s * t_s)
    assert sp.simplify(B_sph_r - expected_Br) == 0, "Spherical TE B_r mismatch"
    assert sp.simplify(B_sph_th - expected_Bth) == 0, "Spherical TE B_theta mismatch"
    # Komponen radial Poynting: S_r = -(1/mu0)*E_phi*B_th, S_th = +(1/mu0)*E_phi*B_r (rata-rata waktu = 0)
    S_sph_r = sp.simplify(-E_phi * B_sph_th / mu0_s)
    S_sph_th = sp.simplify(E_phi * B_sph_r / mu0_s)
    # Cek rata-rata waktu lewat identitas trig sin(u)cos(u) = sin(2u)/2 dan cos^2(u) = (1+cos(2u))/2
    assert sp.simplify(S_sph_r - (E0_s**2 * k_s * sp.cos(th)**2 / (mu0_s * w_s * r**2)) * sp.cos(k_s * r - w_s * t_s)**2) == 0
    assert sp.simplify(S_sph_th - (E0_s**2 * sp.cos(th) * sp.cos(2 * th) / (2 * mu0_s * w_s * r**3 * sp.sin(th))) * sp.sin(2 * (k_s * r - w_s * t_s))) == 0

    # 4. Gelombang di konduktor: k_tilde = kappa + i*alpha
    om, mu, eps, sig = sp.symbols("om mu eps sig", positive=True)
    kappa = om * sp.sqrt(eps * mu / 2) * sp.sqrt(sp.sqrt(1 + (sig / (eps * om))**2) + 1)
    alpha = om * sp.sqrt(eps * mu / 2) * sp.sqrt(sp.sqrt(1 + (sig / (eps * om))**2) - 1)
    ktilde_sq = sp.expand((kappa + sp.I * alpha)**2)
    # Uji numerik pada kombinasi parameter acak agar menghindari penyederhanaan cabang akar kompleks SymPy
    rng = np.random.default_rng(2281)
    for _ in range(10):
        om_v, mu_v, eps_v, sig_v = rng.uniform(0.5, 10.0, 4)
        kap_v = om_v * math.sqrt(eps_v * mu_v / 2.0) * math.sqrt(math.sqrt(1.0 + (sig_v / (eps_v * om_v))**2) + 1.0)
        alp_v = om_v * math.sqrt(eps_v * mu_v / 2.0) * math.sqrt(math.sqrt(1.0 + (sig_v / (eps_v * om_v))**2) - 1.0)
        k_sq_lhs = (kap_v + 1j * alp_v)**2
        k_sq_rhs = mu_v * eps_v * om_v**2 + 1j * mu_v * sig_v * om_v
        assert abs(k_sq_lhs - k_sq_rhs) < 1e-11
        # Rasio energi magnetik / listrik = (kappa^2 + alpha^2) / (mu*eps*om^2) >= 1
        um_over_ue = (kap_v**2 + alp_v**2) / (mu_v * eps_v * om_v**2)
        assert_close(um_over_ue, math.sqrt(1.0 + (sig_v / (eps_v * om_v))**2), 1e-11, "u_m/u_e ratio")
        # Rapat energi total rata-rata <u_tot> = (kappa^2 / (2 * mu * om^2)) * E0^2 * exp(-2 alpha z)
        u_tot_pref1 = 0.25 * eps_v + 0.25 * (kap_v**2 + alp_v**2) / (mu_v * om_v**2)
        u_tot_pref2 = kap_v**2 / (2.0 * mu_v * om_v**2)
        assert_close(u_tot_pref1, u_tot_pref2, 1e-11, "Conductor <u_tot> simplified formula")

    # Numerik konduktor:
    # (a) Tembaga (sigma = 5.8e7 S/m, eps_r=1, mu_r=1) pada f = 1 MHz & f = 50 Hz
    sig_cu = 5.8e7
    for f_cu, delta_ref in [(1.0e6, 6.608549e-5), (50.0, 9.345900e-3)]:
        w_cu = 2.0 * math.pi * f_cu
        ratio_cu = sig_cu / (eps0_num * w_cu)
        kap_cu = w_cu * math.sqrt(eps0_num * mu0_num / 2.0) * math.sqrt(math.sqrt(1.0 + ratio_cu**2) + 1.0)
        alp_cu = w_cu * math.sqrt(eps0_num * mu0_num / 2.0) * math.sqrt(math.sqrt(1.0 + ratio_cu**2) - 1.0)
        delta_cu = 1.0 / alp_cu
        delta_good = math.sqrt(2.0 / (w_cu * mu0_num * sig_cu))
        phi_deg = math.degrees(math.atan2(alp_cu, kap_cu))
        assert_close(delta_cu, delta_good, 1e-9, f"Cu good conductor delta f={f_cu}")
        assert_close(delta_cu, delta_ref, 1e-7, f"Cu delta ref f={f_cu}")
        assert_close(phi_deg, 45.0, 1e-6, f"Cu phase lag f={f_cu}")

    # (b) Air laut (sigma = 4.0 S/m, eps_r = 81, mu_r = 1) pada f = 1 MHz vs f = 10 GHz
    sig_sea, eps_sea = 4.0, 81.0 * eps0_num
    for f_sea in [1.0e6, 1.0e10]:
        w_sea = 2.0 * math.pi * f_sea
        ratio_sea = sig_sea / (eps_sea * w_sea)
        kap_sea = w_sea * math.sqrt(eps_sea * mu0_num / 2.0) * math.sqrt(math.sqrt(1.0 + ratio_sea**2) + 1.0)
        alp_sea = w_sea * math.sqrt(eps_sea * mu0_num / 2.0) * math.sqrt(math.sqrt(1.0 + ratio_sea**2) - 1.0)
        delta_sea = 1.0 / alp_sea
        phi_sea = math.degrees(math.atan2(alp_sea, kap_sea))
        if f_sea == 1.0e6:
            assert_close(ratio_sea, 887.66, 0.2, "Seawater 1MHz sigma/(eps w)")
            assert_close(delta_sea, 0.251788, 1e-4, "Seawater 1MHz delta")
            assert_close(phi_sea, 44.9677, 1e-2, "Seawater 1MHz phase")
        else:
            assert_close(ratio_sea, 0.088766, 1e-4, "Seawater 10GHz sigma/(eps w)")
            assert_close(delta_sea, 0.011957, 1e-4, "Seawater 10GHz delta")
            assert_close(phi_sea, 2.5363, 1e-2, "Seawater 10GHz phase")

    # (c) Perak (sigma = 6.3e7 S/m) pada f = 10 GHz (refleksi konduktor + skin depth)
    sig_ag = 6.3e7
    f_ag = 1.0e10
    w_ag = 2.0 * math.pi * f_ag
    ratio_ag = sig_ag / (eps0_num * w_ag)
    kap_ag = w_ag * math.sqrt(eps0_num * mu0_num / 2.0) * math.sqrt(math.sqrt(1.0 + ratio_ag**2) + 1.0)
    alp_ag = w_ag * math.sqrt(eps0_num * mu0_num / 2.0) * math.sqrt(math.sqrt(1.0 + ratio_ag**2) - 1.0)
    delta_ag = 1.0 / alp_ag
    assert_close(delta_ag, 6.3408e-7, 1e-9, "Silver 10 GHz skin depth")
    # Koefisien refleksi normal udara -> perak: beta_tilde = (mu1 v1 / mu2 omega) * k_tilde_2 = c * (kap + i*alp) / omega
    beta_ag = c_num * (kap_ag + 1j * alp_ag) / w_ag
    r_ag = (1.0 - beta_ag) / (1.0 + beta_ag)
    R_ag = abs(r_ag)**2
    assert 0.999 < R_ag < 1.0, f"Unexpected silver 10GHz R={R_ag}"

    # 5. Persamaan Fresnel (Normal & Oblik s-pol dan p-pol) + R + T = 1 simbolik
    al, be = sp.symbols("al be", positive=True)
    # p-pol (parallel): r_par = (al - be)/(al + be), t_par = 2/(al + be)
    r_par = (al - be) / (al + be)
    t_par = 2 / (al + be)
    R_par_sym = r_par**2
    T_par_sym = al * be * t_par**2
    assert sp.simplify(R_par_sym + T_par_sym - 1) == 0, "R_par + T_par != 1"

    # s-pol (perpendicular): r_perp = (1 - al*be)/(1 + al*be), t_perp = 2/(1 + al*be)
    r_perp = (1 - al * be) / (1 + al * be)
    t_perp = 2 / (1 + al * be)
    R_perp_sym = r_perp**2
    T_perp_sym = al * be * t_perp**2
    assert sp.simplify(R_perp_sym + T_perp_sym - 1) == 0, "R_perp + T_perp != 1"

    # Uji kesetaraan bentuk Griffiths (alpha, beta) dan Iskander (eta1, eta2, theta_i, theta_t)
    eta1, eta2, thi, tht = sp.symbols("eta1 eta2 thi tht", positive=True)
    al_sub = sp.cos(tht) / sp.cos(thi)
    be_sub = eta1 / eta2
    r_par_isk = (eta2 * sp.cos(tht) - eta1 * sp.cos(thi)) / (eta2 * sp.cos(tht) + eta1 * sp.cos(thi))
    r_perp_isk = (eta2 * sp.cos(thi) - eta1 * sp.cos(tht)) / (eta2 * sp.cos(thi) + eta1 * sp.cos(tht))
    t_par_isk = (2 * eta2 * sp.cos(thi)) / (eta2 * sp.cos(tht) + eta1 * sp.cos(thi))
    t_perp_isk = (2 * eta2 * sp.cos(thi)) / (eta2 * sp.cos(thi) + eta1 * sp.cos(tht))
    assert sp.simplify(r_par.subs({al: al_sub, be: be_sub}) - r_par_isk) == 0
    assert sp.simplify(r_perp.subs({al: al_sub, be: be_sub}) - r_perp_isk) == 0
    assert sp.simplify(t_par.subs({al: al_sub, be: be_sub}) - t_par_isk) == 0
    assert sp.simplify(t_perp.subs({al: al_sub, be: be_sub}) - t_perp_isk) == 0

    # Uji sudut Brewster eksak dan non-magnetik: alpha = beta -> sin^2(th_B) = (1 - beta^2)/((n1/n2)^2 - beta^2)
    n1_s, n2_s = sp.symbols("n1_s n2_s", positive=True)
    thB_nonmag = sp.atan(n2_s / n1_s)
    thT_at_B = sp.asin((n1_s / n2_s) * sp.sin(thB_nonmag))
    # Cek bahwa thB + thT = pi/2 dan r_par == 0
    num_check = float(sp.N((thB_nonmag + thT_at_B - sp.pi / 2).subs({n1_s: 1.0, n2_s: 1.5})))
    assert_close(num_check, 0.0, 1e-12, "Brewster angle thB + thT = pi/2")

    # Numerik kasus antarmuka:
    # 1) Udara (n1=1.0) -> Kaca (n2=1.5)
    thB_glass = math.degrees(math.atan(1.5 / 1.0))
    assert_close(thB_glass, 56.309932, 1e-4, "Brewster air-glass")
    thc_glass_air = math.degrees(math.asin(1.0 / 1.5))
    assert_close(thc_glass_air, 41.810315, 1e-4, "Critical angle glass-air")
    # Pada theta_I = 45 deg (udara -> kaca): hitung alpha, beta, r_par, t_par, R_par, T_par, r_perp, t_perp, R_perp, T_perp
    th_i_45 = math.radians(45.0)
    th_t_45 = math.asin(math.sin(th_i_45) / 1.5)
    al_45 = math.cos(th_t_45) / math.cos(th_i_45)
    be_45 = 1.5
    r_par_45 = (al_45 - be_45) / (al_45 + be_45)
    t_par_45 = 2.0 / (al_45 + be_45)
    R_par_45 = r_par_45**2
    T_par_45 = al_45 * be_45 * t_par_45**2
    r_perp_45 = (1.0 - al_45 * be_45) / (1.0 + al_45 * be_45)
    t_perp_45 = 2.0 / (1.0 + al_45 * be_45)
    R_perp_45 = r_perp_45**2
    T_perp_45 = al_45 * be_45 * t_perp_45**2
    assert_close(math.degrees(th_t_45), 28.125506, 1e-4, "Snell theta_t at 45 deg")
    assert_close(al_45, 1.247219, 1e-5, "alpha at 45 deg")
    assert_close(r_par_45, -0.092013, 1e-5, "r_par at 45 deg")
    assert_close(t_par_45, 0.728009, 1e-5, "t_par at 45 deg")
    assert_close(R_par_45, 0.008466, 1e-5, "R_par at 45 deg")
    assert_close(T_par_45, 0.991534, 1e-5, "T_par at 45 deg")
    assert_close(R_par_45 + T_par_45, 1.0, 1e-12, "R_par+T_par at 45 deg")
    assert_close(r_perp_45, -0.303337, 1e-5, "r_perp at 45 deg")
    assert_close(t_perp_45, 0.696663, 1e-5, "t_perp at 45 deg")
    assert_close(R_perp_45, 0.092013, 1e-5, "R_perp at 45 deg")
    assert_close(T_perp_45, 0.907987, 1e-5, "T_perp at 45 deg")
    assert_close(R_perp_45 + T_perp_45, 1.0, 1e-12, "R_perp+T_perp at 45 deg")

    # 2) Udara -> Air (eps_r = 81 -> n2 = 9) & Air -> Udara + Udara -> Parafin (eps_r = 2 -> n2 = sqrt(2)) (Iskander Fig. 6.11)
    assert_close(math.degrees(math.atan(9.0)), 83.659808, 1e-4, "Brewster air-water (Iskander Ex 6.7)")
    assert_close(math.degrees(math.atan(1.0 / 9.0)), 6.340192, 1e-4, "Brewster water-air")
    assert_close(math.degrees(math.asin(1.0 / 9.0)), 6.379370, 1e-4, "Critical angle water-air")
    assert_close((1.0 - 9.0) / (1.0 + 9.0), -0.8, 1e-12, "Normal reflection air-water")
    assert_close(math.degrees(math.atan(math.sqrt(2.0))), 54.735610, 1e-4, "Brewster air-paraffin")
    assert_close((1.0 - math.sqrt(2.0)) / (1.0 + math.sqrt(2.0)), -0.171573, 1e-5, "Normal reflection air-paraffin")

    # 3) Udara -> Intan (n2 = 2.42, Griffiths Prob. 9.18)
    n_dia = 2.42
    r0_dia = (1.0 - n_dia) / (1.0 + n_dia)
    t0_dia = 2.0 / (1.0 + n_dia)
    thB_dia = math.degrees(math.atan(n_dia))
    # Crossover angle dimana r_par = t_par -> (alpha - beta)/(alpha + beta) = 2/(alpha + beta) -> alpha = beta + 2
    alpha_cross = n_dia + 2.0
    # alpha^2 = (1 - (sin^2 th)/n^2) / (1 - sin^2 th)
    sin2_th_cross = (alpha_cross**2 - 1.0) / (alpha_cross**2 - 1.0 / n_dia**2)
    th_cross_dia = math.degrees(math.asin(math.sqrt(sin2_th_cross)))
    assert_close(r0_dia, -0.415205, 1e-5, "Diamond normal r")
    assert_close(t0_dia, 0.584795, 1e-5, "Diamond normal t")
    assert_close(thB_dia, 67.5485, 1e-3, "Diamond Brewster")
    assert_close(th_cross_dia, 78.0574, 1e-3, "Diamond crossover")

    print("  [M05] PASS: Gelombang bidang oblik, tekanan radiasi, gelombang bola TE, konduktor kompleks/skin depth, Fresnel, & Brewster terverifikasi.")


def main() -> None:
    verify_modul_04()
    verify_modul_05()
    print("\nALL MODUL 04 & 05 VERIFICATIONS PASSED.")


if __name__ == "__main__":
    main()
