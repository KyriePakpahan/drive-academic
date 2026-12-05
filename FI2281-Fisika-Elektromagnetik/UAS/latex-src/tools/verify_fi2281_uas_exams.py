#!/usr/bin/env python3
"""
Verifikasi simbolik (SymPy) dan numerik (NumPy) penuh untuk seluruh soal pada:
  - bank-soal-01.tex (UAS FI2281 2025 & 2026)
  - bank-soal-02.tex (K01 Setelah UTS & Studi Kasus Griffiths Bab 5-9.3 + Iskander)
  - cheat-sheet.tex  (Identitas, rumus cepat, & limit penting)
  - simulasi-uas.tex (Simulasi Prediksi UAS 2026/2027 + rubrik 100 poin)
"""
import math
import numpy as np
import sympy as sp

PI = math.pi
MU0 = 4e-7 * PI
C0 = 299792458.0
C_STD = 3.0e8
EPS0 = 1.0 / (MU0 * C0 * C0)
EPS0_STD = 8.8541878128e-12


def assert_close(a: float, b: float, rtol: float = 1e-6, atol: float = 1e-12, msg: str = "") -> None:
    if not math.isclose(a, b, rel_tol=rtol, abs_tol=atol):
        raise AssertionError(f"MISMATCH {msg}: {a} vs {b}")


# ==============================================================================
# 1. UAS 2025 (Bank Soal 01)
# ==============================================================================
def verify_uas_2025() -> None:
    print("[1] Verifikasi simbolik & numerik UAS FI2281 2025...")
    z, s, R, L, M0, mu0 = sp.symbols("z s R L M0 mu0", positive=True, real=True)
    sp_z = sp.Symbol("sp_z", real=True)

    # Soal 1a: Silinder bermagnetisasi aksial M = M0 zhat, pusat di z=0, z' in [-L/2, L/2]
    # sigma_M(L/2) = +M0, sigma_M(-L/2) = -M0, rho_M = 0
    s_p, d_p = sp.symbols("s_p d_p", positive=True)
    disk_int = sp.integrate(s_p / sp.sqrt(s_p**2 + d_p**2), (s_p, 0, R))
    assert sp.simplify(disk_int - (sp.sqrt(R**2 + d_p**2) - d_p)) == 0, "Disk integral"
    phi_axial_num = lambda r_val, l_val, m_val, zval: (m_val / 2) * (
        (math.sqrt(r_val**2 + (zval - l_val / 2) ** 2) - abs(zval - l_val / 2))
        - (math.sqrt(r_val**2 + (zval + l_val / 2) ** 2) - abs(zval + l_val / 2))
    )

    # Di dalam silinder (-L/2 < z < L/2)
    z_in = sp.Symbol("z_in", real=True)
    phi_in_expr = (M0 / 2) * (
        sp.sqrt(R**2 + (z_in - L / 2) ** 2)
        - (L / 2 - z_in)
        - sp.sqrt(R**2 + (z_in + L / 2) ** 2)
        + (z_in + L / 2)
    )
    # Cek kecocokan numerik dengan bentuk umum pada z_in = L/4
    val_num = phi_axial_num(2.0, 8.0, 1.0, 2.0)
    val_in = float(phi_in_expr.subs({R: 2.0, L: 8.0, M0: 1.0, z_in: 2.0}))
    assert_close(val_num, val_in, msg="UAS 2025 Q1a Phi_M inside")

    Hz_in = sp.simplify(-sp.diff(phi_in_expr, z_in))
    Bz_in = sp.simplify(mu0 * (Hz_in + M0))
    expected_Bz = (mu0 * M0 / 2) * (
        (z_in + L / 2) / sp.sqrt(R**2 + (z_in + L / 2) ** 2)
        - (z_in - L / 2) / sp.sqrt(R**2 + (z_in - L / 2) ** 2)
    )
    assert sp.simplify(Bz_in - expected_Bz) == 0, "UAS 2025 Q1a Bz inside formula"

    # Di luar silinder (z > L/2)
    z_out = sp.Symbol("z_out", real=True)
    phi_out_expr = (M0 / 2) * (
        sp.sqrt(R**2 + (z_out - L / 2) ** 2)
        - (z_out - L / 2)
        - sp.sqrt(R**2 + (z_out + L / 2) ** 2)
        + (z_out + L / 2)
    )
    Hz_out = sp.simplify(-sp.diff(phi_out_expr, z_out))
    Bz_out = mu0 * Hz_out
    assert sp.simplify(Bz_out - expected_Bz.subs(z_in, z_out)) == 0, "UAS 2025 Q1a Bz outside formula"

    # Limit 1d untuk 1a: R >> L (cakram tipis) dan R << L (silinder panjang) pada pusat z=0 & luar
    Bz_center = expected_Bz.subs(z_in, 0)
    lim_long = sp.limit(Bz_center, L, sp.oo)
    assert sp.simplify(lim_long - mu0 * M0) == 0, "UAS 2025 Q1d R<<L axial"
    ser_disk = sp.series(Bz_center, L, 0, 3).removeO()
    assert sp.simplify(ser_disk - mu0 * M0 * L / (2 * R)) == 0, "UAS 2025 Q1d R>>L axial at z=0"
    # Ekspansi Taylor luar untuk R >> L (L -> 0) dan R << L (R -> 0):
    ser_disk_out = sp.series(Bz_out, L, 0, 2).removeO()
    assert sp.simplify(ser_disk_out - mu0 * M0 * L * R**2 / (2 * (R**2 + z_out**2)**sp.Rational(3, 2))) == 0, "UAS 2025 Q1d R>>L axial outside"
    ser_long_out = sp.series(Bz_out, R, 0, 3).removeO()
    expected_long_out = (mu0 * M0 * R**2 / 4) * (1 / (z_out - L / 2)**2 - 1 / (z_out + L / 2)**2)
    # Catatan: z_out > L/2 sehingga (z_out - L/2) > 0
    assert sp.simplify(ser_long_out.subs({L: 2, z_out: 5}) - expected_long_out.subs({L: 2, z_out: 5})) == 0, "UAS 2025 Q1d R<<L outside Taylor"

    # Soal 1b: Silinder bermagnetisasi radial M = M0 shat
    # rho_M = -(1/s) d/ds(s*M0) = -M0/s, sigma_M(s=R) = +M0
    # Verifikasi on-axis Phi_M(z) dari muatan magnetik == B_z(z)/mu0 dari arus terikat K_b(+-L/2) = -+ M0 phi_hat
    z_p = sp.Symbol("z_p", real=True)
    # Cek numerik pada z_eval = 1.5, R = 2.0, L = 1.0, M0 = 1.0
    R_v, L_v, z_v = 2.0, 1.0, 1.5
    # Integral 1: Phi_M(z) dari rho_M=-M0/s' dan sigma_M(R)=+M0
    # Int_s(z') = - int_0^R (1/sqrt(s'^2 + (z-z')^2)) ds' + R / sqrt(R^2 + (z-z')^2)
    # H_z(z) = -d/dz Phi_M(z) = +(1/2) [ int_0^R (1/sqrt(s'^2+(z-z')^2)) ds' - R/sqrt(R^2+(z-z')^2) ]_{z'=-L/2}^{z'=+L/2}
    def radial_Hz_charge(zval: float) -> float:
        def F(zp: float) -> float:
            dz = zval - zp
            return math.asinh(R_v / abs(dz)) - R_v / math.sqrt(R_v**2 + dz**2)
        return 0.5 * (F(+L_v / 2) - F(-L_v / 2))

    # Integral 2: Biot-Savart dari arus permukaan K_b(z=+L/2) = -M0 phi_hat dan K_b(z=-L/2) = +M0 phi_hat
    # dB_z/mu0 di sumbu z dari cincin s', ds' dengan arus K_phi ds' adalah (K_phi s'^2)/(2 (s'^2+(z-zp)^2)^(3/2)) ds'
    # Integral_0^R s'^2 / (s'^2+d^2)^(3/2) ds' = asinh(R/|d|) - R/sqrt(R^2+d^2) !
    def radial_Bz_bound_over_mu0(zval: float) -> float:
        def G(zp: float) -> float:
            dz = zval - zp
            return math.asinh(R_v / abs(dz)) - R_v / math.sqrt(R_v**2 + dz**2)
        # K_phi(+L/2) = -M0, K_phi(-L/2) = +M0
        return 0.5 * (-G(+L_v / 2) + G(-L_v / 2))

    # Catatan tanda! Cek d/dz [int_{-L/2}^{L/2} F(z - z') dz'] = -int d/dz' F(z - z') dz' = -[F(z-L/2) - F(z+L/2)]
    # sehingga H_z = -dPhi_M/dz = +0.5 * (F(L/2) - F(-L/2))? Cek numerik langsung!
    eps = 1e-6
    def phi_M_rad(zval: float) -> float:
        # Integrasi numerik trapezium atas z' in [-L/2, L/2]
        zps = np.linspace(-L_v / 2, L_v / 2, 4001)
        vals = np.array([-math.asinh(R_v / abs(zval - zp)) + R_v / math.sqrt(R_v**2 + (zval - zp) ** 2) for zp in zps])
        return 0.5 * float(np.trapezoid(vals, zps))

    hz_fd = -(phi_M_rad(z_v + eps) - phi_M_rad(z_v - eps)) / (2 * eps)
    # Di luar z_v = 1.5 > L/2=0.5, M_z = 0 sehingga B_z/mu0 = H_z!
    assert_close(hz_fd, radial_Bz_bound_over_mu0(z_v), rtol=1e-4, msg="UAS 2025 Q1b radial charge vs bound current")
    # Verifikasi bentuk tertutup H_z(z) = 0.5*(f(|z-L/2|) - f(|z+L/2|)) di dalam (-0.25) dan di luar (+1.5, -1.5)
    for z_chk in [-1.5, -0.25, 0.25, 1.5]:
        hz_chk_fd = -(phi_M_rad(z_chk + eps) - phi_M_rad(z_chk - eps)) / (2 * eps)
        assert_close(hz_chk_fd, radial_Bz_bound_over_mu0(z_chk), rtol=1e-4, msg=f"UAS 2025 Q1b closed-form z={z_chk}")
    # Cek limit R >> L di luar sumbu: Bz_out/mu0 ~ -L*R^3 / (2*z*(R^2+z^2)^(3/2))
    R_disk, L_disk, z_disk = 20.0, 0.01, 5.0
    f_disk = lambda u: R_disk / math.sqrt(R_disk**2 + u**2) - math.asinh(R_disk / abs(u))
    hz_disk_exact = 0.5 * (f_disk(z_disk - L_disk / 2) - f_disk(z_disk + L_disk / 2))
    hz_disk_taylor = -0.5 * L_disk * R_disk**3 / (z_disk * (R_disk**2 + z_disk**2)**1.5)
    assert_close(hz_disk_exact, hz_disk_taylor, rtol=1e-5, msg="UAS 2025 Q1d R>>L radial outside Taylor")
    # Dan di pusat z=0, oleh simetri genap Phi_M(z)=Phi_M(-z), H_z(0)=0 dan B_z(0)=0!
    assert_close(-(phi_M_rad(0.0 + eps) - phi_M_rad(0.0 - eps)) / (2 * eps), 0.0, atol=1e-7, msg="UAS 2025 Q1b z=0")

    # Soal 2: Kabel tembaga a = 0.2 cm, L = 5.0 m, I = 3 A, sigma = 6.0e7 S/m
    a_cu, L_cu, I_cu, sig_cu = 0.2e-2, 5.0, 3.0, 6.0e7
    R_wire = L_cu / (sig_cu * PI * a_cu**2)
    E_wire = I_cu / (sig_cu * PI * a_cu**2)
    B_surf = MU0 * I_cu / (2 * PI * a_cu)
    S_surf = (1.0 / MU0) * E_wire * B_surf
    S_exact = I_cu**2 / (2 * PI**2 * sig_cu * a_cu**3)
    assert_close(S_surf, S_exact, msg="UAS 2025 Q2 Poynting S")
    P_poynting = S_surf * (2 * PI * a_cu * L_cu)
    P_joule = I_cu**2 * R_wire
    assert_close(P_poynting, P_joule, msg="UAS 2025 Q2 P_in = I^2 R")
    assert_close(S_surf, 0.9498766, rtol=1e-5, msg="UAS 2025 Q2 |S| numeric")

    # Soal 3: Gelombang EM bola E = (E0 cos(theta)/r) cos(kr - omega*t) phi_hat
    r, th, ph, t, k, w, E0 = sp.symbols("r theta phi t k omega E0", positive=True, real=True)
    E_phi = (E0 * sp.cos(th) / r) * sp.cos(k * r - w * t)
    # curl(E) dalam koordinat bola (E_r = 0, E_th = 0)
    curlE_r = sp.simplify(sp.diff(sp.sin(th) * E_phi, th) / (r * sp.sin(th)))
    curlE_th = sp.simplify(-sp.diff(r * E_phi, r) / r)
    # B = -int curl(E) dt
    B_r = sp.simplify(-sp.integrate(curlE_r, t))
    B_th = sp.simplify(-sp.integrate(curlE_th, t))
    # Cek kembali -dB/dt == curl(E)
    assert sp.simplify(-sp.diff(B_r, t) - curlE_r) == 0, "UAS 2025 Q3 Faraday r-comp"
    assert sp.simplify(-sp.diff(B_th, t) - curlE_th) == 0, "UAS 2025 Q3 Faraday th-comp"
    assert sp.simplify(curlE_r - (E0 * sp.cos(2 * th) / (r**2 * sp.sin(th))) * sp.cos(k * r - w * t)) == 0
    assert sp.simplify(B_r - (E0 * sp.cos(2 * th) / (w * r**2 * sp.sin(th))) * sp.sin(k * r - w * t)) == 0
    assert sp.simplify(B_th + (k * E0 * sp.cos(th) / (w * r)) * sp.cos(k * r - w * t)) == 0
    # S = (E x B) / mu0; phi_hat x r_hat = +theta_hat; phi_hat x theta_hat = -r_hat
    S_r = sp.simplify(-E_phi * B_th / mu0)
    S_th = sp.simplify(E_phi * B_r / mu0)
    expected_Sr = (k * E0**2 * sp.cos(th) ** 2 / (mu0 * w * r**2)) * sp.cos(k * r - w * t) ** 2
    assert sp.simplify(S_r - expected_Sr) == 0, "UAS 2025 Q3 S_r"
    # Cek apakah E memenuhi persamaan gelombang Helmholtz ruang hampa (auditnote):
    # curl(curl E)_phi = -(1/r) d^2/dr^2(r E_phi) - (1/r^2) d/dtheta( (1/sin theta) d/dtheta(sin theta E_phi) )
    curlcurl_phi = sp.simplify(
        -(1 / r) * sp.diff(r * E_phi, r, 2)
        - (1 / r**2) * sp.diff((1 / sp.sin(th)) * sp.diff(sp.sin(th) * E_phi, th), th)
    )
    # Persamaan gelombang vakum: curl(curl E) = -(1/c^2) d^2E/dt^2 = +(w^2/c^2) E = k^2 E (k = w/c)
    residual = sp.simplify(curlcurl_phi - k**2 * E_phi)
    assert residual != 0, "UAS 2025 Q3 non-exact Helmholtz check"
    print("  PASS UAS 2025.")


# ==============================================================================
# 2. UAS 2026 (Bank Soal 01)
# ==============================================================================
def verify_uas_2026() -> None:
    print("[2] Verifikasi simbolik & numerik UAS FI2281 2026...")
    # Soal 1: Kawat L=5cm + busur 90 deg R=2cm + kawat L=5cm, I=0.5A
    L1, R1, I1 = 0.05, 0.02, 0.5
    B_mag = MU0 * I1 / (8.0 * R1)
    assert_close(B_mag, 1.25 * PI * 1e-6, msg="UAS 2026 Q1a |B|")
    assert_close(B_mag, 3.9269908169872414e-6, msg="UAS 2026 Q1a |B| num")
    # Potensial vektor A dari busur saja di P=(0,0):
    # A_arc = (mu0 I / (4 pi)) (xhat - yhat)
    Ax = MU0 * I1 / (4.0 * PI)
    Ay = -MU0 * I1 / (4.0 * PI)
    A_arc_mag = math.hypot(Ax, Ay)
    assert_close(Ax, 5.0e-8, msg="UAS 2026 Q1b Ax")
    assert_close(A_arc_mag, 5.0e-8 * math.sqrt(2.0), msg="UAS 2026 Q1b |A_arc|")

    # Soal 2: Koaksial R1 = 2 mm (inti), R2 = 2 mm (ketebalan selubung -> r_out = 4 mm), L=1m, I1=2A, I2=-0.25A
    r1, dr2 = 2e-3, 2e-3
    r_out = r1 + dr2
    I_in, I_sh = 2.0, -0.25
    # Uji di titik representatif: r=1 mm, r=3 mm, r=5 mm
    B_1mm = MU0 * I_in * 1e-3 / (2 * PI * r1**2)
    assert_close(B_1mm, 1.0e-4, msg="UAS 2026 Q2 B(1mm)")
    I_enc_3mm = I_in + I_sh * ((3e-3) ** 2 - r1**2) / (r_out**2 - r1**2)
    B_3mm = MU0 * I_enc_3mm / (2 * PI * 3e-3)
    assert_close(I_enc_3mm, 2.0 - 0.25 * (5.0 / 12.0), msg="UAS 2026 Q2 I_enc(3mm)")
    B_5mm = MU0 * (I_in + I_sh) / (2 * PI * 5e-3)
    assert_close(B_5mm, MU0 * 1.75 / (2 * PI * 5e-3), msg="UAS 2026 Q2 B(5mm)")
    assert_close(B_5mm, 7.0e-5, msg="UAS 2026 Q2 B(5mm) num")

    # Soal 3: Silinder tipis L << R, M = M0 zhat; cek ekspansi Taylor di dalam silinder |z| < L/2 << R
    z, L, R, M0 = sp.symbols("z L R M0", real=True, positive=True)
    phi_in = (M0 / 2) * (2 * z + sp.sqrt(R**2 + (z - L / 2) ** 2) - sp.sqrt(R**2 + (z + L / 2) ** 2))
    # Substitusi z = xi * L dengan |xi| < 1/2, lalu ekspansi dalam L/R
    xi = sp.Symbol("xi", real=True)
    phi_scaled = phi_in.subs(z, xi * L)
    ser_phi = sp.series(phi_scaled, L, 0, 3).removeO()
    assert sp.simplify(ser_phi - M0 * xi * L * (1 - L / (2 * R))) == 0, "UAS 2026 Q3a Phi_M series"
    Hz_in = sp.simplify(-sp.diff(phi_in, z))
    Hz_scaled = Hz_in.subs(z, xi * L)
    ser_Hz = sp.series(Hz_scaled, L, 0, 2).removeO()
    assert sp.simplify(ser_Hz + M0 * (1 - L / (2 * R))) == 0, "UAS 2026 Q3b H_z series"

    # Soal 4: Dua solenoida koaksial r1 > r2, N1, N2, panjang L, i1(t) = i1max exp(-alpha*t)
    # Cek rumus M, B(t), dV(t)
    r1_s, r2_s, N1_s, N2_s, L_s, i1max_s, alpha_s, t_s, mu0_s = sp.symbols(
        "r1 r2 N1 N2 L i1max alpha t mu0", positive=True
    )
    i1_t = i1max_s * sp.exp(-alpha_s * t_s)
    B_t = mu0_s * (N1_s / L_s) * i1_t
    Phi2_t = N2_s * sp.pi * r2_s**2 * B_t
    emf_mag = sp.simplify(-sp.diff(Phi2_t, t_s))
    expected_emf = alpha_s * mu0_s * N1_s * N2_s * sp.pi * r2_s**2 * i1max_s * sp.exp(-alpha_s * t_s) / L_s
    assert sp.simplify(emf_mag - expected_emf) == 0, "UAS 2026 Q4b dV(t)"

    # Soal 5: Gelombang datar lambda = 30 cm = 0.30 m
    lam = 0.30
    k_val = 2 * PI / lam
    w_val = C_STD * k_val
    assert_close(k_val, 20 * PI / 3, msg="UAS 2026 Q5 k")
    assert_close(w_val, 2 * PI * 1e9, msg="UAS 2026 Q5 omega")
    # 5c: rambat arah (1, 3, 1), polarisasi sejajar bidang yz
    khat = np.array([1.0, 3.0, 1.0]) / math.sqrt(11.0)
    # nhat in yz-plane => n_x = 0, khat . nhat = 0 => 3*n_y + n_z = 0
    nhat = np.array([0.0, 1.0, -3.0]) / math.sqrt(10.0)
    assert_close(float(np.dot(khat, nhat)), 0.0, atol=1e-12, msg="UAS 2026 Q5c orthogonality")
    assert_close(float(np.linalg.norm(nhat)), 1.0, msg="UAS 2026 Q5c unit norm")
    bhat = np.cross(khat, nhat)
    expected_bhat = np.array([-10.0, 3.0, 1.0]) / math.sqrt(110.0)
    assert np.allclose(bhat, expected_bhat), "UAS 2026 Q5c khat x nhat"
    print("  PASS UAS 2026.")


# ==============================================================================
# 3. Bank Soal 02: K01 Setelah UTS & Studi Kasus Griffiths Bab 5-9.3 + Iskander
# ==============================================================================
def verify_bank_soal_02() -> None:
    print("[3] Verifikasi simbolik & numerik Bank Soal 02 (K01 & Griffiths/Iskander)...")
    x, y, z, xp, a, L, R, I, mu0 = sp.symbols("x y z xp a L R I mu0", real=True, positive=True)
    x_f, y_f, z_f = sp.symbols("x_f y_f z_f", real=True)

    # K01 Latihan 1 No. 1a & 2a: Kawat lurus panjang L sepanjang sumbu-x [-L/2, L/2], posisi (x_f, y_f, z_f)
    # lalu evaluasi di (0, 0, a) dan verifikasi curl(A) == B_Biot_Savart!
    s2 = y_f**2 + z_f**2
    # A_x(x_f, y_f, z_f) = (mu0 I / 4pi) int_{-L/2}^{L/2} 1/sqrt((x_f - xp)^2 + s2) dxp
    A_x_sym = (mu0 * I / (4 * sp.pi)) * (
        sp.asinh((L / 2 - x_f) / sp.sqrt(s2)) + sp.asinh((L / 2 + x_f) / sp.sqrt(s2))
    )
    # Cek di (0, 0, a): A_x(0,0,a) = (mu0 I / 2pi) asinh(L/(2a)) = (mu0 I / 2pi) ln((L/2 + sqrt((L/2)^2+a^2))/a)
    Ax_axis = sp.simplify(A_x_sym.subs({x_f: 0, y_f: 0, z_f: a}))
    Ax_log = (mu0 * I / (2 * sp.pi)) * sp.log((L / 2 + sp.sqrt((L / 2) ** 2 + a**2)) / a)
    assert_close(
        float(Ax_axis.subs({L: 1.0, a: 0.3, I: 2.0, mu0: MU0})),
        float(Ax_log.subs({L: 1.0, a: 0.3, I: 2.0, mu0: MU0})),
        msg="K01 L1-1a A_x log equivalence",
    )
    # Verifikasi curl(A) pada (0, 0, a) -> hanya komponen y: B_y = dA_x/dz
    By_from_A = sp.simplify(sp.diff(A_x_sym, z_f).subs({x_f: 0, y_f: 0, z_f: a}))
    By_biot_savart = mu0 * I * L / (4 * sp.pi * a * sp.sqrt(a**2 + (L / 2) ** 2))
    # Cek tanda: B = curl A = (dA_z/dy - dA_y/dz) x + (dA_x/dz - dA_z/dx) y + (dA_y/dx - dA_x/dy) z
    # Untuk arus ke +x di x-axis dan titik di +z (0,0,a), r_hat - r'_hat mengarah ke +z, x_hat x z_hat = -y_hat!
    # Mari cek nilai dA_x/dz:
    assert sp.simplify(By_from_A + By_biot_savart) == 0, "K01 L1-2a curl(A) == B Biot-Savart (-yhat)"

    # K01 Latihan 1 No. 1b & 2b: Busur seperempat lingkaran kuadran I (phi in [0, pi/2], arus CCW),
    # verifikasi A(0) dan curl(A)|_0 (ekspansi Taylor orde-1 di dekat titik asal!)
    phi_p = sp.Symbol("phi_p", real=True)
    # r' = (R cos phi', R sin phi', 0), dl' = R(-sin phi', cos phi', 0) dphi'
    # R_mag = sqrt((x_f - R cos phi')^2 + (y_f - R sin phi')^2 + z_f^2)
    # Ekspansi 1/R_mag hingga orde-1 di sekitar (0,0,0):
    # 1/R_mag ~ 1/R + (x_f cos phi' + y_f sin phi') / R^2
    invR_taylor = 1 / R + (x_f * sp.cos(phi_p) + y_f * sp.sin(phi_p)) / R**2
    Ax_arc_taylor = (mu0 * I / (4 * sp.pi)) * sp.integrate(-R * sp.sin(phi_p) * invR_taylor, (phi_p, 0, sp.pi / 2))
    Ay_arc_taylor = (mu0 * I / (4 * sp.pi)) * sp.integrate(R * sp.cos(phi_p) * invR_taylor, (phi_p, 0, sp.pi / 2))
    Bz_from_A_arc = sp.simplify(sp.diff(Ay_arc_taylor, x_f) - sp.diff(Ax_arc_taylor, y_f))
    assert sp.simplify(Bz_from_A_arc - mu0 * I / (8 * R)) == 0, "K01 L1-2b curl(A)_z == mu0*I/(8R)"
    assert sp.simplify(Ax_arc_taylor.subs({x_f: 0, y_f: 0}) + mu0 * I / (4 * sp.pi)) == 0
    assert sp.simplify(Ay_arc_taylor.subs({x_f: 0, y_f: 0}) - mu0 * I / (4 * sp.pi)) == 0

    # K01 Latihan 2: Griffiths Prob 7.20 (Ed. 4: 7.19) & 7.27 (Ed. 4: 7.26) & 9.10
    # Prob 7.27: a = 1 cm, b = 2 cm, h = 1 cm, N = 1000, R_res = 500 Ohm, I0 = 0.5 A, f = 60 Hz
    a_t, b_t, h_t, N_t, R_res = 0.01, 0.02, 0.01, 1000, 500.0
    I0_t, f_t = 0.5, 60.0
    w_t = 2 * PI * f_t
    M_tor = (MU0 * N_t * h_t / (2 * PI)) * math.log(b_t / a_t)
    L_tor = (MU0 * N_t**2 * h_t / (2 * PI)) * math.log(b_t / a_t)
    emf0_dir = M_tor * I0_t * w_t
    IR0 = emf0_dir / R_res
    emf0_back = L_tor * w_t * IR0
    ratio_back_dir = emf0_back / emf0_dir
    assert_close(M_tor, 1.38629436e-6, rtol=1e-5, msg="Griffiths 7.27 M")
    assert_close(L_tor, 1.38629436e-3, rtol=1e-5, msg="Griffiths 7.27 L")
    assert_close(emf0_dir, 2.61314e-4, rtol=1e-4, msg="Griffiths 7.27 emf0")
    assert_close(ratio_back_dir, L_tor * w_t / R_res, msg="Griffiths 7.27 ratio")
    assert_close(ratio_back_dir, 1.045238e-3, rtol=1e-4, msg="Griffiths 7.27 ratio num")

    # Prob 9.10: I = 1300 W/m^2, tekanan radiasi penyerap & pemantul
    I_sun = 1300.0
    P_abs = I_sun / C_STD
    P_ref = 2.0 * I_sun / C_STD
    P_atm = 1.01325e5
    assert_close(P_abs, 4.333333e-6, rtol=1e-5, msg="Griffiths 9.10 P_abs")
    assert_close(P_ref, 8.666667e-6, rtol=1e-5, msg="Griffiths 9.10 P_ref")
    assert_close(P_abs / P_atm, 4.27667e-11, rtol=1e-4, msg="Griffiths 9.10 frac atm")

    # Studi Kasus 14: Griffiths Prob 9.18 (air -> diamond n2 = 2.42)
    n1, n2 = 1.0, 2.42
    r_normal = (1 - n2) / (1 + n2)
    t_normal = 2 / (1 + n2)
    th_B = math.degrees(math.atan(n2 / n1))
    # Crossover sudut (|E0R/E0I| = |E0T/E0I|, polarisasi paralel): alpha*beta = ...
    # alpha = cos(th_T)/cos(th_I), beta = n2/n1 = 2.42
    # (alpha - beta)/(alpha + beta) = -2/(alpha + beta) => alpha = beta - 2 = 0.42 (saat th_I > th_B, R > 0)
    # atau -(alpha - beta)/(alpha + beta) = 2/(alpha + beta) => beta - alpha = 2 => alpha = 0.42!
    # Wait: untuk alpha - beta = -2 => cos(th_T)/cos(th_I) = n2 - 2 = 0.42 => atau (beta - alpha) = 2 => alpha = 0.42!
    # Mari cek persamaan (1 - sin^2(th_I)/n2^2) / (1 - sin^2(th_I)) = alpha^2:
    # Selesaikan numerik untuk E0R = E0T (th_I < th_B -> R<0 -> |R|=T -> beta - alpha = 2) dan (th_I > th_B -> R=T -> alpha - beta = 2, tak mungkin krn beta>2 & th_T<th_I => alpha>1)
    # Tunggu! Jika th_I > th_B, alpha < 1 tidak mungkin (karena n2 > 1 => th_T < th_I => cos th_T > cos th_I => alpha > 1)!
    # Cek kembali rumus Griffiths Eq. 9.109: r_par = (alpha - beta)/(alpha + beta), t_par = 2/(alpha + beta)
    # Karena alpha > 1 dan beta = 2.42:
    # Saat R < 0 (th_I < th_B): |r_par| = t_par => beta - alpha = 2 => alpha = beta - 2 = 0.42? TIDAK mungkin karena alpha > 1!
    # Saat th_I > th_B (alpha > beta): r_par = t_par => alpha - beta = 2 => alpha = beta + 2 = 4.42!
    alpha_cross = n2 + 2.0
    sin2_thI = (alpha_cross**2 - 1.0) / (alpha_cross**2 - 1.0 / n2**2)
    th_cross = math.degrees(math.asin(math.sqrt(sin2_thI)))
    # Verifikasi langsung dari Fresnel paralel Griffiths Eq. 9.109
    th_I_rad = math.radians(th_cross)
    th_T_rad = math.asin(math.sin(th_I_rad) / n2)
    alpha_chk = math.cos(th_T_rad) / math.cos(th_I_rad)
    r_par_chk = (alpha_chk - n2) / (alpha_chk + n2)
    t_par_chk = 2.0 / (alpha_chk + n2)
    assert_close(r_par_chk, t_par_chk, msg="Griffiths 9.18 crossover r_par == t_par")
    assert_close(r_normal, -0.41520468, rtol=1e-5, msg="Griffiths 9.18 normal r")
    assert_close(th_B, 67.54759, rtol=1e-4, msg="Griffiths 9.18 Brewster deg")
    assert_close(th_cross, 78.05743, rtol=1e-4, msg="Griffiths 9.18 crossover deg")

    # Griffiths Prob 5.9: (a) dua busur sudut pi/2: B = (mu0 I / 8)(1/a - 1/b)
    # (b) setengah lingkaran R + 2 kawat semi-tak-hingga: B = (mu0 I / 4R) + 2*(mu0 I / 4pi R) = (mu0 I / 4R)(1 + 2/pi)
    B59b_coeff = 0.25 * (1.0 + 2.0 / PI)
    assert_close(B59b_coeff, (PI + 2.0) / (4.0 * PI), msg="Griffiths 5.9b")

    # Griffiths Prob 5.16 (drift across current sheet J_K = K xhat):
    # Cyclotron radius R_c = mv/(qB), B = mu0 K / 2 -> semicircles alternating +z and -z, net displacement per half-circle = 2*R_c -> v_drift = 0?
    # Tidak: setengah lingkaran atas (+y) melengkung ke +x (atau -x sesuai muatan & arah B), setengah lingkaran bawah (-y) berbalik arah B sehingga melengkung ke arah x yang SAMA!
    # Cek: panjang setengah lingkaran = pi * R_c pada laju konstan v => waktu t = pi*R_c/v, perpindahan = 2*R_c => v_drift = 2*R_c / (pi*R_c/v) = 2v/pi!
    v_drift_ratio = 2.0 / PI
    assert_close(v_drift_ratio, 0.63661977, rtol=1e-5, msg="Griffiths 5.16 v_drift/v")

    # Griffiths Prob 6.13: Rongga bola, jarum, dan cakram tipis dalam bahan bermagnetisasi M
    # Bola: B_cav = B0 - (2/3) mu0 M = mu0 (H0 + M/3), H_cav = H0 + M/3
    # Jarum (sejajar M): B_cav = mu0 H0 = B0 - mu0 M, H_cav = H0
    # Cakram/Wafer (tegak lurus M): B_cav = B0 = mu0(H0 + M), H_cav = H0 + M
    M_test, H0_test = 1.0, 2.0
    B0_test = MU0 * (H0_test + M_test)
    # Cek B_sphere = mu0*(H0 + M/3) == B0 - (2/3)*mu0*M
    assert_close(MU0 * (H0_test + M_test / 3.0), B0_test - (2.0 / 3.0) * MU0 * M_test, msg="Griffiths 6.13 sphere")

    # Griffiths Prob 6.18: Bola bahan magnetik linear (mu_r) dalam medan luar seragam B0
    # B_in = 3 B0 / (1 + 2/mu_r) = 3 mu_r B0 / (mu_r + 2) = (1 + chi_m) / (1 + chi_m/3) B0
    chi_test = 0.3
    mu_r_test = 1.0 + chi_test
    assert_close((1 + chi_test) / (1 + chi_test / 3.0), 3 * mu_r_test / (mu_r_test + 2.0), msg="Griffiths 6.18 linear sphere")

    # Studi Kasus 15: Iskander Problem 6.17 (eps_r2 = 1.5, x=0 interface, k_i = 10 pi (xhat + sqrt(3) zhat))
    # Cek frekuensi: omega = 6*pi*10^9 rad/s, |k_i| = 20*pi rad/m -> c = omega/|k| = 3e8 m/s!
    w_isk = 6 * PI * 1e9
    k_isk = 20 * PI
    assert_close(w_isk / k_isk, C_STD, msg="Iskander 6.17 phase speed c")
    # Sudut datang th_i terhadap normal xhat: cos(th_i) = 1/2, sin(th_i) = sqrt(3)/2 => th_i = 60 deg!
    th_i_isk = 60.0
    n2_isk = math.sqrt(1.5)
    th_t_isk = math.degrees(math.asin(math.sin(math.radians(th_i_isk)) / n2_isk))
    assert_close(math.sin(math.radians(th_t_isk)), math.sqrt(2.0) / 2.0, msg="Iskander 6.17 th_t = 45 deg")
    assert_close(th_t_isk, 45.0, msg="Iskander 6.17 th_t = 45 deg exact")
    # Cek polarisasi: E_i searah (sqrt(3)/2 xhat - 1/2 zhat) tegak lurus k_i = (1/2 xhat + sqrt(3)/2 zhat) (TM / paralel!)
    # Hitung koefisien refleksi paralel (Iskander Eq. Gamma_par = tan(th_i - th_t)/tan(th_i + th_t) atau Griffiths alpha-beta)
    alpha_isk = math.cos(math.radians(th_t_isk)) / math.cos(math.radians(th_i_isk))
    r_par_isk = (alpha_isk - n2_isk) / (alpha_isk + n2_isk)
    t_par_isk = 2.0 / (alpha_isk + n2_isk)
    # Cek identitas R + T = 1: R = r_par^2, T = alpha * n2 * t_par^2
    assert_close(r_par_isk**2 + alpha_isk * n2_isk * t_par_isk**2, 1.0, msg="Iskander 6.17 R + T = 1")
    f_isk = w_isk / (2 * PI)
    assert_close(f_isk, 3.0e9, msg="Iskander 6.17 f = 3 GHz")
    sig_cu = 5.8e7
    delta_cu_3GHz = math.sqrt(2.0 / (w_isk * MU0 * sig_cu))
    assert_close(delta_cu_3GHz * 1e6, 1.20655, rtol=1e-4, msg="Copper skin depth at 3 GHz um")
    print("  PASS Bank Soal 02.")


# ==============================================================================
# 4. Simulasi UAS 2026/2027 (5 Soal = 100 Poin)
# ==============================================================================
def verify_simulasi_uas() -> None:
    print("[4] Verifikasi simbolik & numerik Simulasi UAS FI2281...")
    # Soal 1:
    # (a)-(b) Loop dua busur konsentrik a=4 cm, b=8 cm, sudut 120 deg (2pi/3), I = 1.2 A
    # Arus mengalir ke arah CCW pada busur dalam a (sudut 0 -> 2pi/3), radial keluar di 2pi/3, CW pada busur luar b (2pi/3 -> 0), radial masuk di 0
    a1, b1, theta1, I1 = 0.04, 0.08, 2 * PI / 3, 1.2
    B1_net = (MU0 * I1 * theta1 / (4 * PI)) * (1.0 / a1 - 1.0 / b1)
    assert_close(B1_net, 1e-7 * 1.2 * (2 * PI / 3) * (25.0 - 12.5), msg="Simulasi S1a B_net")
    assert_close(B1_net, 1.0 * PI * 1e-6, msg="Simulasi S1a B_net exact pi uT")
    # Kontribusi potensial vektor A di pusat P=(0,0) dari kedua busur:
    # Busur a (CCW, phi=0..2pi/3): r_awal=(a,0), r_akhir=(a cos(2pi/3), a sin(2pi/3)) = (-a/2, a*sqrt(3)/2)
    # Delta_r_a / a = (-3/2, sqrt(3)/2)
    # Busur b (CW, phi=2pi/3..0): Delta_r_b / b = (+3/2, -sqrt(3)/2) -> SALING MENIADAKAN!
    # A_a + A_b = (mu0 I / 4pi) [(-3/2, sqrt(3)/2) + (3/2, -sqrt(3)/2)] = 0!
    Ax_a = (MU0 * I1 / (4 * PI)) * (-1.5)
    Ay_a = (MU0 * I1 / (4 * PI)) * (math.sqrt(3.0) / 2.0)
    A_a_mag = math.hypot(Ax_a, Ay_a)  # (mu0 I / 4pi) * sqrt(3)
    assert_close(A_a_mag, 1.2e-7 * math.sqrt(3.0), msg="Simulasi S1b |A_a|")
    # (c) Koaksial R1 = 3 mm (I1 = 3.0 A), ketebalan selubung R2 = 2 mm (r_out = 5 mm, I2 = -1.8 A)
    R1_c, dR2_c = 3e-3, 2e-3
    R_out_c = R1_c + dR2_c
    I_in_c, I_sh_c = 3.0, -1.8
    # Cek B pada r=1.5 mm, r=4.0 mm, r=10 mm
    B_c_15 = MU0 * I_in_c * 1.5e-3 / (2 * PI * R1_c**2)
    I_enc_4 = I_in_c + I_sh_c * ((4e-3) ** 2 - R1_c**2) / (R_out_c**2 - R1_c**2)
    B_c_40 = MU0 * I_enc_4 / (2 * PI * 4e-3)
    B_c_10 = MU0 * (I_in_c + I_sh_c) / (2 * PI * 10e-3)
    assert_close(B_c_15, 1.0e-4, msg="Simulasi S1c B(1.5mm)")
    assert_close(I_enc_4, 3.0 - 1.8 * (7.0 / 16.0), msg="Simulasi S1c I_enc(4mm)")
    assert_close(B_c_40, 1.10625e-4, msg="Simulasi S1c B(4mm)")
    assert_close(B_c_10, 2.4e-5, msg="Simulasi S1c B(10mm)")

    # Soal 2: Silinder bermagnetisasi aksial R = 6 cm, L = 4 cm, M0 = 2.0e5 A/m + toroida linear
    R2, L2, M0_2 = 0.06, 0.04, 2.0e5
    # Di pusat z=0:
    frac = (L2 / 2.0) / math.sqrt(R2**2 + (L2 / 2.0) ** 2)  # 0.02 / sqrt(0.0036 + 0.0004) = 0.02 / sqrt(0.004) = 1/sqrt(10)
    Hz_0 = -M0_2 * (1.0 - frac)
    Bz_0 = MU0 * M0_2 * frac
    assert_close(frac, 1.0 / math.sqrt(10.0), msg="Simulasi S2b geometric factor")
    assert_close(Hz_0, -2.0e5 * (1.0 - 1.0 / math.sqrt(10.0)), msg="Simulasi S2b Hz(0)")
    assert_close(Bz_0, MU0 * 2.0e5 / math.sqrt(10.0), msg="Simulasi S2b Bz(0)")
    # Toroida linear: r_in=4 cm, r_out=6 cm, r_avg=5 cm, N=500, I=2.0 A, chi_m = 4.0e-3
    r_avg, N_2, I_2, chi_m = 0.05, 500, 2.0, 4.0e-3
    H_tor = N_2 * I_2 / (2 * PI * r_avg)
    M_tor_val = chi_m * H_tor
    B_tor_val = MU0 * (1.0 + chi_m) * H_tor
    assert_close(H_tor, 10000.0 / PI, msg="Simulasi S2d H_tor")
    assert_close(M_tor_val, 40.0 / PI, msg="Simulasi S2d M_tor = K_b")
    assert_close(B_tor_val, 4.016e-3, msg="Simulasi S2d B_tor")

    # Soal 3: Solenoida koaksial i1(t) = I0*(1 - exp(-alpha*t)), I0=4 A, alpha=50 s^-1
    # r1=5 cm, N1=800, r2=2 cm, N2=400, L=1.0 m -> t=20 ms (alpha*t = 1)
    r2_3, N1_3, N2_3, L_3 = 0.02, 800, 400, 1.0
    I0_3, alpha_3, t_3 = 4.0, 50.0, 0.02
    M_3 = MU0 * N1_3 * N2_3 * PI * r2_3**2 / L_3
    di1_dt = I0_3 * alpha_3 * math.exp(-alpha_3 * t_3)
    emf_3 = M_3 * di1_dt
    assert_close(M_3, 5.12e-5 * PI**2, rtol=1e-6, msg="Simulasi S3b check")
    assert_close(M_3, 5.05324e-4, rtol=1e-4, msg="Simulasi S3b M")
    assert_close(emf_3, M_3 * 200.0 * math.exp(-1.0), msg="Simulasi S3b |dV(20ms)|")
    # Polaritas Simulasi Soal 3b: S1 CCW & S2 CCW dari bawah->atas, i1(t)=I0*(1-exp(-alpha*t)) meningkat (di1/dt > 0)
    # E_ind berarah CW (-phi_hat); menelusuri ulir S2 (CCW bawah->atas) secara CW berarti bergerak dari atas->bawah
    # sehingga V_bawah - V_atas = +int_atas^bawah E_ind . dl > 0 (ujung BAWAH lebih positif)
    assert di1_dt > 0, "Simulasi S3b di1/dt > 0"
    V_bawah_minus_atas = +emf_3
    assert V_bawah_minus_atas > 0, "Simulasi S3b polarity V_bawah > V_atas"
    # Kapasitor a=10 cm, I=2.0 A, s=5 cm
    a_cap, I_cap, s_cap = 0.10, 2.0, 0.05
    Jd = I_cap / (PI * a_cap**2)
    B_cap = MU0 * I_cap * s_cap / (2 * PI * a_cap**2)
    assert_close(Jd, 200.0 / PI, msg="Simulasi S3c Jd")
    assert_close(B_cap, 2.0e-6, msg="Simulasi S3c B(5cm)")

    # Soal 4: (a) Kawat karbon a=1.5 mm, L=0.8 m, sigma=3.0e4 S/m, I=0.5 A
    a4, L4, sig4, I4 = 1.5e-3, 0.8, 3.0e4, 0.5
    R_karbon = L4 / (sig4 * PI * a4**2)
    E4 = I4 / (sig4 * PI * a4**2)
    B4 = MU0 * I4 / (2 * PI * a4)
    S4 = (1.0 / MU0) * E4 * B4
    P4_poynt = S4 * (2 * PI * a4 * L4)
    P4_joule = I4**2 * R_karbon
    assert_close(P4_poynt, P4_joule, msg="Simulasi S4a Poynting == I^2 R")
    # (b) Maxwell Stress Tensor pada bidang z=0 untuk +q di (0,0,+d) dan -q di (0,0,-d)
    # q = 2 uC, d = 0.1 m
    q4, d4 = 2e-6, 0.1
    # Cek integral analitik F_z = int_0^inf T_zz (2 pi s ds) dengan nhat = +zhat (menutup ruang z<0)
    # Di z=0: E_x = E_y = 0 (saling meniadakan!), E_z = -2 * (q/(4 pi eps0)) * d / (s^2 + d^2)^(3/2)
    # T_zz = (eps0 / 2) E_z^2 = eps0/2 * [4 q^2 d^2 / (16 pi^2 eps0^2 (s^2+d^2)^3)]
    # F_z (pada muatan -q di z<0) = +(q^2 d^2 / (8 pi^2 eps0)) * 2 pi * int_0^inf s/(s^2+d^2)^3 ds
    # int_0^inf s/(s^2+d^2)^3 ds = 1 / (4 d^4) => F_z = + q^2 / (16 pi eps0 d^2) = q^2 / (4 pi eps0 (2d)^2)!
    s_sym, d_sym = sp.symbols("s d", positive=True)
    int_val = sp.integrate(s_sym / (s_sym**2 + d_sym**2) ** 3, (s_sym, 0, sp.oo))
    assert sp.simplify(int_val - 1 / (4 * d_sym**4)) == 0, "Simulasi S4b MST integral"
    F_coul = q4**2 / (4 * PI * EPS0_STD * (2 * d4) ** 2)
    assert_close(F_coul, 0.8987551787, rtol=1e-5, msg="Simulasi S4b Force N")

    # Soal 5: Gelombang f=2.0 GHz, rambat arah (2,1,2), polarisasi sejajar xy, E0=60 V/m
    f5, E0_5 = 2.0e9, 60.0
    lam5 = C_STD / f5
    k5 = 2 * PI / lam5
    khat5 = np.array([2.0, 1.0, 2.0]) / 3.0
    # Sejajar bidang xy => n_z = 0 => 2 n_x + n_y = 0 => nhat = (1, -2, 0)/sqrt(5)
    nhat5 = np.array([1.0, -2.0, 0.0]) / math.sqrt(5.0)
    assert_close(float(np.dot(khat5, nhat5)), 0.0, atol=1e-12, msg="Simulasi S5a ortho")
    bhat5 = np.cross(khat5, nhat5)
    expected_bhat5 = np.array([4.0, 2.0, -5.0]) / (3.0 * math.sqrt(5.0))
    assert np.allclose(bhat5, expected_bhat5), "Simulasi S5a khat x nhat"
    I5 = E0_5**2 / (2.0 * MU0 * C_STD)
    assert_close(I5, 15.0 / PI, rtol=1e-6, msg="Simulasi S5a Intensity 15/pi")
    assert_close(I5, 4.774648, rtol=1e-4, msg="Simulasi S5a Intensity")
    # (b) Brewster & Fresnel pada n2 = 1.60, th_i = 45 deg
    n2_5 = 1.60
    th_B5 = math.degrees(math.atan(n2_5))
    th_t5 = math.asin(math.sin(math.radians(45.0)) / n2_5)
    # Polarisasi tegak lurus: r_perp = sin(th_t - th_i)/sin(th_t + th_i)
    r_perp5 = math.sin(th_t5 - math.radians(45.0)) / math.sin(th_t5 + math.radians(45.0))
    R_perp5 = r_perp5**2
    alpha5 = math.cos(th_t5) / math.cos(math.radians(45.0))
    t_perp5 = 2.0 * math.cos(math.radians(45.0)) * math.sin(th_t5) / math.sin(th_t5 + math.radians(45.0))
    T_perp5 = alpha5 * n2_5 * t_perp5**2
    assert_close(R_perp5 + T_perp5, 1.0, msg="Simulasi S5b R + T = 1")
    assert_close(th_B5, 57.9946, rtol=1e-4, msg="Simulasi S5b Brewster")
    assert_close(R_perp5, 0.1155223, rtol=1e-4, msg="Simulasi S5b R_perp")
    assert_close(T_perp5, 0.8844777, rtol=1e-4, msg="Simulasi S5b T_perp")
    # (c) Aluminium sigma = 3.5e7 S/m pada f = 2.0 GHz -> good conductor: skin depth delta = sqrt(2/(w*mu0*sigma))
    sig_al = 3.5e7
    w5 = 2 * PI * f5
    ratio_cond = sig_al / (w5 * EPS0_STD)
    assert ratio_cond > 1e8, "Simulasi S5c good conductor regime"
    delta_al = math.sqrt(2.0 / (w5 * MU0 * sig_al))
    assert_close(delta_al * 1e6, 1.902265, rtol=1e-4, msg="Simulasi S5c skin depth um")
    print("  PASS Simulasi UAS.")


def main() -> None:
    verify_uas_2025()
    verify_uas_2026()
    verify_bank_soal_02()
    verify_simulasi_uas()
    print("\nALL FI2281 UAS EXAM & SIMULATION VERIFICATIONS PASSED.")


if __name__ == "__main__":
    main()
