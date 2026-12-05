#!/usr/bin/env python3
"""Verifikasi matematis, encoder/decoder RV32I, simulator stack/memori, CLA,
datapath Single-Cycle/Multicycle, dan analisis kinerja Pipeline untuk
EL3011 Modul 00, Modul 01, dan Modul 02.

Semua angka pada contoh soal, tabel bit, kode mesin heksadesimal, latensi
jalur kritis, CPI, dan throughput pada modul-00.tex..modul-02.tex wajib
terverifikasi eksak oleh skrip ini.
"""
from fractions import Fraction
import math


def assert_close(a: float, b: float, tol: float = 1e-6, msg: str = "") -> None:
    err = abs(a - b)
    assert err <= tol, f"MISMATCH {msg}: {a} vs {b} (err={err})"


# ==============================================================================
# 1. RV32I Encoder / Decoder & Little-Endian / Stack Simulator (Modul 00)
# ==============================================================================
ABI_REGS = {
    "zero": 0, "ra": 1, "sp": 2, "gp": 3, "tp": 4,
    "t0": 5, "t1": 6, "t2": 7, "s0": 8, "fp": 8, "s1": 9,
    "a0": 10, "a1": 11, "a2": 12, "a3": 13, "a4": 14, "a5": 15, "a6": 16, "a7": 17,
    "s2": 18, "s3": 19, "s4": 20, "s5": 21, "s6": 22, "s7": 23, "s8": 24, "s9": 25,
    "s10": 26, "s11": 27, "t3": 28, "t4": 29, "t5": 30, "t6": 31,
}
for i in range(32):
    ABI_REGS[f"x{i}"] = i

REG_NAMES = [
    "zero", "ra", "sp", "gp", "tp", "t0", "t1", "t2",
    "s0", "s1", "a0", "a1", "a2", "a3", "a4", "a5",
    "a6", "a7", "s2", "s3", "s4", "s5", "s6", "s7",
    "s8", "s9", "s10", "s11", "t3", "t4", "t5", "t6",
]


def reg(name: str) -> int:
    return ABI_REGS[name]


def sext(val: int, bits: int) -> int:
    mask = (1 << bits) - 1
    v = val & mask
    if v & (1 << (bits - 1)):
        v -= (1 << bits)
    return v


def enc_r(funct7: int, rs2: str, rs1: str, funct3: int, rd: str, opcode: int = 0b0110011) -> int:
    return (
        ((funct7 & 0x7F) << 25)
        | ((reg(rs2) & 0x1F) << 20)
        | ((reg(rs1) & 0x1F) << 15)
        | ((funct3 & 0x7) << 12)
        | ((reg(rd) & 0x1F) << 7)
        | (opcode & 0x7F)
    )


def enc_i(imm12: int, rs1: str, funct3: int, rd: str, opcode: int) -> int:
    assert -2048 <= imm12 <= 2047
    return (
        ((imm12 & 0xFFF) << 20)
        | ((reg(rs1) & 0x1F) << 15)
        | ((funct3 & 0x7) << 12)
        | ((reg(rd) & 0x1F) << 7)
        | (opcode & 0x7F)
    )


def enc_s(imm12: int, rs2: str, rs1: str, funct3: int, opcode: int = 0b0100011) -> int:
    assert -2048 <= imm12 <= 2047
    u = imm12 & 0xFFF
    imm_11_5 = (u >> 5) & 0x7F
    imm_4_0 = u & 0x1F
    return (
        (imm_11_5 << 25)
        | ((reg(rs2) & 0x1F) << 20)
        | ((reg(rs1) & 0x1F) << 15)
        | ((funct3 & 0x7) << 12)
        | (imm_4_0 << 7)
        | (opcode & 0x7F)
    )


def enc_b(offset: int, rs2: str, rs1: str, funct3: int, opcode: int = 0b1100011) -> int:
    assert -4096 <= offset <= 4094 and offset % 2 == 0
    u = offset & 0x1FFF
    b12 = (u >> 12) & 1
    b11 = (u >> 11) & 1
    b10_5 = (u >> 5) & 0x3F
    b4_1 = (u >> 1) & 0xF
    return (
        (b12 << 31)
        | (b10_5 << 25)
        | ((reg(rs2) & 0x1F) << 20)
        | ((reg(rs1) & 0x1F) << 15)
        | ((funct3 & 0x7) << 12)
        | (b4_1 << 8)
        | (b11 << 7)
        | (opcode & 0x7F)
    )


def enc_u(imm20: int, rd: str, opcode: int) -> int:
    return ((imm20 & 0xFFFFF) << 12) | ((reg(rd) & 0x1F) << 7) | (opcode & 0x7F)


def enc_j(offset: int, rd: str, opcode: int = 0b1101111) -> int:
    assert -(1 << 20) <= offset <= (1 << 20) - 2 and offset % 2 == 0
    u = offset & 0x1FFFFF
    b20 = (u >> 20) & 1
    b10_1 = (u >> 1) & 0x3FF
    b11 = (u >> 11) & 1
    b19_12 = (u >> 12) & 0xFF
    return (
        (b20 << 31)
        | (b10_1 << 21)
        | (b11 << 20)
        | (b19_12 << 12)
        | ((reg(rd) & 0x1F) << 7)
        | (opcode & 0x7F)
    )


def decode_rv32i(word: int) -> str:
    op = word & 0x7F
    rd = (word >> 7) & 0x1F
    f3 = (word >> 12) & 0x7
    rs1 = (word >> 15) & 0x1F
    rs2 = (word >> 20) & 0x1F
    f7 = (word >> 25) & 0x7F

    if op == 0b0110011:
        r_map = {
            (0b000, 0b0000000): "add",
            (0b000, 0b0100000): "sub",
            (0b001, 0b0000000): "sll",
            (0b010, 0b0000000): "slt",
            (0b011, 0b0000000): "sltu",
            (0b100, 0b0000000): "xor",
            (0b101, 0b0000000): "srl",
            (0b101, 0b0100000): "sra",
            (0b110, 0b0000000): "or",
            (0b111, 0b0000000): "and",
        }
        mn = r_map[(f3, f7)]
        return f"{mn} {REG_NAMES[rd]}, {REG_NAMES[rs1]}, {REG_NAMES[rs2]}"
    if op == 0b0010011:
        if f3 in (0b001, 0b101):
            shamt = rs2
            mn = "slli" if f3 == 0b001 else ("srai" if f7 == 0b0100000 else "srli")
            return f"{mn} {REG_NAMES[rd]}, {REG_NAMES[rs1]}, {shamt}"
        imm = sext(word >> 20, 12)
        i_map = {0b000: "addi", 0b010: "slti", 0b011: "sltiu", 0b100: "xori", 0b110: "ori", 0b111: "andi"}
        return f"{i_map[f3]} {REG_NAMES[rd]}, {REG_NAMES[rs1]}, {imm}"
    if op == 0b0000011:
        imm = sext(word >> 20, 12)
        l_map = {0b000: "lb", 0b001: "lh", 0b010: "lw", 0b100: "lbu", 0b101: "lhu"}
        return f"{l_map[f3]} {REG_NAMES[rd]}, {imm}({REG_NAMES[rs1]})"
    if op == 0b0100011:
        imm = sext(((word >> 25) << 5) | ((word >> 7) & 0x1F), 12)
        s_map = {0b000: "sb", 0b001: "sh", 0b010: "sw"}
        return f"{s_map[f3]} {REG_NAMES[rs2]}, {imm}({REG_NAMES[rs1]})"
    if op == 0b1100011:
        imm13 = (((word >> 31) & 1) << 12) | (((word >> 7) & 1) << 11) | (((word >> 25) & 0x3F) << 5) | (((word >> 8) & 0xF) << 1)
        off = sext(imm13, 13)
        b_map = {0b000: "beq", 0b001: "bne", 0b100: "blt", 0b101: "bge", 0b110: "bltu", 0b111: "bgeu"}
        return f"{b_map[f3]} {REG_NAMES[rs1]}, {REG_NAMES[rs2]}, {off}"
    if op == 0b0110111:
        return f"lui {REG_NAMES[rd]}, 0x{(word >> 12) & 0xFFFFF:05X}"
    if op == 0b0010111:
        return f"auipc {REG_NAMES[rd]}, 0x{(word >> 12) & 0xFFFFF:05X}"
    if op == 0b1101111:
        imm21 = (((word >> 31) & 1) << 20) | (((word >> 12) & 0xFF) << 12) | (((word >> 20) & 1) << 11) | (((word >> 21) & 0x3FF) << 1)
        off = sext(imm21, 21)
        return f"jal {REG_NAMES[rd]}, {off}"
    if op == 0b1100111:
        imm = sext(word >> 20, 12)
        return f"jalr {REG_NAMES[rd]}, {imm}({REG_NAMES[rs1]})"
    raise ValueError(f"Unsupported opcode {op:#09b}")


def verify_modul00() -> None:
    print("[1] Memeriksa RV32I encoder/decoder, Little-Endian, stack, dan struct alignment (Modul 00)...")

    # A. Modul 00 Contoh 0.1 & Latihan encoding/decoding (fresh textbook examples + slide erratum audit)
    # Example 0.1a: R-type sub s3, t1, t2 -> funct7=0100000, rs2=x7(7), rs1=x6(6), f3=000, rd=x19(19), op=0110011
    w_sub = enc_r(0b0100000, "t2", "t1", 0b000, "s3")
    assert w_sub == 0x407309B3, f"sub got {w_sub:#010x}"
    assert decode_rv32i(w_sub) == "sub s3, t1, t2"

    # Example 0.1b: I-type addi s2, s0, -20 -> imm=0xFEC, rs1=x8, f3=000, rd=x18, op=0010011
    w_addi = enc_i(-20, "s0", 0b000, "s2", 0b0010011)
    assert w_addi == 0xFEC40913, f"addi got {w_addi:#010x}"
    assert decode_rv32i(w_addi) == "addi s2, s0, -20"

    # Example 0.1c: S-type sw t1, -12(sp) -> imm=-12 (0xFF4), rs2=x6, rs1=x2, f3=010, op=0100011
    w_sw = enc_s(-12, "t1", "sp", 0b010)
    assert w_sw == 0xFE612A23, f"sw got {w_sw:#010x}"
    assert decode_rv32i(w_sw) == "sw t1, -12(sp)"

    # Example 0.2a: B-type backward loop: 0x0041C: bne s4, s5, L_loop (L_loop = 0x00404 -> offset = -24)
    w_bne_ex = enc_b(-24, "s5", "s4", 0b001)
    assert w_bne_ex == 0xFF5A14E3, f"bne ex got {w_bne_ex:#010x}"
    assert decode_rv32i(w_bne_ex) == "bne s4, s5, -24"

    # Example 0.2b: J-type forward call: 0x01000: jal ra, func (func = 0x024AC -> offset = +0x14AC = +5292)
    w_jal_ex = enc_j(0x024AC - 0x01000, "ra")
    assert w_jal_ex == 0x4AC010EF, f"jal ex got {w_jal_ex:#010x}"
    assert decode_rv32i(w_jal_ex) == "jal ra, 5292"

    # Verify DDCA Ch.6 Slide 141 erratum note (0xCB8C9263 vs 0xCB9C1263)
    assert decode_rv32i(0xCB9C1263) == "bne s8, s9, -2908"
    assert decode_rv32i(0xCB8C9263) == "bne s9, s8, -2908"
    assert enc_b(-2908, "s9", "s8", 0b001) == 0xCB9C1263

    # Verify lui + addi 32-bit constant loading edge case (0xB0BACAFE & 0xDEADBEEF)
    for val32, exp_hi_adj, exp_lo_s in [(0xB0BACAFE, 0xB0BAD, -1282), (0xDEADBEEF, 0xDEADC, -273)]:
        hi = (val32 >> 12) & 0xFFFFF
        lo = val32 & 0xFFF
        assert lo >= 0x800
        hi_adj = (hi + 1) & 0xFFFFF
        assert hi_adj == exp_hi_adj
        lo_signed = sext(lo, 12)
        assert lo_signed == exp_lo_s
        reconstructed = ((hi_adj << 12) + lo_signed) & 0xFFFFFFFF
        assert reconstructed == val32

    # Verify Contoh 0.3 & Latihan 0.1..0.5 encodings
    assert enc_u(0xDEADC, "t0", 0b0110111) == 0xDEADC2B7
    assert enc_i(-273, "t0", 0b000, "t0", 0b0010011) == 0xEEF28293
    assert enc_r(0b0000000, "a1", "a0", 0b000, "t0") == 0x00B502B3  # add t0, a0, a1
    assert enc_i(16, "sp", 0b010, "s0", 0b0000011) == 0x01012403    # lw s0, 16(sp)
    assert enc_b(-16, "zero", "t0", 0b000) == 0xFE0288E3            # beq t0, zero, -16
    assert enc_j(1024, "ra") == 0x400000EF                          # jal ra, 1024
    # Latihan 0.1 extra decode: 0x00C58533 -> add a0, a1, a2; 0xFE810113 -> addi sp, sp, -24
    assert enc_r(0b0000000, "a2", "a1", 0b000, "a0") == 0x00C58533
    assert decode_rv32i(0x00C58533) == "add a0, a1, a2"
    assert enc_i(-24, "sp", 0b000, "sp", 0b0010011) == 0xFE810113
    assert decode_rv32i(0xFE810113) == "addi sp, sp, -24"
    # Latihan 0.2: bge t1, t2, -32 at 0x2020 -> target 0x2000; jal x0, +2048
    assert enc_b(-32, "t2", "t1", 0b101) == 0xFE7350E3
    assert decode_rv32i(0xFE7350E3) == "bge t1, t2, -32"
    assert enc_j(2048, "zero") == 0x0010006F
    assert decode_rv32i(0x0010006F) == "jal zero, 2048"
    # Kisi-kisi C loop + if-else branch verification (0x00400..0x00424)
    assert enc_b(28, "a1", "t1", 0b101) == 0x00B35E63   # bge t1, a1, +28
    assert decode_rv32i(0x00B35E63) == "bge t1, a1, 28"
    assert enc_b(8, "t2", "zero", 0b101) == 0x00705463  # bge zero, t2, +8
    assert decode_rv32i(0x00705463) == "bge zero, t2, 8"
    assert enc_b(-20, "a1", "t1", 0b100) == 0xFEB346E3  # blt t1, a1, -20
    assert decode_rv32i(0xFEB346E3) == "blt t1, a1, -20"
    arr_vals = [-3, 7, 0, 5]
    assert sum(x for x in arr_vals if x > 0) == 12

    # B. Little-Endian memory simulation & lb/lbu/lh/lhu/lw/sb/sw
    mem = bytearray(8192)
    def store_word(addr: int, val: int) -> None:
        for k in range(4):
            mem[addr + k] = (val >> (8 * k)) & 0xFF
    def load_word(addr: int) -> int:
        return sum(mem[addr + k] << (8 * k) for k in range(4))
    def load_byte_s(addr: int) -> int:
        return sext(mem[addr], 8)
    def load_byte_u(addr: int) -> int:
        return mem[addr]
    def load_half_s(addr: int) -> int:
        return sext(mem[addr] | (mem[addr + 1] << 8), 16)
    def load_half_u(addr: int) -> int:
        return mem[addr] | (mem[addr + 1] << 8)

    # Example 0.3: Mem[0x100..0x103] = word 0x8F4A_C219 -> bytes +0=0x19, +1=0xC2, +2=0x4A, +3=0x8F
    store_word(0x100, 0x8F4AC219)
    assert [mem[0x100 + k] for k in range(4)] == [0x19, 0xC2, 0x4A, 0x8F]
    assert load_word(0x100) == 0x8F4AC219
    assert load_byte_u(0x101) == 0xC2
    assert (load_byte_s(0x101) & 0xFFFFFFFF) == 0xFFFFFFC2
    assert load_half_u(0x100) == 0xC219
    assert (load_half_s(0x100) & 0xFFFFFFFF) == 0xFFFFC219
    assert load_half_u(0x102) == 0x8F4A
    assert (load_half_s(0x102) & 0xFFFFFFFF) == 0xFFFF8F4A
    # Store byte sb into 0x101 with 0x35 -> word becomes 0x8F4A_3519
    mem[0x101] = 0x35
    assert load_word(0x100) == 0x8F4A3519

    # C. Recursive factorial(3) stack simulation (matching DDCA Ch.6 #99-102, 8-byte frame per call)
    sp = 0x1000
    frames = []
    def fact_sim(n: int, ret_pc: int) -> int:
        nonlocal sp
        sp -= 8
        store_word(sp + 4, n)
        store_word(sp + 0, ret_pc)
        frames.append((n, sp, ret_pc))
        if n < 2:
            res = 1
        else:
            res = n * fact_sim(n - 1, 0x0041C)
        sp += 8
        return res

    assert fact_sim(3, 0x00200) == 6
    assert sp == 0x1000
    assert frames == [(3, 0xFF8, 0x200), (2, 0xFF0, 0x41C), (1, 0xFE8, 0x41C)]

    # D. Struct Alignment checker (RV32 / ILP32 and 64-bit alignment rules)
    def struct_layout(fields: list[tuple[str, int]]) -> tuple[list[tuple[str, int, int]], int, int]:
        off = 0
        max_align = 1
        out = []
        for fname, fsize in fields:
            align = fsize
            max_align = max(max_align, align)
            if off % align != 0:
                off += align - (off % align)
            out.append((fname, off, fsize))
            off += fsize
        total = off
        if total % max_align != 0:
            total += max_align - (total % max_align)
        return out, total, max_align

    # Struct S_bad: char c (1), int x (4), short s (2), double d (8), char flag (1)
    # 0: c (1), pad 3, 4: x (4), 8: s (2), pad 6, 16: d (8), 24: flag (1), pad 7 -> 32 bytes!
    lay_bad, tot_bad, k_bad = struct_layout([("c", 1), ("x", 4), ("s", 2), ("d", 8), ("flag", 1)])
    assert lay_bad == [("c", 0, 1), ("x", 4, 4), ("s", 8, 2), ("d", 16, 8), ("flag", 24, 1)]
    assert tot_bad == 32 and k_bad == 8

    # Reordered descending: double d (8), int x (4), short s (2), char c (1), char flag (1) -> 16 bytes!
    lay_opt, tot_opt, k_opt = struct_layout([("d", 8), ("x", 4), ("s", 2), ("c", 1), ("flag", 1)])
    assert lay_opt == [("d", 0, 8), ("x", 8, 4), ("s", 12, 2), ("c", 14, 1), ("flag", 15, 1)]
    assert tot_opt == 16 and k_opt == 8

    # 2D Row-Major array int M[4][5] at base 0x10000: M[2][3] = 0x10000 + (2*5 + 3)*4 = 0x10034
    assert 0x10000 + (2 * 5 + 3) * 4 == 0x10034

    # E. RISC-V Green Card format equivalence (SB == B, UJ == J) & ABI register completeness
    gc_formats = {"R", "I", "S", "SB", "U", "UJ"}
    isa_formats = {"R", "I", "S", "B", "U", "J"}
    gc_to_isa = {"R": "R", "I": "I", "S": "S", "SB": "B", "U": "U", "UJ": "J"}
    assert {gc_to_isa[f] for f in gc_formats} == isa_formats
    assert len({ABI_REGS[r] for r in REG_NAMES}) == 32
    assert ABI_REGS["zero"] == 0 and ABI_REGS["ra"] == 1 and ABI_REGS["sp"] == 2 and ABI_REGS["fp"] == 8

    print("  PASS Modul 00: RV32I encoder/decoder, Green Card (SB=B, UJ=J), Little-Endian, stack, struct alignment.")


# ==============================================================================
# 2. ALU, CLA, Single-Cycle & Multicycle CPU Verifier (Modul 01)
# ==============================================================================
def verify_modul01() -> None:
    print("[2] Memeriksa ALU, CLA 16-bit, jalur kritis Single-Cycle, dan Multicycle CPI (Modul 01)...")

    # A. 16-bit Carry-Lookahead Adder (CLA) Example from Mod9 Slide 43
    # A = 0001 1010 0011 0011 (0x1A33), B = 1110 0101 1110 1011 (0xE5EB), c0 = 0
    A16 = 0x1A33
    B16 = 0xE5EB
    assert A16 + B16 == 0x1001E  # C4 = 1, Sum16 = 0x001E
    g_groups = []
    p_groups = []
    for blk in range(4):
        shift = 4 * blk
        a_nib = (A16 >> shift) & 0xF
        b_nib = (B16 >> shift) & 0xF
        g = [(a_nib >> i) & (b_nib >> i) & 1 for i in range(4)]
        p = [((a_nib >> i) | (b_nib >> i)) & 1 for i in range(4)]
        p_grp = p[0] & p[1] & p[2] & p[3]
        g_grp = g[3] | (g[2] & p[3]) | (g[1] & p[2] & p[3]) | (g[0] & p[1] & p[2] & p[3])
        p_groups.append(p_grp)
        g_groups.append(g_grp)
    # MSB->LSB groups (blk 3 down to blk 0):
    assert p_groups == [0, 1, 1, 1]  # grp0: P=0, grp1..3: P=1
    assert g_groups == [0, 1, 0, 0]  # grp1: G=1 (since 0011 + 1110 generates carry out!)
    c0 = 0
    c1 = g_groups[0] | (p_groups[0] & c0)
    c2 = g_groups[1] | (p_groups[1] & c1)
    c3 = g_groups[2] | (p_groups[2] & c2)
    c4 = g_groups[3] | (p_groups[3] & c3)
    assert (c1, c2, c3, c4) == (0, 1, 1, 1)

    # Sequential gate steps:
    # Ripple-carry 16-bit: 2 * 16 = 32 steps (32-bit: 64 steps)
    # 16-bit CLA (4-bit blocks): 1 (gi, pi) + 2 (Gi, Pi) + 2 (C1..C4) = 5 steps!
    assert 2 * 16 == 32
    assert 1 + 2 + 2 == 5

    # B. Single-Cycle Critical Path Timing (CS61C / DDCA realistic ps numbers)
    t_pc = 30
    t_imem = 250
    t_reg_read = 150
    t_immgen = 40
    t_mux = 25
    t_branch_comp = 140
    t_alu = 200
    t_dmem = 250
    t_reg_setup = 20
    t_ctrl = 45  # parallel with RegRead/ImmGen (45 < 150)

    # Instruction path latencies (ps):
    # Note: PC->IMEM (250) then RegRead (150) || ImmGen (40) || Control (45)
    t_rtype = t_pc + t_imem + t_reg_read + t_mux + t_alu + t_mux + t_reg_setup
    t_lw = t_pc + t_imem + t_reg_read + t_mux + t_alu + t_dmem + t_mux + t_reg_setup
    t_sw = t_pc + t_imem + t_reg_read + t_mux + t_alu + t_dmem
    t_beq_cond = t_pc + t_imem + t_reg_read + t_branch_comp + t_mux + t_reg_setup
    t_beq_targ = t_pc + t_imem + t_immgen + t_mux + t_alu + t_mux + t_reg_setup
    t_beq_exact = max(t_beq_cond, t_beq_targ)
    t_jal_exact = max(
        t_pc + t_imem + t_immgen + t_mux + t_alu + t_mux + t_reg_setup,
        t_pc + t_imem + t_ctrl + t_mux + t_reg_setup,
    )

    assert t_rtype == 700
    assert t_lw == 950
    assert t_sw == 905
    assert t_beq_cond == 615 and t_beq_targ == 590
    assert t_beq_exact == 615
    assert t_jal_exact == 590

    t_single = max(t_rtype, t_lw, t_sw, t_beq_exact, t_jal_exact)
    assert t_single == t_lw == 950
    f_max_single_mhz = 1e6 / t_single  # MHz
    assert_close(f_max_single_mhz, 1052.6316, 1e-3, "Single-cycle f_max MHz")

    # C. Multicycle CPU tradeoff check
    t_multi = t_pc + max(t_imem, t_alu, t_reg_read) + t_mux + t_reg_setup
    assert t_multi == 325
    f_max_multi_mhz = 1e6 / t_multi
    assert_close(f_max_multi_mhz, 3076.9231, 1e-3, "Multicycle f_max MHz")
    # Instruction mix: 25% lw (5 cyc), 10% sw (4 cyc), 45% R/I-type (4 cyc), 15% beq (3 cyc), 5% jal (3 cyc)
    cpi_multi = 0.25 * 5 + 0.10 * 4 + 0.45 * 4 + 0.15 * 3 + 0.05 * 3
    assert_close(cpi_multi, 4.05, 1e-9, "Multicycle CPI")
    t_avg_single = t_single * 1.0  # 950 ps/instr
    t_avg_multi = t_multi * cpi_multi  # 325 * 4.05 = 1316.25 ps/instr
    assert_close(t_avg_multi, 1316.25, 1e-6, "Multicycle avg time ps")
    assert t_avg_multi > t_avg_single

    # D. Handout Latihan_RISC-V_Datapath-and-Control.pdf machine codes & verification
    assert enc_i(4, "x10", 0b010, "x13", 0b0000011) == 0x00452683     # lw x13, 4(x10)
    assert enc_i(-50, "x1", 0b000, "x15", 0b0010011) == 0xFCE08793    # addi x15, x1, -50
    assert enc_i(8, "x12", 0b010, "x14", 0b0000011) == 0x00862703     # lw x14, 8(x12)
    assert enc_s(36, "x15", "x10", 0b010) == 0x02F52223               # sw x15, 36(x10)

    # E. Verifikasi 16 sinyal kontrol Datapath 5-Zona ITB (cu_*) untuk 9 kelas instruksi RV32I
    itb_cu_signals = [
        "cu_ALU1src", "cu_ALU2src", "cu_immtype", "cu_ALUtype",
        "cu_adtype", "cu_gatype", "cu_shiftype", "cu_sltype",
        "cu_loadtype", "cu_store", "cu_storetype",
        "cu_branch", "cu_branchtype", "cu_jump",
        "cu_rdtype", "cu_rdwrite",
    ]
    assert len(itb_cu_signals) == 16
    itb_ctrl_table = {
        "R-type":  {"cu_ALU1src": "rs1", "cu_ALU2src": "rs2", "cu_immtype": "*",    "cu_store": 0, "cu_branch": 0, "cu_jump": 0, "cu_rdtype": "ALU_out",  "cu_rdwrite": 1},
        "I-arith": {"cu_ALU1src": "rs1", "cu_ALU2src": "imm", "cu_immtype": "I",    "cu_store": 0, "cu_branch": 0, "cu_jump": 0, "cu_rdtype": "ALU_out",  "cu_rdwrite": 1},
        "Load":    {"cu_ALU1src": "rs1", "cu_ALU2src": "imm", "cu_immtype": "I",    "cu_store": 0, "cu_branch": 0, "cu_jump": 0, "cu_rdtype": "load_out", "cu_rdwrite": 1},
        "Store":   {"cu_ALU1src": "rs1", "cu_ALU2src": "imm", "cu_immtype": "S",    "cu_store": 1, "cu_branch": 0, "cu_jump": 0, "cu_rdtype": "*",        "cu_rdwrite": 0},
        "Branch":  {"cu_ALU1src": "PC",  "cu_ALU2src": "imm", "cu_immtype": "B/SB", "cu_store": 0, "cu_branch": 1, "cu_jump": 0, "cu_rdtype": "*",        "cu_rdwrite": 0},
        "jal":     {"cu_ALU1src": "PC",  "cu_ALU2src": "imm", "cu_immtype": "J/UJ", "cu_store": 0, "cu_branch": 0, "cu_jump": 1, "cu_rdtype": "PC_4_add", "cu_rdwrite": 1},
        "jalr":    {"cu_ALU1src": "rs1", "cu_ALU2src": "imm", "cu_immtype": "I",    "cu_store": 0, "cu_branch": 0, "cu_jump": 1, "cu_rdtype": "PC_4_add", "cu_rdwrite": 1},
        "lui":     {"cu_ALU1src": "*",   "cu_ALU2src": "*",   "cu_immtype": "U",    "cu_store": 0, "cu_branch": 0, "cu_jump": 0, "cu_rdtype": "imm",      "cu_rdwrite": 1},
        "auipc":   {"cu_ALU1src": "PC",  "cu_ALU2src": "imm", "cu_immtype": "U",    "cu_store": 0, "cu_branch": 0, "cu_jump": 0, "cu_rdtype": "ALU_out",  "cu_rdwrite": 1},
    }
    assert len(itb_ctrl_table) == 9
    for cls, sigs in itb_ctrl_table.items():
        # Memastikan hanya Store yang menulis DMEM, hanya Branch yang aktifkan Brancher, hanya jal/jalr yang melompat
        assert sigs["cu_store"] == (1 if cls == "Store" else 0)
        assert sigs["cu_branch"] == (1 if cls == "Branch" else 0)
        assert sigs["cu_jump"] == (1 if cls in ("jal", "jalr") else 0)
        assert sigs["cu_rdwrite"] == (0 if cls in ("Store", "Branch") else 1)

    print(
        f"  PASS Modul 01: CLA 16-bit (5 vs 32 langkah), Single-Cycle T_c={t_single} ps "
        f"({f_max_single_mhz:.1f} MHz), Datapath 5-Zona ITB (16 cu_*), Multicycle T_c={t_multi} ps, CPI={cpi_multi:.2f}."
    )


# ==============================================================================
# 3. 5-Stage Pipeline Speedup, Stage Balancing, & CPI Verifier (Modul 02)
# ==============================================================================
def verify_modul02() -> None:
    print("[3] Memeriksa analisis kinerja Pipelining 5-tahap (Modul 02)...")

    # A. Slide Mod11 #44 Ideal example: 10 ns -> 2 ns (5 stages), CPI=1
    t_unpipe = 10.0  # ns
    f_unpipe_mhz = 1e3 / t_unpipe  # 100 MHz
    mips_unpipe = f_unpipe_mhz / 1.0  # 100 MIPS = 0.1 BIPS
    t_pipe_ideal = 2.0  # ns
    f_pipe_mhz = 1e3 / t_pipe_ideal  # 500 MHz
    mips_pipe = f_pipe_mhz / 1.0  # 500 MIPS = 0.5 BIPS
    assert mips_unpipe == 100.0 and mips_pipe == 500.0
    assert mips_pipe / mips_unpipe == 5.0

    # B. Unbalanced stages + latch overhead example (Bab12 #39 extended with latch delay)
    # Stage delays: IF=200 ps, ID=120 ps, EX=180 ps, MEM=220 ps, WB=100 ps; pipeline register overhead t_reg = 25 ps
    stages = [200, 120, 180, 220, 100]
    t_reg_ovh = 25
    t_single_seq = sum(stages)  # 820 ps (plus PC reg? Let's say raw comb sum=820 ps, single-cycle T_c = 820 + 25 = 845 ps)
    t_single_c = t_single_seq + t_reg_ovh
    t_pipe_c = max(stages) + t_reg_ovh
    assert t_single_c == 845
    assert t_pipe_c == 245
    # Single-instruction latency increases from 845 ps to 5 * 245 = 1225 ps!
    assert 5 * t_pipe_c == 1225
    speedup_ideal_inf = t_single_c / t_pipe_c
    assert_close(speedup_ideal_inf, 845.0 / 245.0, 1e-9, "Unbalanced pipeline asymptotic speedup")
    assert_close(speedup_ideal_inf, 3.44898, 1e-4, "Speedup 3.45x")

    # C. Finite N instruction execution time & fill/drain overhead:
    # T_exec(N) = (k + N - 1 + S_stall) * T_pipe
    for n_instr, s_stall, exp_cyc in [(5, 0, 9), (100, 0, 104), (100, 15, 119)]:
        cyc_pipe = 5 + n_instr - 1 + s_stall
        assert cyc_pipe == exp_cyc
        t_exec_pipe = cyc_pipe * t_pipe_c
        t_exec_single = n_instr * t_single_c
        sp_n = t_exec_single / t_exec_pipe
        cpi_eff = cyc_pipe / n_instr
        if n_instr == 5:
            assert_close(sp_n, (5 * 845) / (9 * 245), 1e-6)  # 1.916x (much less than 3.45x!)
        elif n_instr == 100 and s_stall == 15:
            assert_close(cpi_eff, 1.19, 1e-9)
            assert_close(sp_n, (100 * 845) / (119 * 245), 1e-6)  # 2.898x

    # D. Deep pipeline tradeoff (Mod11 Q: Is 10-stage or 20-stage always better?)
    # Combinational work W = 1000 ps, latch overhead t_r = 40 ps, hazard penalty growth alpha = 0.20
    # CPI(k) = 1 + 0.20*(k - 1) -> T_avg(k) = (1000/k + 40) * (1 + 0.20*(k - 1))
    # Analytical optimum: k_opt = sqrt(W*(1-alpha)/(alpha*t_r)) = sqrt(800/8) = 10.0!
    def t_avg_deep(k: int) -> float:
        t_clk = 1000.0 / k + 40.0
        cpi = 1.0 + 0.20 * (k - 1)
        return t_clk * cpi

    t1 = t_avg_deep(1)
    t5 = t_avg_deep(5)
    t10 = t_avg_deep(10)
    t20 = t_avg_deep(20)
    t25 = t_avg_deep(25)
    assert_close(t1, 1040.0, 1e-9)
    assert_close(t5, 432.0, 1e-9)
    assert_close(t10, 392.0, 1e-9)
    assert_close(t20, 432.0, 1e-9)
    assert_close(t25, 464.0, 1e-9)
    assert t10 < t5 and t10 < t20 and t25 > t5

    # E. Complete comparison (Mod11 #44 + Single-Cycle vs Multicycle vs 5-Stage Pipelined)
    # Using Modul 01 latencies (T_single = 950 ps, T_multi = 325 ps @ CPI=4.05 -> 1316.25 ps)
    # 5-stage pipeline split: IF=250, ID=150, EX=200, MEM=250, WB=100; latch=30 -> T_pipe = 280 ps
    t_pipe_real = 250 + 30  # 280 ps -> 3571.43 MHz
    f_pipe_real_mhz = 1e6 / t_pipe_real
    assert_close(f_pipe_real_mhz, 3571.4286, 1e-3, "5-stage pipeline real f_max MHz")
    # If hazard overhead yields CPI_pipe = 1.15 -> T_avg_pipe = 280 * 1.15 = 322.0 ps -> 2.95x faster than Single-Cycle!
    t_avg_pipe = t_pipe_real * 1.15
    assert_close(t_avg_pipe, 322.0, 1e-9)
    assert_close(950.0 / t_avg_pipe, 2.9503, 1e-3)
    assert_close(1316.25 / t_avg_pipe, 4.0877, 1e-3)

    # F. Example 2.3: 5-stage (MEM=220ps) split to 6-stage (MEM1=110, MEM2=110) with higher stalls
    cyc5_100 = 5 + 100 - 1 + 15  # 119
    t_exec5_100 = cyc5_100 * t_pipe_c  # 119 * 245 = 29155 ps (T_avg = 291.55 ps)
    assert t_exec5_100 == 29155
    assert_close(1e6 / 245.0, 4081.6327, 1e-3)
    stages6 = [200, 120, 180, 110, 110, 100]
    t_pipe6 = max(stages6) + 25  # 225 ps
    assert t_pipe6 == 225
    assert_close(1e6 / 225.0, 4444.4444, 1e-3)
    cyc6_100 = 6 + 100 - 1 + 25  # 130
    t_exec6_100 = cyc6_100 * t_pipe6  # 130 * 225 = 29250 ps (T_avg = 292.50 ps)
    assert t_exec6_100 == 29250 and t_exec6_100 > t_exec5_100

    # G. Exercise 2.1 & 2.5
    t_s_ex21 = 900.0
    stages_ex21 = [160, 130, 190, 210, 110]
    t_p_ex21 = max(stages_ex21) + 20  # 230 ps
    assert t_p_ex21 == 230
    assert_close(1e6 / 230.0, 4347.8261, 1e-3)
    assert_close(1e6 / 900.0, 1111.1111, 1e-3)
    cyc_ex21_ideal = 5 + 200 - 1  # 204
    t_ex21_ideal = cyc_ex21_ideal * t_p_ex21  # 46920 ps
    assert t_ex21_ideal == 46920
    assert_close((200 * t_s_ex21) / t_ex21_ideal, 3.8363, 1e-3)
    cyc_ex21_stall = cyc_ex21_ideal + 20  # 224 -> CPI_eff = 1.12
    t_ex21_stall = cyc_ex21_stall * t_p_ex21  # 51520 ps
    assert cyc_ex21_stall == 224 and t_ex21_stall == 51520
    assert_close(cyc_ex21_stall / 200.0, 1.12, 1e-9)
    assert_close((200 * t_s_ex21) / t_ex21_stall, 3.4938, 1e-3)

    t8 = t_avg_deep(8)
    t16 = t_avg_deep(16)
    assert_close(t8, 165.0 * 2.40, 1e-9)  # 396.0 ps
    assert_close(t16, 102.5 * 4.00, 1e-9)  # 410.0 ps
    assert_close((t16 - t8) / t8 * 100.0, 3.5354, 1e-3)

    print(
        f"  PASS Modul 02: ideal 5x speedup (100->500 MIPS), unbalanced T_single={t_single_c} ps vs "
        f"T_pipe={t_pipe_c} ps (asymp={speedup_ideal_inf:.2f}x, N=5 -> {(5*845)/(9*245):.2f}x, "
        f"N=100+15stall -> CPI=1.19, {(100*845)/(119*245):.2f}x)."
    )


def main() -> None:
    verify_modul00()
    verify_modul01()
    verify_modul02()
    print("\nALL EL3011 MODUL 00-02 VERIFICATIONS PASSED.")


if __name__ == "__main__":
    main()
