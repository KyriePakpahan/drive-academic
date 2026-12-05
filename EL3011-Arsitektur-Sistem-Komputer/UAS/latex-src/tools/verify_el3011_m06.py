#!/usr/bin/env python3
"""
Mathematical, bitwise, integer, CPU-performance, and IEEE-754 floating-point
verifier for EL3011 Modul 06 (Teori Dasar Komputer: Kinerja CPU, Integer, IEEE-754).
"""
import math
import struct


def u_to_t(val: int, w: int) -> int:
    mask = (1 << w) - 1
    v = val & mask
    sign_bit = 1 << (w - 1)
    return v - (1 << w) if (v & sign_bit) else v


def t_to_u(val: int, w: int) -> int:
    return val & ((1 << w) - 1)


def c_shift_fun1(word: int, shift_bits: int = 27) -> int:
    """Equivalent of (int)((((unsigned)word) << shift_bits) >> shift_bits) in 32-bit C."""
    u = word & 0xFFFFFFFF
    shifted_left = (u << shift_bits) & 0xFFFFFFFF
    shifted_right = shifted_left >> shift_bits  # logical right shift on unsigned
    return u_to_t(shifted_right, 32)


def c_shift_fun2(word: int, shift_bits: int = 27) -> int:
    """Equivalent of (((int)word) << shift_bits) >> shift_bits in 32-bit C."""
    u = (word & 0xFFFFFFFF)
    s_shifted = u_to_t((u << shift_bits) & 0xFFFFFFFF, 32)
    return s_shifted >> shift_bits  # arithmetic right shift in Python ints


def fp32_to_hex(val: float) -> str:
    return f"0x{struct.unpack('>I', struct.pack('>f', val))[0]:08X}"


def hex_to_fp32(hex_val: int) -> float:
    return struct.unpack('>f', struct.pack('>I', hex_val & 0xFFFFFFFF))[0]


def decode_ieee(bits: int, k: int, n: int):
    """Exact decoder for (1, k, n) IEEE-754 style floating point."""
    mask_n = (1 << n) - 1
    mask_k = (1 << k) - 1
    s = (bits >> (k + n)) & 1
    exp = (bits >> n) & mask_k
    frac = bits & mask_n
    bias = (1 << (k - 1)) - 1
    sign = -1 if s else 1
    if exp == mask_k:
        if frac == 0:
            return ("inf", s, exp, frac, bias, math.inf * sign)
        return ("nan", s, exp, frac, bias, math.nan)
    elif exp == 0:
        E = 1 - bias
        M = frac / (1 << n)
        return ("denorm", s, exp, frac, bias, sign * M * (2.0 ** E), M, E)
    else:
        E = exp - bias
        M = 1.0 + frac / (1 << n)
        return ("norm", s, exp, frac, bias, sign * M * (2.0 ** E), M, E)


def round_to_even_frac(val_num: int, val_den: int, frac_bits: int) -> tuple[int, int]:
    """Round non-negative rational val_num/val_den to frac_bits after binary point (round-to-even)."""
    # Scale by 2^frac_bits: exact integer division + remainder
    scaled_num = val_num * (1 << frac_bits)
    q, rem = divmod(scaled_num, val_den)
    twice_rem = 2 * rem
    if twice_rem > val_den:
        q += 1
    elif twice_rem == val_den and (q & 1) == 1:
        q += 1
    return q, (1 << frac_bits)


def verify_section1_power_yield_and_cpu_performance():
    print("[M06.1-2] Memeriksa Power Wall, Yield Wafer, Iron Law, Amdahl, Jebakan MIPS, & SPECratio...")
    # Contoh 6.1(a): Power Wall (single-core overclock vs dual-core transition)
    p0 = 100.0
    p_single_oc = p0 * (1.10 ** 2) * 1.25
    p_dual = p0 * 2.0 * (0.80 ** 2) * 0.75
    assert math.isclose(p_single_oc, 151.25, rel_tol=1e-12)
    assert math.isclose(p_dual, 96.0, rel_tol=1e-12)

    # Contoh 6.1(b): Silicon wafer yield and die cost
    wafer_area = 700.0
    wafer_cost = 6000.0
    defect_density = 0.4
    yield_a = 1.0 / ((1.0 + defect_density * 1.0 / 2.0) ** 2)
    good_a = (wafer_area / 1.0) * yield_a
    cost_a = wafer_cost / good_a
    yield_b = 1.0 / ((1.0 + defect_density * 2.0 / 2.0) ** 2)
    good_b = (wafer_area / 2.0) * yield_b
    cost_b = wafer_cost / good_b
    assert math.isclose(yield_a, 1.0 / 1.44, rel_tol=1e-12)
    assert math.isclose(cost_a, 6000.0 * 1.44 / 700.0, rel_tol=1e-12)
    assert math.isclose(yield_b, 1.0 / 1.96, rel_tol=1e-12)
    assert math.isclose(cost_b, 33.60, rel_tol=1e-12)
    assert cost_b / cost_a > 2.70  # superlinear cost jump

    # Contoh 6.2: CPU A vs CPU B (Iron Law)
    # Program IC = 2.0e9 instructions: 50% ALU (1 cyc), 20% Load (3 cyc), 10% Store (2 cyc), 20% Branch (2 cyc)
    ic_a = 2.0e9
    cpi_a = 0.50 * 1 + 0.20 * 3 + 0.10 * 2 + 0.20 * 2
    assert math.isclose(cpi_a, 1.70, rel_tol=1e-12)
    f_a = 2.5e9  # 2.5 GHz -> T_clk = 0.4 ns
    t_a = ic_a * cpi_a / f_a
    assert math.isclose(t_a, 1.36, rel_tol=1e-12)  # 1.36 s

    # CPU B: compiler reduces ALU instruction count by 20% (new IC = 0.9 * IC_a = 1.8e9),
    # higher f_clk = 3.0 GHz, Load penalty grows to 4 cyc, Branch stays 2 cyc, Store 2 cyc
    # Original counts: 1.0e9 ALU, 0.4e9 Load, 0.2e9 Store, 0.4e9 Branch -> 0.8e9 ALU + 0.4e9 Load + 0.2e9 Store + 0.4e9 Branch = 1.8e9
    ic_b = 1.8e9
    cycles_b = 0.8e9 * 1 + 0.4e9 * 4 + 0.2e9 * 2 + 0.4e9 * 2
    cpi_b = cycles_b / ic_b
    assert math.isclose(cpi_b, 3.6 / 1.8, rel_tol=1e-12)
    assert math.isclose(cpi_b, 2.0, rel_tol=1e-12)
    f_b = 3.0e9
    t_b = ic_b * cpi_b / f_b
    assert math.isclose(t_b, 1.20, rel_tol=1e-12)
    speedup_b_vs_a = t_a / t_b
    assert math.isclose(speedup_b_vs_a, 1.36 / 1.20, rel_tol=1e-12)  # 1.1333x

    # Contoh 6.3: Amdahl's Law
    # Program 100 s: 60 s FP/matmul (f=0.60), 40 s other (unaffected).
    # (a) Speedup 4x on FP: T_new = 60/4 + 40 = 55 s, S_overall = 100/55 = 20/11 = 1.818x
    t_new_4 = 60.0 / 4.0 + 40.0
    s_4 = 100.0 / t_new_4
    assert math.isclose(t_new_4, 55.0)
    assert math.isclose(s_4, 1.0 / ((1 - 0.6) + 0.6 / 4.0), rel_tol=1e-12)
    # (b) Can we reach 3x overall speedup (T_target = 33.33 s) just by accelerating FP?
    # Limit s -> inf: S_max = 1 / (1 - 0.60) = 2.5x < 3.0x -> IMPOSSIBLE!
    s_max = 1.0 / (1.0 - 0.60)
    assert math.isclose(s_max, 2.5)

    # Contoh 6.4(a): Jebakan MIPS
    f_clk = 4.0e9
    ic1 = 1.0e9 + 0.1e9 + 0.1e9
    cyc1 = 1.0e9 * 1 + 0.1e9 * 2 + 0.1e9 * 3
    cpi1 = cyc1 / ic1
    t1 = cyc1 / f_clk
    mips1 = ic1 / (t1 * 1e6)
    ic2 = 1.5e9 + 0.1e9 + 0.1e9
    cyc2 = 1.5e9 * 1 + 0.1e9 * 2 + 0.1e9 * 3
    cpi2 = cyc2 / ic2
    t2 = cyc2 / f_clk
    mips2 = ic2 / (t2 * 1e6)
    assert math.isclose(cpi1, 1.25) and math.isclose(t1, 0.375) and math.isclose(mips1, 3200.0)
    assert math.isclose(t2, 0.500) and math.isclose(mips2, 3400.0)
    assert mips2 > mips1 and t2 > t1  # paradox verified!

    # Contoh 6.4(b): SPECratio Geometric Mean invariance
    tx = (10.0, 100.0)
    ty = (20.0, 25.0)
    # Normalize to X:
    rx_refx = [tx[i] / tx[i] for i in range(2)]
    ry_refx = [tx[i] / ty[i] for i in range(2)]
    gm_x_refx = math.sqrt(rx_refx[0] * rx_refx[1])
    gm_y_refx = math.sqrt(ry_refx[0] * ry_refx[1])
    am_y_refx = sum(ry_refx) / 2.0
    # Normalize to Y:
    rx_refy = [ty[i] / tx[i] for i in range(2)]
    ry_refy = [ty[i] / ty[i] for i in range(2)]
    gm_x_refy = math.sqrt(rx_refy[0] * rx_refy[1])
    gm_y_refy = math.sqrt(ry_refy[0] * ry_refy[1])
    am_x_refy = sum(rx_refy) / 2.0
    assert math.isclose(gm_y_refx / gm_x_refx, math.sqrt(2.0), rel_tol=1e-12)
    assert math.isclose(gm_y_refy / gm_x_refy, math.sqrt(2.0), rel_tol=1e-12)
    assert am_y_refx > 1.0 and am_x_refy > 1.0  # arithmetic mean contradicts itself!

    # Latihan 6.1 check (Power Wall & Yield)
    p_lat61 = 90.0 * 2.0 * ((0.9 / 1.2) ** 2) * (2.4 / 3.0)
    assert math.isclose(p_lat61, 81.0, rel_tol=1e-12)
    y_lat61 = 1.0 / ((1.0 + 0.5 * 0.8 / 2.0) ** 2)
    good_lat61 = (500.0 / 0.8) * y_lat61
    cost_lat61 = 5000.0 / good_lat61
    assert math.isclose(y_lat61, 1.0 / 1.44, rel_tol=1e-12)
    assert math.isclose(cost_lat61, 5000.0 * 1.44 / 625.0, rel_tol=1e-12)
    assert math.isclose(cost_lat61, 11.52, rel_tol=1e-12)

    # Latihan 6.2 check (SPECratio)
    gm_p = math.sqrt((100.0 / 20.0) * (160.0 / 80.0))
    gm_q = math.sqrt((100.0 / 40.0) * (160.0 / 20.0))
    assert math.isclose(gm_p, math.sqrt(10.0), rel_tol=1e-12)
    assert math.isclose(gm_q, math.sqrt(20.0), rel_tol=1e-12)
    assert math.isclose(gm_q / gm_p, math.sqrt(2.0), rel_tol=1e-12)

    # Latihan 6.3 check (formerly 6.1)
    # Program 100 s: 70% vector/parallelizable (f = 0.70). Speedup vector = 5x -> T_new = 70/5 + 30 = 44 s, S = 100/44 = 2.2727x; S_max = 1/0.3 = 3.333x
    assert math.isclose(100.0 / (70.0 / 5.0 + 30.0), 25.0 / 11.0, rel_tol=1e-12)
    assert math.isclose(1.0 / 0.30, 10.0 / 3.0, rel_tol=1e-12)
    print("  PASS M06.1-2: PowerWall, Yield ($12.34 vs $33.60), Iron Law, Amdahl, MIPS trap, SPEC GM")


def verify_section2_bits_and_shifts():
    print("[M06.2] Memeriksa hex, bitwise vs logika, shifting/casting, dan little-endian...")
    # Tugas 2 hex arithmetic
    assert 0x503C + 0x8 == 0x5044
    assert 0x503C - 0x40 == 0x4FFC
    assert 0x503C + 64 == 0x507C
    assert 0x50EA - 0x503C == 0x00AE

    # Tugas 2 bitwise vs logical on 8-bit x=0x66, y=0x39
    x, y = 0x66, 0x39
    assert (x & y) == 0x20
    assert (x | y) == 0x7F
    assert ((~x & 0xFF) | (~y & 0xFF)) == 0xDF
    assert (x & int(not y)) == 0x00
    assert int(bool(x) and bool(y)) == 1
    assert int(bool(x) or bool(y)) == 1
    assert int((not x) or (not y)) == 0
    assert int(bool(x) and bool(~y & 0xFF)) == 1

    # Tugas 2 shift table (8-bit): 0xC3, 0x75, 0x87, 0x66
    for val, shl3, lshr2, ashr2 in [
        (0xC3, 0x18, 0x30, 0xF0),
        (0x75, 0xA8, 0x1D, 0x1D),
        (0x87, 0x38, 0x21, 0xE1),
        (0x66, 0x30, 0x19, 0x19),
    ]:
        assert ((val << 3) & 0xFF) == shl3
        assert (val >> 2) == lshr2
        assert ((u_to_t(val, 8) >> 2) & 0xFF) == ashr2

    # Tugas 3 fun1/fun2 (32-bit shift by 27 -> extracts low 5 bits: [0..15] pos, [16..31] neg in fun2!)
    assert [(w, c_shift_fun1(w, 27), c_shift_fun2(w, 27)) for w in [15, 16, 31, 32]] == [
        (15, 15, 15),
        (16, 16, -16),
        (31, 31, -1),
        (32, 0, 0),
    ]

    # Tutorial 23/10/2026 fun1/fun2 (32-bit shift by 26 -> low 6 bits: [0..31] vs [32..63])
    assert [(w, c_shift_fun1(w, 26), c_shift_fun2(w, 26)) for w in [31, 32, 63, 100]] == [
        (31, 31, 31),
        (32, 32, -32),
        (63, 63, -1),
        (100, 36, -28),  # 100 & 0x3F = 36 = 0b100100 -> signed 6-bit = -28!
    ]

    # Little-Endian memory check (Tutorial 23/10/2026 No. 4a)
    mem = [0xF4, 0x01, 0x38, 0xFF, 0x40, 0xC5, 0x00, 0x3E]
    A_raw = mem[0] | (mem[1] << 8)
    B_raw = mem[2] | (mem[3] << 8)
    A = u_to_t(A_raw, 16)
    B = u_to_t(B_raw, 16)
    assert A == 500 and A_raw == 0x01F4
    assert B == -200 and B_raw == 0xFF38
    op1 = u_to_t(((A >> 2) + (~B)) & 0xFFFF, 16)
    op2 = u_to_t(A & B, 16)
    op3 = int((A ^ B) < (A | B))
    assert (op1, op1 & 0xFFFF) == (324, 0x0144)
    assert (op2, op2 & 0xFFFF) == (304, 0x0130)
    assert (op3, op3 & 0xFFFF) == (1, 0x0001)
    # Verify byte write at 0x2008..0x2009 little endian for 0x0144 -> 0x44, 0x01
    assert (op1 & 0xFF, (op1 >> 8) & 0xFF) == (0x44, 0x01)
    print("  PASS M06.2: Hex arith, bitwise/logical, shifts, fun1/fun2, Little-Endian 16-bit")


def verify_section3_integers():
    print("[M06.3] Memeriksa Unsigned, Two's Complement, Overflow, Perkalian Modular, Casting...")
    # Extreme values w=4, w=6, w=32
    for w, umax, tmax, tmin in [(4, 15, 7, -8), (6, 63, 31, -32), (32, 0xFFFFFFFF, 0x7FFFFFFF, -0x80000000)]:
        assert (1 << w) - 1 == umax
        assert (1 << (w - 1)) - 1 == tmax
        assert -(1 << (w - 1)) == tmin
        assert t_to_u(-1, w) == umax

    # Kuis 01 / Tugas 3b 4-bit problems
    # Row 1: x=1010, y=0101 -> (x+y)
    # Row 2: x=1111, y=0100 -> (y&x) + ~x
    # Row 3: x=1001, y=1000 -> (x^x) | y
    # Row 4: x=1000, y=0000 -> x && (y-x)
    # Row 5: x=0110, y=1001 -> x & !y
    # Row 6 (Tugas 3): x=0110, y=0011 -> x && ~y  ; (Kuis 01): x=0110, y=0011 -> x * (~y)
    w = 4
    rows = [
        (0b1010, 0b0101, lambda x, y: (x + y) & 0xF, 0b1111, 15, -1),
        (0b1111, 0b0100, lambda x, y: ((y & x) + (~x & 0xF)) & 0xF, 0b0100, 4, 4),
        (0b1001, 0b1000, lambda x, y: ((x ^ x) | y) & 0xF, 0b1000, 8, -8),
        (0b1000, 0b0000, lambda x, y: 1 if (x != 0 and ((y - x) & 0xF) != 0) else 0, 0b0001, 1, 1),
        (0b0110, 0b1001, lambda x, y: (x & (0 if y != 0 else 1)) & 0xF, 0b0000, 0, 0),
        (0b0110, 0b0011, lambda x, y: 1 if (x != 0 and (~y & 0xF) != 0) else 0, 0b0001, 1, 1),
        (0b0110, 0b0011, lambda x, y: (x * (~y & 0xF)) & 0xF, 0b1000, 8, -8),  # 6 * 12 = 72 = 0x48 -> 0x8 (-8)
    ]
    for xv, yv, fn, exp_b, exp_u, exp_t in rows:
        res = fn(xv, yv)
        assert res == exp_b
        assert res == exp_u
        assert u_to_t(res, w) == exp_t

    # Tutorial 1c: w = 5-bit unsigned & signed addition with overflow check
    # (11010, 10110), (01101, 00110), (10011, 01110), (11111, 00001)
    tut_add_5 = []
    for xb, yb in [(0b11010, 0b10110), (0b01101, 0b00110), (0b10011, 0b01110), (0b11111, 0b00001)]:
        xu, yu = xb, yb
        xs, ys = u_to_t(xb, 5), u_to_t(yb, 5)
        su = (xu + yu) & 0x1F
        ovf_u = (xu + yu) >= 32
        ss = u_to_t(su, 5)
        ovf_s = (xs + ys) != ss
        tut_add_5.append((su, ovf_u, ss, ovf_s))
    assert tut_add_5 == [
        (16, True, -16, False),   # -6 + -10 = -16 (no signed ovf!), 26+22=48 -> 16* (unsigned ovf)
        (19, False, -13, True),   # 13 + 6 = 19 (unsigned ok, signed ovf to -13*!)
        (1, True, 1, False),      # -13 + 14 = +1 (unsigned ovf 33->1*, signed ok)
        (0, True, 0, False),      # 31 + 1 = 32 -> 0* (unsigned ovf), -1 + 1 = 0 (signed ok)
    ]

    # Tutorial 2: 3-bit modular multiplication
    mult_3 = []
    for mode, xb, yb in [("U", 0b101, 0b110), ("S", 0b101, 0b110), ("U", 0b011, 0b111), ("S", 0b011, 0b111)]:
        if mode == "U":
            prod_full = xb * yb
            trunc = prod_full & 0x7
            diff = (prod_full != trunc)
            mult_3.append((xb, yb, trunc, trunc, diff))
        else:
            xs, ys = u_to_t(xb, 3), u_to_t(yb, 3)
            prod_full = xs * ys
            trunc = prod_full & 0x7
            val = u_to_t(trunc, 3)
            diff = (prod_full != val)
            mult_3.append((xs, ys, trunc, val, diff))
    assert mult_3 == [
        (5, 6, 0b110, 6, True),    # 5*6=30 -> 6 (differs)
        (-3, -2, 0b110, -2, True), # (-3)*(-2)=+6 -> 6 mod 8 = -2 (differs!)
        (3, 7, 0b101, 5, True),    # 3*7=21 -> 5 (differs)
        (3, -1, 0b101, -3, False), # 3*(-1)=-3 -> 0b101 = -3 (EXACT!)
    ]

    # Latihan 6.3 5-bit checks: x=10110 (-10 / 22), y=10101 (-11 / 21) -> sum_u = 11 (ovf*), sum_t = +11 (neg ovf*)
    x5, y5 = 0b10110, 0b10101
    assert u_to_t(x5, 5) == -10 and u_to_t(y5, 5) == -11
    s5 = (x5 + y5) & 0x1F
    assert s5 == 0b01011 == 11
    assert u_to_t(s5, 5) == 11  # both unsigned AND signed overflow!
    print("  PASS M06.3: 4-bit Kuis01, 5-bit overflow rules, 3-bit mult, signed/unsigned traps")


def verify_section4_ieee754():
    print("[M06.4] Memeriksa IEEE 754 Single/Half/Custom-bit dan Round-to-Even...")
    # Tugas 4 exact cases (Single-precision 1-8-23, Bias=127)
    assert fp32_to_hex(-0.0) == "0x80000000"
    assert fp32_to_hex(-1.0) == "0xBF800000"
    # Smallest Positive Value > 1: s=0, E=0 (exp=127), frac=1 -> 1 + 2^-23 -> 0x3F800001
    assert decode_ieee(0x3F800001, 8, 23)[5] == 1.0 + 2.0 ** (-23)
    # Smallest Positive Value > 0 (Denorm): s=0, exp=0, frac=1 -> 2^-23 * 2^-126 = 2^-149 -> 0x00000001
    assert hex_to_fp32(0x00000001) == 2.0 ** (-149)
    # Largest Positive Denorm: s=0, exp=0, frac=0x7FFFFF -> (1 - 2^-23) * 2^-126 -> 0x007FFFFF
    assert hex_to_fp32(0x007FFFFF) == (1.0 - 2.0 ** (-23)) * (2.0 ** (-126))
    # Largest Positive Norm: s=0, exp=254 (0xFE), frac=0x7FFFFF -> (2 - 2^-23) * 2^127 -> 0x7F7FFFFF
    assert hex_to_fp32(0x7F7FFFFF) == (2.0 - 2.0 ** (-23)) * (2.0 ** 127)
    # +INFINITY
    assert fp32_to_hex(math.inf) == "0x7F800000"
    # -2^-68 -> s=1, M=1.0 (frac=0), E=-68 -> exp = -68 + 127 = 59 = 0x3B -> 0x80000000 | (0x3B << 23) = 0x9D800000
    assert fp32_to_hex(-(2.0 ** (-68))) == "0x9D800000"
    # 1536 = 1.5 * 2^10 -> s=0, E=10 (exp=137=0x89), frac=0.5 (0x400000) -> 0x44C00000
    assert fp32_to_hex(1536.0) == "0x44C00000"
    # -3.75 = -1.875 * 2^1 -> s=1, E=1 (exp=128=0x80), frac=0.875=0.111_2 -> 0x700000 -> 0xC0700000
    assert fp32_to_hex(-3.75) == "0xC0700000"
    # 2^-128 (Denorm!) -> E = -126, M = 2^-2 = 0.25 -> frac = 0x200000, exp=0 -> 0x00200000
    assert fp32_to_hex(2.0 ** (-128)) == "0x00200000"

    # Half-precision (1, 5, 10), Bias = 15 (Tutorial 23/10/2026 No. 4b & 4c)
    c_dec = decode_ieee(0xC540, 5, 10)  # s=1, exp=17 (E=2), frac=0x140=0.3125 -> M=1.3125 -> -5.25
    d_dec = decode_ieee(0x3E00, 5, 10)  # s=0, exp=15 (E=0), frac=0x200=0.5 -> M=1.5 -> +1.5
    e_dec = decode_ieee(0x0280, 5, 10)  # s=0, exp=0 (E=-14), frac=0x280=0.625 -> M=0.625 -> 0.625 * 2^-14
    f_dec = decode_ieee(0x7C00, 5, 10)  # +inf
    assert math.isclose(c_dec[5], -5.25)
    assert math.isclose(d_dec[5], 1.5)
    assert math.isclose(e_dec[5], 0.625 * (2.0 ** (-14)))
    assert f_dec[0] == "inf" and f_dec[1] == 0
    # C * D = -7.875 = -1.96875 * 2^2 -> s=1, exp=17 (10001), frac=0.96875 = 15.5/16 -> 1111100000 = 0x3E0 -> 0xC7E0
    cd_dec = decode_ieee(0xC7E0, 5, 10)
    assert math.isclose(cd_dec[5], -5.25 * 1.5)

    # Custom 8-bit IEEE format (1, 4, 3), Bias = 7 (for Latihan 6.5)
    # 0x5A = 0 1011 010_2 -> s=0, exp=11 (E=4), M = 1 + 2/8 = 1.25 -> V = 1.25 * 16 = 20.0
    # 0xCA = 1 1001 010_2 -> s=1, exp=9 (E=2), M = 1.25 -> V = -1.25 * 4 = -5.0
    # Denorm 0x05 = 0 0000 101_2 -> s=0, exp=0 (E=-6), M = 5/8 -> V = (5/8) * 2^-6 = 5/512
    assert math.isclose(decode_ieee(0x5A, 4, 3)[5], 20.0)
    assert math.isclose(decode_ieee(0xCA, 4, 3)[5], -5.0)
    assert math.isclose(decode_ieee(0x05, 4, 3)[5], 5.0 / 512.0)

    # Round-to-even (CS:APP Practice Problem 2.50 & nearest quarter examples)
    # To 2 frac bits (nearest 1/4):
    # 10.00011_2 (2 + 3/32) -> < half -> down to 10.00_2 (2.0)
    assert round_to_even_frac(0b1000011, 32, 2) == (0b1000, 4)
    # 10.00110_2 (2 + 6/32) -> > half -> up to 10.01_2 (2.25)
    assert round_to_even_frac(0b1000110, 32, 2) == (0b1001, 4)
    # 10.10100_2 (2 + 20/32) -> exact tie (LSB=0) -> down to 10.10_2 (2.5)
    assert round_to_even_frac(0b1010100, 32, 2) == (0b1010, 4)
    # 10.11100_2 (2 + 28/32) -> exact tie (LSB=1) -> up to 11.00_2 (3.0)
    assert round_to_even_frac(0b1011100, 32, 2) == (0b1100, 4)
    # Latihan 6.5 rounding to 3 frac bits (nearest 1/8): 1.101100_2 (exact tie, LSB=1) -> up to 1.110_2
    assert round_to_even_frac(0b1101100, 64, 3) == (0b1110, 8)
    # 1.100100_2 (exact tie, LSB=0) -> down to 1.100_2
    assert round_to_even_frac(0b1100100, 64, 3) == (0b1100, 8)
    print("  PASS M06.4: Single-precision Tugas4 (11 kasus), Half-prec 0xC7E0, Custom 8-bit, Round-to-even")


if __name__ == "__main__":
    verify_section1_power_yield_and_cpu_performance()
    verify_section2_bits_and_shifts()
    verify_section3_integers()
    verify_section4_ieee754()
    print("\nALL EL3011 MODUL 06 VERIFICATIONS PASSED.")
