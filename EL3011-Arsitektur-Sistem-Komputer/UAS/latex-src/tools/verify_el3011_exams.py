#!/usr/bin/env python3
"""
Independent Verification Engine for EL3011 Exam & Summary Packages:
- bank-soal-01.tex (Latihan #2 Data Transfer, Instruction Formats, Tugas 5, Tutorial 23/10/2026)
- bank-soal-02.tex (Curated UAS RV32I: Bundel 2017 Adapted, Single-Cycle, Pipeline, Cache, VM)
- cheat-sheet.tex (Reference values & checks)
- simulasi-uas.tex (5 Integrative RV32I UAS Simulation Problems)
"""

from __future__ import annotations
import math
import struct

# ---------------------------------------------------------------------------
# 1. RV32I ABI Register Table & Bit-Manipulation Helpers
# ---------------------------------------------------------------------------
ABI_TO_NUM = {
    "zero": 0, "ra": 1, "sp": 2, "gp": 3, "tp": 4,
    "t0": 5, "t1": 6, "t2": 7,
    "s0": 8, "fp": 8, "s1": 9,
    "a0": 10, "a1": 11, "a2": 12, "a3": 13, "a4": 14, "a5": 15, "a6": 16, "a7": 17,
    "s2": 18, "s3": 19, "s4": 20, "s5": 21, "s6": 22, "s7": 23,
    "s8": 24, "s9": 25, "s10": 26, "s11": 27,
    "t3": 28, "t4": 29, "t5": 30, "t6": 31,
}
for i in range(32):
    ABI_TO_NUM[f"x{i}"] = i

NUM_TO_ABI = [
    "zero", "ra", "sp", "gp", "tp", "t0", "t1", "t2",
    "s0", "s1", "a0", "a1", "a2", "a3", "a4", "a5",
    "a6", "a7", "s2", "s3", "s4", "s5", "s6", "s7",
    "s8", "s9", "s10", "s11", "t3", "t4", "t5", "t6",
]


def reg_num(name: str) -> int:
    key = name.strip().lower()
    if key not in ABI_TO_NUM:
        raise ValueError(f"Unknown RISC-V register: {name}")
    return ABI_TO_NUM[key]


def sext(val: int, bits: int) -> int:
    sign_bit = 1 << (bits - 1)
    mask = (1 << bits) - 1
    val &= mask
    return (val ^ sign_bit) - sign_bit


def u32(val: int) -> int:
    return val & 0xFFFFFFFF


# ---------------------------------------------------------------------------
# 2. RV32I Instruction Encoder & Decoder
# ---------------------------------------------------------------------------
R_SPEC = {
    ("0110011", "000", "0000000"): "add",
    ("0110011", "000", "0100000"): "sub",
    ("0110011", "001", "0000000"): "sll",
    ("0110011", "010", "0000000"): "slt",
    ("0110011", "011", "0000000"): "sltu",
    ("0110011", "100", "0000000"): "xor",
    ("0110011", "101", "0000000"): "srl",
    ("0110011", "101", "0100000"): "sra",
    ("0110011", "110", "0000000"): "or",
    ("0110011", "111", "0000000"): "and",
}

I_ARITH_SPEC = {
    ("0010011", "000"): "addi",
    ("0010011", "010"): "slti",
    ("0010011", "011"): "sltiu",
    ("0010011", "100"): "xori",
    ("0010011", "110"): "ori",
    ("0010011", "111"): "andi",
}

I_SHIFT_SPEC = {
    ("0010011", "001", "0000000"): "slli",
    ("0010011", "101", "0000000"): "srli",
    ("0010011", "101", "0100000"): "srai",
}

I_LOAD_SPEC = {
    ("0000011", "000"): "lb",
    ("0000011", "001"): "lh",
    ("0000011", "010"): "lw",
    ("0000011", "100"): "lbu",
    ("0000011", "101"): "lhu",
}

S_SPEC = {
    ("0100011", "000"): "sb",
    ("0100011", "001"): "sh",
    ("0100011", "010"): "sw",
}

B_SPEC = {
    ("1100011", "000"): "beq",
    ("1100011", "001"): "bne",
    ("1100011", "100"): "blt",
    ("1100011", "101"): "bge",
    ("1100011", "110"): "bltu",
    ("1100011", "111"): "bgeu",
}


def decode_rv32i(word: int) -> dict:
    word &= 0xFFFFFFFF
    b = f"{word:032b}"
    opcode = word & 0x7F
    op_bin = f"{opcode:07b}"
    rd = (word >> 7) & 0x1F
    funct3 = (word >> 12) & 0x7
    f3_bin = f"{funct3:03b}"
    rs1 = (word >> 15) & 0x1F
    rs2 = (word >> 20) & 0x1F
    funct7 = (word >> 25) & 0x7F
    f7_bin = f"{funct7:07b}"

    if op_bin == "0110011":
        mn = R_SPEC[(op_bin, f3_bin, f7_bin)]
        return {
            "fmt": "R", "word": word, "bin": b, "opcode": op_bin,
            "funct3": f3_bin, "funct7": f7_bin, "rd": rd, "rs1": rs1, "rs2": rs2,
            "asm": f"{mn} {NUM_TO_ABI[rd]}, {NUM_TO_ABI[rs1]}, {NUM_TO_ABI[rs2]}",
            "asm_x": f"{mn} x{rd}, x{rs1}, x{rs2}",
        }
    if op_bin == "0010011":
        if (op_bin, f3_bin, f7_bin) in I_SHIFT_SPEC:
            mn = I_SHIFT_SPEC[(op_bin, f3_bin, f7_bin)]
            shamt = rs2
            return {
                "fmt": "I*", "word": word, "bin": b, "opcode": op_bin,
                "funct3": f3_bin, "funct7": f7_bin, "rd": rd, "rs1": rs1, "imm": shamt,
                "asm": f"{mn} {NUM_TO_ABI[rd]}, {NUM_TO_ABI[rs1]}, {shamt}",
                "asm_x": f"{mn} x{rd}, x{rs1}, {shamt}",
            }
        mn = I_ARITH_SPEC[(op_bin, f3_bin)]
        imm = sext(word >> 20, 12)
        return {
            "fmt": "I", "word": word, "bin": b, "opcode": op_bin,
            "funct3": f3_bin, "rd": rd, "rs1": rs1, "imm": imm,
            "asm": f"{mn} {NUM_TO_ABI[rd]}, {NUM_TO_ABI[rs1]}, {imm}",
            "asm_x": f"{mn} x{rd}, x{rs1}, {imm}",
        }
    if op_bin == "0000011":
        mn = I_LOAD_SPEC[(op_bin, f3_bin)]
        imm = sext(word >> 20, 12)
        return {
            "fmt": "I", "word": word, "bin": b, "opcode": op_bin,
            "funct3": f3_bin, "rd": rd, "rs1": rs1, "imm": imm,
            "asm": f"{mn} {NUM_TO_ABI[rd]}, {imm}({NUM_TO_ABI[rs1]})",
            "asm_x": f"{mn} x{rd}, {imm}(x{rs1})",
        }
    if op_bin == "1100111" and f3_bin == "000":
        imm = sext(word >> 20, 12)
        return {
            "fmt": "I", "word": word, "bin": b, "opcode": op_bin,
            "funct3": f3_bin, "rd": rd, "rs1": rs1, "imm": imm,
            "asm": f"jalr {NUM_TO_ABI[rd]}, {imm}({NUM_TO_ABI[rs1]})",
            "asm_x": f"jalr x{rd}, {imm}(x{rs1})",
        }
    if op_bin == "0100011":
        mn = S_SPEC[(op_bin, f3_bin)]
        imm12 = (((word >> 25) & 0x7F) << 5) | ((word >> 7) & 0x1F)
        imm = sext(imm12, 12)
        return {
            "fmt": "S", "word": word, "bin": b, "opcode": op_bin,
            "funct3": f3_bin, "rs1": rs1, "rs2": rs2, "imm": imm,
            "asm": f"{mn} {NUM_TO_ABI[rs2]}, {imm}({NUM_TO_ABI[rs1]})",
            "asm_x": f"{mn} x{rs2}, {imm}(x{rs1})",
        }
    if op_bin == "1100011":
        mn = B_SPEC[(op_bin, f3_bin)]
        b12 = (word >> 31) & 1
        b10_5 = (word >> 25) & 0x3F
        b4_1 = (word >> 8) & 0xF
        b11 = (word >> 7) & 1
        imm13 = (b12 << 12) | (b11 << 11) | (b10_5 << 5) | (b4_1 << 1)
        imm = sext(imm13, 13)
        return {
            "fmt": "B", "word": word, "bin": b, "opcode": op_bin,
            "funct3": f3_bin, "rs1": rs1, "rs2": rs2, "imm": imm,
            "asm": f"{mn} {NUM_TO_ABI[rs1]}, {NUM_TO_ABI[rs2]}, {imm}",
            "asm_x": f"{mn} x{rs1}, x{rs2}, {imm}",
        }
    if op_bin in ("0110111", "0010111"):
        mn = "lui" if op_bin == "0110111" else "auipc"
        imm20 = (word >> 12) & 0xFFFFF
        return {
            "fmt": "U", "word": word, "bin": b, "opcode": op_bin,
            "rd": rd, "imm20": imm20,
            "asm": f"{mn} {NUM_TO_ABI[rd]}, 0x{imm20:X}",
        }
    if op_bin == "1101111":
        b20 = (word >> 31) & 1
        b10_1 = (word >> 21) & 0x3FF
        b11 = (word >> 20) & 1
        b19_12 = (word >> 12) & 0xFF
        imm21 = (b20 << 20) | (b19_12 << 12) | (b11 << 11) | (b10_1 << 1)
        imm = sext(imm21, 21)
        return {
            "fmt": "J", "word": word, "bin": b, "opcode": op_bin,
            "rd": rd, "imm": imm,
            "asm": f"jal {NUM_TO_ABI[rd]}, {imm}",
            "asm_x": f"jal x{rd}, {imm}",
        }
    raise ValueError(f"Unsupported instruction word 0x{word:08X}")


def encode_r(mn: str, rd: str, rs1: str, rs2: str) -> int:
    for (op, f3, f7), name in R_SPEC.items():
        if name == mn:
            return (int(f7, 2) << 25) | (reg_num(rs2) << 20) | (reg_num(rs1) << 15) | (int(f3, 2) << 12) | (reg_num(rd) << 7) | int(op, 2)
    raise ValueError(mn)


def encode_i(mn: str, rd: str, rs1: str, imm: int) -> int:
    if mn in ("slli", "srli", "srai"):
        for (op, f3, f7), name in I_SHIFT_SPEC.items():
            if name == mn:
                assert 0 <= imm < 32
                return (int(f7, 2) << 25) | (imm << 20) | (reg_num(rs1) << 15) | (int(f3, 2) << 12) | (reg_num(rd) << 7) | int(op, 2)
    assert -2048 <= imm <= 2047
    imm12 = imm & 0xFFF
    for (op, f3), name in {**I_ARITH_SPEC, **I_LOAD_SPEC, ("1100111", "000"): "jalr"}.items():
        if name == mn:
            return (imm12 << 20) | (reg_num(rs1) << 15) | (int(f3, 2) << 12) | (reg_num(rd) << 7) | int(op, 2)
    raise ValueError(mn)


def encode_s(mn: str, rs2: str, rs1: str, imm: int) -> int:
    assert -2048 <= imm <= 2047
    imm12 = imm & 0xFFF
    imm11_5 = (imm12 >> 5) & 0x7F
    imm4_0 = imm12 & 0x1F
    for (op, f3), name in S_SPEC.items():
        if name == mn:
            return (imm11_5 << 25) | (reg_num(rs2) << 20) | (reg_num(rs1) << 15) | (int(f3, 2) << 12) | (imm4_0 << 7) | int(op, 2)
    raise ValueError(mn)


def encode_b(mn: str, rs1: str, rs2: str, offset: int) -> int:
    assert offset % 2 == 0 and -4096 <= offset <= 4094
    imm13 = offset & 0x1FFF
    b12 = (imm13 >> 12) & 1
    b11 = (imm13 >> 11) & 1
    b10_5 = (imm13 >> 5) & 0x3F
    b4_1 = (imm13 >> 1) & 0xF
    for (op, f3), name in B_SPEC.items():
        if name == mn:
            return (b12 << 31) | (b10_5 << 25) | (reg_num(rs2) << 20) | (reg_num(rs1) << 15) | (int(f3, 2) << 12) | (b4_1 << 8) | (b11 << 7) | int(op, 2)
    raise ValueError(mn)


def encode_j(rd: str, offset: int) -> int:
    assert offset % 2 == 0 and -(1 << 20) <= offset <= (1 << 20) - 2
    imm21 = offset & 0x1FFFFF
    b20 = (imm21 >> 20) & 1
    b10_1 = (imm21 >> 1) & 0x3FF
    b11 = (imm21 >> 11) & 1
    b19_12 = (imm21 >> 12) & 0xFF
    return (b20 << 31) | (b10_1 << 21) | (b11 << 20) | (b19_12 << 12) | (reg_num(rd) << 7) | int("1101111", 2)


# ---------------------------------------------------------------------------
# 3. Little-Endian Memory + RV32I Simulator
# ---------------------------------------------------------------------------
class RV32Machine:
    def __init__(self, init_regs: dict[str, int], init_words: dict[int, tuple[int, int, int, int]]):
        self.regs = {i: 0 for i in range(32)}
        for k, v in init_regs.items():
            self.regs[reg_num(k)] = u32(v)
        self.mem: dict[int, int] = {}
        for base, (b3, b2, b1, b0) in init_words.items():
            self.mem[base + 0] = b0 & 0xFF
            self.mem[base + 1] = b1 & 0xFF
            self.mem[base + 2] = b2 & 0xFF
            self.mem[base + 3] = b3 & 0xFF

    def get_reg(self, name: str) -> int:
        return self.regs[reg_num(name)]

    def set_reg(self, name: str, val: int) -> None:
        r = reg_num(name)
        if r != 0:
            self.regs[r] = u32(val)

    def lw(self, addr: int) -> int:
        return (self.mem[addr + 3] << 24) | (self.mem[addr + 2] << 16) | (self.mem[addr + 1] << 8) | self.mem[addr + 0]

    def sw(self, addr: int, val: int) -> None:
        val = u32(val)
        self.mem[addr + 0] = val & 0xFF
        self.mem[addr + 1] = (val >> 8) & 0xFF
        self.mem[addr + 2] = (val >> 16) & 0xFF
        self.mem[addr + 3] = (val >> 24) & 0xFF

    def lh(self, addr: int) -> int:
        v = (self.mem[addr + 1] << 8) | self.mem[addr + 0]
        return u32(sext(v, 16))

    def lhu(self, addr: int) -> int:
        return (self.mem[addr + 1] << 8) | self.mem[addr + 0]

    def sh(self, addr: int, val: int) -> None:
        self.mem[addr + 0] = val & 0xFF
        self.mem[addr + 1] = (val >> 8) & 0xFF

    def lb(self, addr: int) -> int:
        return u32(sext(self.mem[addr], 8))

    def lbu(self, addr: int) -> int:
        return self.mem[addr] & 0xFF

    def sb(self, addr: int, val: int) -> None:
        self.mem[addr] = val & 0xFF

    def step(self, instr: str) -> str:
        parts = instr.replace(",", " ").split()
        op = parts[0]
        if op == "slli":
            rd, rs1, sh = parts[1], parts[2], int(parts[3], 0)
            res = u32(self.get_reg(rs1) << (sh & 0x1F))
            self.set_reg(rd, res)
            return f"{rd}=0x{res:08X}"
        if op == "srli":
            rd, rs1, sh = parts[1], parts[2], int(parts[3], 0)
            res = u32(self.get_reg(rs1) >> (sh & 0x1F))
            self.set_reg(rd, res)
            return f"{rd}=0x{res:08X}"
        if op == "srai":
            rd, rs1, sh = parts[1], parts[2], int(parts[3], 0)
            res = u32(sext(self.get_reg(rs1), 32) >> (sh & 0x1F))
            self.set_reg(rd, res)
            return f"{rd}=0x{res:08X}"
        if op == "add":
            rd, rs1, rs2 = parts[1], parts[2], parts[3]
            res = u32(self.get_reg(rs1) + self.get_reg(rs2))
            self.set_reg(rd, res)
            return f"{rd}=0x{res:08X}"
        if op == "sub":
            rd, rs1, rs2 = parts[1], parts[2], parts[3]
            res = u32(self.get_reg(rs1) - self.get_reg(rs2))
            self.set_reg(rd, res)
            return f"{rd}=0x{res:08X}"
        if op == "addi":
            rd, rs1, imm = parts[1], parts[2], int(parts[3], 0)
            res = u32(self.get_reg(rs1) + imm)
            self.set_reg(rd, res)
            return f"{rd}=0x{res:08X}"
        if op == "andi":
            rd, rs1, imm = parts[1], parts[2], int(parts[3], 0)
            res = u32(self.get_reg(rs1) & (imm & 0xFFFFFFFF if imm >= 0 else sext(imm, 12)))
            self.set_reg(rd, res)
            return f"{rd}=0x{res:08X}"
        if op in ("lw", "lh", "lhu", "lb", "lbu", "sw", "sh", "sb"):
            reg_op, mem_op = parts[1], parts[2]
            imm_s, base_s = mem_op.split("(")
            base_reg = base_s.rstrip(")")
            eff = u32(self.get_reg(base_reg) + int(imm_s, 0))
            if op == "lw":
                val = self.lw(eff)
                self.set_reg(reg_op, val)
                return f"M[0x{eff:03X}]->{reg_op}=0x{val:08X}"
            if op == "lh":
                val = self.lh(eff)
                self.set_reg(reg_op, val)
                return f"M[0x{eff:03X}]->{reg_op}=0x{val:08X}"
            if op == "lhu":
                val = self.lhu(eff)
                self.set_reg(reg_op, val)
                return f"M[0x{eff:03X}]->{reg_op}=0x{val:08X}"
            if op == "lb":
                val = self.lb(eff)
                self.set_reg(reg_op, val)
                return f"M[0x{eff:03X}]->{reg_op}=0x{val:08X}"
            if op == "lbu":
                val = self.lbu(eff)
                self.set_reg(reg_op, val)
                return f"M[0x{eff:03X}]->{reg_op}=0x{val:08X}"
            if op == "sw":
                val = self.get_reg(reg_op)
                self.sw(eff, val)
                return f"{reg_op}(0x{val:08X})->M[0x{eff:03X}..0x{eff+3:03X}]"
            if op == "sh":
                val = self.get_reg(reg_op) & 0xFFFF
                self.sh(eff, val)
                return f"{reg_op}[15:0](0x{val:04X})->M[0x{eff:03X}..0x{eff+1:03X}]"
            if op == "sb":
                val = self.get_reg(reg_op) & 0xFF
                self.sb(eff, val)
                return f"{reg_op}[7:0](0x{val:02X})->M[0x{eff:03X}]"
        raise ValueError(f"Unsupported step instruction: {instr}")


# ---------------------------------------------------------------------------
# 4. Bank Soal 01 Verification
# ---------------------------------------------------------------------------
def verify_bank_soal_01() -> None:
    print("=== [Bank Soal 01] Verifying Latihan #2, Format Instruksi, Tugas 5, Tutorial ===")
    init_mem_lat2 = {
        0x100: (0xAA, 0x12, 0x23, 0x45),
        0x104: (0xFF, 0x98, 0xAB, 0xCD),
        0x108: (0xF1, 0x11, 0x73, 0x24),
        0x10C: (0x2A, 0xB4, 0x55, 0x6C),
        0x110: (0x00, 0x00, 0x10, 0xA3),
        0x114: (0xFF, 0xFF, 0xE1, 0x18),
        0x118: (0x00, 0x00, 0x10, 0x4F),
        0x11C: (0x00, 0x00, 0x00, 0x00),
    }
    init_regs_lat2 = {"x2": 0x11C, "x5": 0x9, "x6": 0x4, "x8": 0x100}
    m = RV32Machine(init_regs_lat2, init_mem_lat2)
    for ins in [
        "slli t2, t1, 2", "sub t2, t2, t1", "sub a0, t2, t0", "addi a1, t1, 1",
        "slli t0, a0, 2", "sub sp, sp, t0", "add s0, sp, zero", "sub sp, sp, a1", "add s1, sp, zero",
        "lw t0, 0(s0)", "lw t1, 8(s0)", "add t0, t0, t1", "lw t1, 4(s0)", "sub t0, t0, t1", "sw t0, 8(s0)",
        "lw t0, 0(s0)", "srli t0, t0, 8", "andi t0, t0, 0xFF", "lbu t1, 1(s1)", "lbu t2, 2(s1)",
        "add t1, t1, t2", "sub t1, t1, t0", "sb t1, 4(s1)",
    ]:
        m.step(ins)

    assert m.get_reg("x2") == 0x0000010B
    assert m.get_reg("x5") == 0x00000010
    assert m.get_reg("x6") == 0x000000B1
    assert m.get_reg("x7") == 0x00000055
    assert m.get_reg("x8") == 0x00000110
    assert m.get_reg("x9") == 0x0000010B
    assert m.get_reg("x10") == 0x00000003
    assert m.get_reg("x11") == 0x00000005
    assert m.lw(0x10C) == 0xB1B4556C
    assert m.lw(0x118) == 0x00003FDA

    # Instruction Formats 1a, 1b, 2a, 2b
    assert decode_rv32i(0x41FE83B3)["asm"] == "sub t2, t4, t6"
    assert decode_rv32i(0xFDA48393)["asm"] == "addi t2, s1, -38"
    assert decode_rv32i(0xFFA9A383)["asm"] == "lw t2, -6(s3)"
    assert decode_rv32i(0x01429BA3)["asm"] == "sh s4, 23(t0)"
    assert encode_r("sub", "t2", "t4", "t6") == 0x41FE83B3
    assert encode_i("addi", "t2", "s1", -38) == 0xFDA48393
    assert encode_i("lb", "s4", "s4", 0x1F) == 0x01FA0A03
    assert encode_s("sw", "t2", "s3", -6) == 0xFE79AD23
    assert encode_b("bne", "s8", "s9", 0x00354 - 0x00EB0) == 0xCB9C1263
    assert decode_rv32i(0xCB8C9263)["asm"] == "bne s9, s8, -2908"  # slide erratum check
    assert encode_j("ra", 0xABC04 - 0x0540C) == 0x7F8A60EF

    # Tugas 5 No. 1 + Tutorial 23/10/2026 No. 5
    mem_t5 = {
        0x100: (0x12, 0x34, 0x56, 0x78), 0x104: (0x01, 0x02, 0x03, 0x04),
        0x108: (0x00, 0x56, 0x42, 0x53), 0x10C: (0x49, 0x52, 0xCA, 0xFE),
        0x110: (0x44, 0x33, 0x9F, 0x11), 0x114: (0xB0, 0xBA, 0x20, 0x43),
        0x118: (0xEF, 0xCD, 0xAB, 0x89),
    }
    regs_t5 = {"x2": 0x100, "x3": 0x108, "x4": 0x10C, "x5": 0x10F, "x6": 0x01234567, "x7": 0x00ABCDEF}
    expected_t5 = [
        ("slli x2, x2, 2", lambda mach: mach.get_reg("x2") == 0x00000400),
        ("addi x3, x0, 0xFF", lambda mach: mach.get_reg("x3") == 0x000000FF),
        ("lw x6, 8(x3)", lambda mach: mach.get_reg("x6") == 0x44339F11),
        ("sw x7, 4(x2)", lambda mach: mach.lw(0x104) == 0x00ABCDEF),
        ("sub x5, x4, x3", lambda mach: mach.get_reg("x5") == 0x00000004),
        ("lb x6, 2(x5)", lambda mach: mach.get_reg("x6") == 0xFFFFFF9F),
        ("sb x6, 12(x2)", lambda mach: mach.mem[0x10C] == 0x67 and mach.lw(0x10C) == 0x4952CA67),
        ("lbu x7, 1(x4)", lambda mach: mach.get_reg("x7") == 0x000000CA),
    ]
    for ins, check in expected_t5:
        mt = RV32Machine(regs_t5, mem_t5)
        mt.step(ins)
        assert check(mt), f"Failed Tugas 5: {ins}"

    verify_latihan_datapath_control()
    verify_uts_fundamentals()
    print("  Bank Soal 01 ALL CHECKS PASSED.")


def u_bits(val: int, w: int) -> int:
    return val & ((1 << w) - 1)


def s_bits(val: int, w: int) -> int:
    return sext(val, w)


def fmt_bin(val: int, w: int) -> str:
    return format(u_bits(val, w), f"0{w}b")


def ieee754_single_decode(hex_word: int) -> dict[str, object]:
    s = (hex_word >> 31) & 1
    exp = (hex_word >> 23) & 0xFF
    frac = hex_word & 0x7FFFFF
    bias = 127
    if exp == 0:
        kind = "zero" if frac == 0 else "denorm"
        E = 1 - bias
        M = frac / (1 << 23)
    elif exp == 0xFF:
        kind = "inf" if frac == 0 else "nan"
        E = None
        M = None
    else:
        kind = "norm"
        E = exp - bias
        M = 1.0 + frac / (1 << 23)
    val = struct.unpack(">f", struct.pack(">I", hex_word & 0xFFFFFFFF))[0]
    return {"s": s, "exp": exp, "frac": frac, "kind": kind, "E": E, "M": M, "val": val}


def ieee754_half_decode(hex_half: int) -> dict[str, object]:
    s = (hex_half >> 15) & 1
    exp = (hex_half >> 10) & 0x1F
    frac = hex_half & 0x3FF
    bias = 15
    if exp == 0:
        kind = "zero" if frac == 0 else "denorm"
        E = 1 - bias
        M = frac / (1 << 10)
        V = ((-1) ** s) * M * (2.0 ** E)
    elif exp == 0x1F:
        kind = "inf" if frac == 0 else "nan"
        E = None
        M = None
        V = ((-1) ** s) * math.inf if frac == 0 else math.nan
    else:
        kind = "norm"
        E = exp - bias
        M = 1.0 + frac / (1 << 10)
        V = ((-1) ** s) * M * (2.0 ** E)
    return {"s": s, "exp": exp, "frac": frac, "kind": kind, "E": E, "M": M, "V": V}


def verify_latihan_datapath_control() -> None:
    print("  [Latihan Datapath & Control] Verifying Soal 1 & Soal 2...")
    w_addi = encode_i("addi", "x10", "x0", 1000)
    w_lw1 = encode_i("lw", "x13", "x10", 4)
    w_lw2 = encode_i("lw", "x14", "x10", 8)
    w_add = encode_r("add", "x15", "x13", "x14")
    w_sw = encode_s("sw", "x15", "x10", 24)
    assert w_addi == 0x3E800513
    assert w_lw1 == 0x00452683
    assert w_lw2 == 0x00852703
    assert w_add == 0x00E687B3
    assert w_sw == 0x00F52C23
    # Soal 1 trace for lw x13, 4(x10) at PC=0x00005410 after x10=1000
    pc_lw = 0x00005410
    pc_next = pc_lw + 4
    rs1_val = 1000
    imm_val = 4
    ea = rs1_val + imm_val
    assert pc_next == 0x00005414 and ea == 1004 == 0x000003EC

    # Soal 2 encodings & CS61C signals
    w_s2_addi = encode_i("addi", "x15", "x1", -50)
    w_s2_lw = encode_i("lw", "x14", "x12", 8)
    w_s2_sw = encode_s("sw", "x15", "x10", 36)
    w_s2_beq = encode_b("beq", "x19", "x10", 16)
    assert w_s2_addi == 0xFCE08793
    assert w_s2_lw == 0x00862703
    assert w_s2_sw == 0x02F52223
    assert decode_rv32i(w_s2_beq)["asm_x"] == "beq x19, x10, 16"
    print(f"    Latihan Datapath encoded: lw1=0x{w_lw1:08X}, addi=0x{w_s2_addi:08X}, sw=0x{w_s2_sw:08X}")


def verify_uts_fundamentals() -> None:
    print("  [UTS Fundamentals] Verifying Kuis 01, Tugas 2-4, Tutorial Nos 1-4...")

    # Kuis 01 (16-09-2026): 4-bit operations
    kuis_cases = [
        (0b1010, 0b0101, lambda x, y: x + y, 0b1111),
        (0b1111, 0b0100, lambda x, y: (y & x) + (~x & 0xF), 0b0100),
        (0b1001, 0b1000, lambda x, y: (x ^ x) | y, 0b1000),
        (0b1000, 0b0000, lambda x, y: int(bool(x) and bool(u_bits(y - x, 4))), 0b0001),
        (0b0110, 0b1001, lambda x, y: x & (0 if y else 1), 0b0000),
        (0b0110, 0b0011, lambda x, y: x * u_bits(~y, 4), 0b1000),
    ]
    for x, y, fn, exp_bin in kuis_cases:
        res = u_bits(fn(x, y), 4)
        assert res == exp_bin, f"Kuis mismatch for ({x:04b}, {y:04b}): got {res:04b}"
    assert s_bits(0b1000, 4) == -8 and u_bits(0b1000, 4) == 8

    # Tugas 2: Hex/Bin, Arith, C 8-bit boolean & shifts
    assert int("1100100101111011", 2) == 0xC97B
    assert int("1001101110011110110101", 2) == 0x26E7B5
    assert [0x39A7F8, 0xD5E4C] == [int("001110011010011111111000", 2), int("11010101111001001100", 2)]
    assert [167, 62, 188, 0b00110111, 0b10001000, 0b11110011, 0x52, 0xAC, 0xE7] == [
        0xA7, 0x3E, 0xBC, 55, 136, 243, 82, 172, 231
    ]
    assert 0x503C + 0x8 == 0x5044
    assert 0x503C - 0x40 == 0x4FFC
    assert 0x503C + 64 == 0x507C
    assert 0x50EA - 0x503C == 0xAE
    # Q6 C byte expressions x=0x66, y=0x39
    x2, y2 = 0x66, 0x39
    assert (x2 & y2) == 0x20 and (x2 | y2) == 0x7F and ((~x2 & 0xFF) | (~y2 & 0xFF)) == 0xDF
    assert (x2 & (0 if y2 else 1)) == 0x00
    assert int(bool(x2) and bool(y2)) == 0x01
    assert int(bool(x2) or bool(y2)) == 0x01
    assert int((not bool(x2)) or (not bool(y2))) == 0x00
    assert int(bool(x2) and bool(~y2 & 0xFF)) == 0x01
    # Q7 8-bit shifts
    shift_expected = {
        0xC3: (0x18, 0x30, 0xF0),
        0x75: (0xA8, 0x1D, 0x1D),
        0x87: (0x38, 0x21, 0xE1),
        0x66: (0x30, 0x19, 0x19),
    }
    for xv, (shl3, lshr2, ashr2) in shift_expected.items():
        assert u_bits(xv << 3, 8) == shl3
        assert u_bits(xv >> 2, 8) == lshr2
        assert u_bits(s_bits(xv, 8) >> 2, 8) == ashr2

    # Tugas 3: Integer w=4 & shift-27
    assert (1 << 4) - 1 == 15 and (1 << 3) - 1 == 7 and -(1 << 3) == -8
    assert int(bool(0b0110) and bool(u_bits(~0b0011, 4))) == 1  # Tugas 3b row 6 (x && ~y)
    for w_in, e1, e2 in [(15, 15, 15), (16, 16, -16), (31, 31, -1), (32, 0, 0)]:
        fun1 = s_bits(u32(w_in << 27) >> 27, 32)
        fun2 = s_bits(u32(s_bits(w_in, 32) << 27), 32) >> 27
        assert fun1 == e1 and fun2 == e2

    # Tugas 4: IEEE-754 32-bit Single Precision
    t4_cases = [
        ("neg_zero", 0x80000000, 1, 0.0, -126, -0.0),
        ("neg_one", 0xBF800000, 1, 1.0, 0, -1.0),
        ("min_gt_1", 0x3F800001, 0, 1.0 + 2.0**-23, 0, 1.0 + 2.0**-23),
        ("min_gt_0", 0x00000001, 0, 2.0**-23, -126, 2.0**-149),
        ("max_denorm", 0x007FFFFF, 0, 1.0 - 2.0**-23, -126, (1.0 - 2.0**-23) * (2.0**-126)),
        ("max_norm", 0x7F7FFFFF, 0, 2.0 - 2.0**-23, 127, (2.0 - 2.0**-23) * (2.0**127)),
        ("pos_inf", 0x7F800000, 0, None, None, math.inf),
        ("2_m128", 0x00200000, 0, 0.25, -126, 2.0**-128),
        ("neg_2_m68", 0x9D800000, 1, 1.0, -68, -(2.0**-68)),
        ("1536", 0x44C00000, 0, 1.5, 10, 1536.0),
        ("neg_3_75", 0xC0700000, 1, 1.875, 1, -3.75),
    ]
    for name, hw, es, em, ee, eval_f in t4_cases:
        dec = ieee754_single_decode(hw)
        assert dec["s"] == es, f"{name} s"
        if ee is not None:
            assert dec["E"] == ee, f"{name} E"
            assert abs(dec["M"] - em) < 1e-12, f"{name} M"
        if math.isinf(eval_f):
            assert math.isinf(dec["val"]) and dec["val"] > 0
        else:
            assert dec["val"] == eval_f, f"{name} val: {dec['val']} != {eval_f}"

    # Tutorial 23/10/2026 Nos. 1-4
    # No. 1c w=5 addition
    tut_1c = [
        (0b11010, 0b10110, 26, 22, -6, -10, 16, True, -16, False),
        (0b01101, 0b00110, 13, 6, 13, 6, 19, False, -13, True),
        (0b10011, 0b01110, 19, 14, -13, 14, 1, True, 1, False),
        (0b11111, 0b00001, 31, 1, -1, 1, 0, True, 0, False),
    ]
    for x5, y5, xu, yu, xs, ys, sum_u, ov_u, sum_t, ov_t in tut_1c:
        assert x5 == xu and y5 == yu
        assert s_bits(x5, 5) == xs and s_bits(y5, 5) == ys
        assert u_bits(x5 + y5, 5) == sum_u and ((x5 + y5) >= 32) == ov_u
        assert s_bits(x5 + y5, 5) == sum_t and (not (-16 <= xs + ys <= 15)) == ov_t
    # No. 2 3-bit multiplication
    assert u_bits(0b101 * 0b110, 3) == 0b110  # 5*6=30 -> 6
    assert s_bits(s_bits(0b101, 3) * s_bits(0b110, 3), 3) == -2  # (-3)*(-2)=6 -> -2 (110)
    assert u_bits(0b011 * 0b111, 3) == 0b101  # 3*7=21 -> 5
    assert s_bits(s_bits(0b011, 3) * s_bits(0b111, 3), 3) == -3  # 3*(-1)=-3 -> 101 (-3, exact!)
    # No. 3 shift-26
    for w_in, e1, e2 in [(31, 31, 31), (32, 32, -32), (63, 63, -1), (100, 36, -28)]:
        fun1 = s_bits(u32(w_in << 26) >> 26, 32)
        fun2 = s_bits(u32(s_bits(w_in, 32) << 26), 32) >> 26
        assert fun1 == e1 and fun2 == e2
    # No. 4a Little-Endian 16-bit & 4b/4c Half-Precision
    A_hex = (0x01 << 8) | 0xF4
    B_hex = (0xFF << 8) | 0x38
    A_s = s_bits(A_hex, 16)
    B_s = s_bits(B_hex, 16)
    assert A_s == 500 and B_s == -200
    v_2008 = s_bits((A_s >> 2) + (~B_s), 16)
    v_200A = s_bits(A_s & B_s, 16)
    v_200C = int((A_s ^ B_s) < (A_s | B_s))
    assert v_2008 == 324 and u_bits(v_2008, 16) == 0x0144
    assert v_200A == 304 and u_bits(v_200A, 16) == 0x0130
    assert v_200C == 1
    C_dec = ieee754_half_decode(0xC540)
    D_dec = ieee754_half_decode(0x3E00)
    assert C_dec["V"] == -5.25 and D_dec["V"] == 1.5
    prod_val = C_dec["V"] * D_dec["V"]  # -7.875 = -1.96875 * 2^2 = -(1 + 31/32)*4 -> frac=0b1111100000, exp=17=0b10001
    prod_dec = ieee754_half_decode(0xC7E0)
    assert prod_val == -7.875 and prod_dec["V"] == -7.875
    assert abs(ieee754_half_decode(0x0280)["V"] - 0.625 * (2.0 ** -14)) < 1e-12
    assert math.isinf(ieee754_half_decode(0x7C00)["V"])

    # UTS 2025 (29/10/2025) Nos. 1-5
    # No. 1 w=5 addition
    uts25_n1 = [
        (0b10100, 0b10001, -12, -15, 5, True, 5, True),
        (0b10111, 0b01000, -9, 8, 31, False, -1, False),
        (0b00010, 0b00101, 2, 5, 7, False, 7, False),
    ]
    for x5, y5, xs, ys, sum_u, ov_u, sum_t, ov_t in uts25_n1:
        assert s_bits(x5, 5) == xs and s_bits(y5, 5) == ys
        assert u_bits(x5 + y5, 5) == sum_u and ((x5 + y5) >= 32) == ov_u
        assert s_bits(x5 + y5, 5) == sum_t and (not (-16 <= xs + ys <= 15)) == ov_t
    # No. 2 3-bit -> 6-bit multiplication
    assert 0b010 * 0b111 == 14 == 0b001110
    assert s_bits(0b010, 3) * s_bits(0b111, 3) == -2
    assert u_bits(-2, 6) == 0b111110
    # No. 3 shift-25
    for w_in, e1, e2 in [(127, 127, -1), (64, 64, -64)]:
        fun1 = s_bits(u32(w_in << 25) >> 25, 32)
        fun2 = s_bits(u32(s_bits(w_in, 32) << 25), 32) >> 25
        assert fun1 == e1 and fun2 == e2
    # No. 4 16-bit Little-Endian & Half-Precision (C, D, E)
    a25 = s_bits(0x0301, 16)
    b25 = s_bits(0xE9FF, 16)
    assert a25 == 769 and b25 == -5633
    v1008 = s_bits((a25 >> 2) - (~b25), 16)
    v100a = int(s_bits(a25 ^ b25, 16) > s_bits(a25 | b25, 16))
    assert v1008 == -5440 and u_bits(v1008, 16) == 0xEAC0
    assert v100a == 0
    c25 = ieee754_half_decode(0x013C)
    d25 = ieee754_half_decode(0x5635)
    e25 = ieee754_half_decode(0xEAC0)
    assert abs(c25["M"] - 79 / 256) < 1e-12 and c25["E"] == -14 and abs(c25["V"] - 79 * (2.0 ** -22)) < 1e-12
    assert abs(d25["V"] - 99.3125) < 1e-12 and d25["E"] == 6
    assert abs(e25["V"] - (-3456.0)) < 1e-12 and e25["E"] == 11
    # No. 5 12-bit FP (1 sign, 5 exp bias=15, 6 frac)
    def fp12_decode(bits: int) -> float:
        s = (bits >> 11) & 1
        exp = (bits >> 6) & 0x1F
        frac = bits & 0x3F
        if exp == 0:
            return ((-1) ** s) * (frac / 64.0) * (2.0 ** -14)
        return ((-1) ** s) * (1.0 + frac / 64.0) * (2.0 ** (exp - 15))
    assert fp12_decode(0xBC0) == -1.0 and fp12_decode(0x3D0) == 1.25

    # UTS Klasik Nos. 2-3
    assert u_bits(-1, 5) == 0x1F and s_bits(0x10, 5) == -16 and s_bits(0x0F, 5) == 15
    uts_cl_n2 = [
        (0b10000, 0b11000, 8, 8),
        (0b10000, 0b01000, 24, -8),
        (0b01000, 0b00100, 12, 12),
        (0b01000, 0b01000, 16, -16),
    ]
    for x5, y5, su, st in uts_cl_n2:
        assert u_bits(x5 + y5, 5) == su and s_bits(x5 + y5, 5) == st
    for w_in, e1, e2 in [(15, 15, 15), (16, 16, -16), (31, 31, -1), (32, 0, 0)]:
        f1 = s_bits(u32(w_in << 27) >> 27, 32)
        f2 = s_bits(u32(s_bits(w_in, 32) << 27), 32) >> 27
        assert f1 == e1 and f2 == e2
    # Mini 7-bit FP (1 sign, 4 exp bias=7, 2 frac)
    def fp7_decode(bits: int) -> float:
        s = (bits >> 6) & 1
        exp = (bits >> 2) & 0xF
        frac = bits & 0x3
        if exp == 0xF:
            return math.nan if frac else ((-math.inf) if s else math.inf)
        if exp == 0:
            return ((-1) ** s) * (frac / 4.0) * (2.0 ** -6)
        return ((-1) ** s) * (1.0 + frac / 4.0) * (2.0 ** (exp - 7))
    assert abs(fp7_decode(0b0001011) - 7 / 128) < 1e-12
    assert abs(fp7_decode(0b1000100) - (-1 / 64)) < 1e-12
    assert abs(fp7_decode(0b0000001) - 1 / 256) < 1e-12
    assert math.isinf(fp7_decode(0b1111100)) and fp7_decode(0b1111100) < 0
    assert fp7_decode(0b0011110) == 1.5
    assert fp7_decode(0b0100110) == 6.0
    assert abs(fp7_decode(0b1010011) - (-7 / 32)) < 1e-12
    assert fp7_decode(0b0101001) == 10.0

    # Theory & Architecture (Power Wall, Wafer Yield, MIPS Pitfall, SPECratio)
    p2_pw = 50.0 * (4.0 / 2.0) * ((1.2 / 1.0) ** 2)
    p_mc_pw = 2 * 50.0 * (2.0 / 2.0) * ((0.8 / 1.0) ** 2)
    assert abs(p2_pw - 144.0) < 1e-12 and abs(p_mc_pw - 64.0) < 1e-12
    yield_a = (1.0 + (0.40 * 2.5) / 2.0) ** -2
    yield_b = (1.0 + (0.40 * 1.25) / 2.0) ** -2
    cost_a = 4000.0 / (100.0 * yield_a)
    cost_b = 4000.0 / (200.0 * yield_b)
    assert abs(yield_a - 4 / 9) < 1e-12 and abs(cost_a - 90.0) < 1e-9
    assert abs(yield_b - 16 / 25) < 1e-12 and abs(cost_b - 31.25) < 1e-9
    t_c1 = (10e9 * 1.0) / 4e9
    t_c2 = (5e9 * 1.5) / 4e9
    mips_c1 = 10e9 / (t_c1 * 1e6)
    mips_c2 = 5e9 / (t_c2 * 1e6)
    assert abs(t_c1 - 2.5) < 1e-12 and abs(t_c2 - 1.875) < 1e-12
    assert abs(mips_c1 - 4000.0) < 1e-9 and abs(mips_c2 - (4000.0 / 1.5)) < 1e-9
    gm_spec = (32 / 4 * 60 / 5 * 90 / 5) ** (1 / 3)
    assert abs(gm_spec - 12.0) < 1e-9
    print("    UTS & Architecture Fundamentals ALL CHECKS PASSED.")


# ---------------------------------------------------------------------------
# 5. Cache & Virtual Memory Simulator (Generic)
# ---------------------------------------------------------------------------
def decode_cache_addr(addr: int, m_bits: int, S: int, B: int) -> tuple[int, int, int]:
    b = int(math.log2(B))
    s = int(math.log2(S))
    co = addr & ((1 << b) - 1)
    ci = (addr >> b) & ((1 << s) - 1)
    ct = (addr >> (b + s)) & ((1 << (m_bits - b - s)) - 1)
    return ct, ci, co


def verify_bank_soal_02() -> None:
    print("=== [Bank Soal 02] Verifying Curated RV32I + Cache + VM Problems ===")

    # Problem 1A: loop_sum(x, y) in RV32I
    def loop_sum_c(x: int, y: int) -> int:
        acc = 0
        for t in range(x, y - 1, -1):
            acc += t
        return acc

    assert loop_sum_c(7, 3) == 7 + 6 + 5 + 4 + 3 == 25
    assert loop_sum_c(3, 7) == 0
    assert loop_sum_c(5, 5) == 5

    # Problem 1B: ptr_shift(int a, int *p, int sh)
    a, p_val, sh = 3, 10, 4
    t0 = u32(a << sh)
    p_val_new = u32(p_val + t0)
    assert t0 == 48 and p_val_new == 58

    # Problem 2: rfact(3)
    def rfact(x: int) -> int:
        return 1 if x <= 1 else x * rfact(x - 1)

    assert rfact(3) == 6
    assert rfact(4) == 24

    # Problem 3: Single-Cycle Datapath critical path (ps)
    t_clk_q, t_setup = 30, 20
    t_IMEM, t_RegRead, t_ImmGen, t_BrComp = 250, 100, 50, 80
    t_MUX, t_ALU, t_DMEM, t_Add4 = 25, 200, 250, 60
    paths = {
        "R-type": t_clk_q + t_IMEM + t_RegRead + t_MUX + t_ALU + t_MUX + t_setup,
        "lw":     t_clk_q + t_IMEM + max(t_RegRead, t_ImmGen) + t_MUX + t_ALU + t_DMEM + t_MUX + t_setup,
        "sw":     t_clk_q + t_IMEM + max(t_RegRead, t_ImmGen) + t_MUX + t_ALU + t_DMEM + t_setup,
        "bne":    t_clk_q + t_IMEM + max(t_RegRead + t_BrComp, t_ImmGen + t_MUX + t_ALU) + t_MUX + t_setup,
        "jal":    t_clk_q + t_IMEM + max(t_ImmGen + t_MUX + t_ALU + t_MUX, t_Add4 + t_MUX) + t_setup,
    }
    print("  Single-Cycle path latencies (ps):", paths)
    assert paths == {"R-type": 650, "lw": 900, "sw": 875, "bne": 600, "jal": 600}
    f_max_ghz = 1000.0 / max(paths.values())
    assert abs(f_max_ghz - (10.0 / 9.0)) < 1e-9

    # Problem 4: 5-Stage Pipeline Loop (6 instrs, branch in EX, 2-cycle flush penalty)
    # Unscheduled: lw(t0)->addi(t0) [1 load-use stall], addi(t0)->sw(t0) [EX/MEM fwd 0 stall],
    #              addi(a0) [0], addi(a1) [0], bne(a1,zero,Loop) [EX/MEM fwd from addi(a1), 2 flush cycles when taken]
    # Cycle positions of IF for 1 iteration (unscheduled):
    # I1(lw):   IF=1, ID=2, EX=3, MEM=4, WB=5
    # I2(addi): IF=2, ID=3, stall=4, EX=5(fwd MEM/WB), MEM=6, WB=7
    # I3(sw):   IF=3, stall=4, ID=5, EX=6(fwd EX/MEM), MEM=7, WB=8
    # I4(addi): IF=5, ID=6, EX=7, MEM=8, WB=9
    # I5(addi): IF=6, ID=7, EX=8, MEM=9, WB=10
    # I6(bne):  IF=7, ID=8, EX=9(fwd EX/MEM from I5), MEM=10, WB=11
    # Taken branch resolves at end of CC9 -> next iter I1' starts IF at CC10 -> 9 cycles per taken iter!
    # For N=100 iterations (99 taken, 1 not-taken): total cycles = 99*9 + 11 = 902 cycles (600 instrs -> CPI = 902/600 = 1.50333)
    cyc_unsched_100 = 99 * 9 + 11
    cpi_unsched = cyc_unsched_100 / 600.0
    # Reordered: move `addi a1, a1, -1` right after `lw t0, 0(a0)`:
    # I1(lw):   IF=1..WB=5
    # I5(addi): IF=2..WB=6
    # I2(addi): IF=3, ID=4, EX=5(fwd MEM/WB from lw! 0 stall!)..WB=7
    # I3(sw):   IF=4..EX=6(fwd EX/MEM from I2)..WB=8
    # I4(addi): IF=5..WB=9
    # I6(bne):  IF=6, ID=7, EX=8..WB=10 -> taken resolves end of CC8 -> I1' IF at CC9 -> 8 cycles/iter!
    cyc_sched_100 = 99 * 8 + 10
    cpi_sched = cyc_sched_100 / 600.0
    speedup_p4 = cyc_unsched_100 / cyc_sched_100
    assert cyc_unsched_100 == 902 and cyc_sched_100 == 802
    print(f"  Pipeline P4: unsched={cyc_unsched_100} cyc (CPI={cpi_unsched:.4f}), sched={cyc_sched_100} cyc (CPI={cpi_sched:.4f}), speedup={speedup_p4:.4f}x")

    # Problem 6: Bundel 2017 UAS 8 Cache (m=13, E=2, B=4, S=8)
    cache_b17 = {
        0: [(0x09, 1, [0x86, 0x30, 0x3F, 0x10]), (0x00, 0, [])],
        1: [(0x45, 1, [0x60, 0x4F, 0xE0, 0x23]), (0x38, 1, [0x00, 0xBC, 0x0B, 0x37])],
        2: [(0xEB, 0, []), (0x0B, 0, [])],
        3: [(0x06, 0, []), (0x32, 1, [0x12, 0x08, 0x7B, 0xAD])],
        4: [(0xC7, 1, [0x06, 0x78, 0x07, 0xC5]), (0x05, 1, [0x40, 0x67, 0xC2, 0x3B])],
        5: [(0x71, 1, [0x0B, 0xDE, 0x18, 0x4B]), (0x6E, 0, [])],
        6: [(0x91, 1, [0xA0, 0xB7, 0x26, 0x2D]), (0xF0, 0, [])],
        7: [(0x46, 0, []), (0xDE, 1, [0x12, 0xC0, 0x88, 0x37])],
    }
    ct1, ci1, co1 = decode_cache_addr(0x0E34, 13, 8, 4)
    assert (ct1, ci1, co1) == (0x71, 5, 0)
    assert cache_b17[ci1][0][0] == ct1 and cache_b17[ci1][0][1] == 1
    assert cache_b17[ci1][0][2][co1] == 0x0B

    ct2, ci2, co2 = decode_cache_addr(0x1FE4, 13, 8, 4)
    assert (ct2, ci2, co2) == (0xFF, 1, 0)
    assert all(line[0] != ct2 for line in cache_b17[ci2])

    # SRAM Bits: S=8, E=2, B=4 (32 data bits/line), tag=8, valid=1, dirty=1, 1-bit LRU/set
    sram_bits_no_d = 8 * 2 * (32 + 8 + 1)  # 656 bits
    sram_bits_wb_lru = 8 * 2 * (32 + 8 + 1 + 1) + 8 * 1  # 680 bits
    assert sram_bits_no_d == 656 and sram_bits_wb_lru == 680
    amat_2lvl = 1.0 + 0.04 * (10.0 + 0.20 * 100.0)
    assert abs(amat_2lvl - 2.20) < 1e-12

    # Problem 7: Simple Memory System (14-bit VA, 12-bit PA, P=64, 4-way TLB T=4, DM Cache S=16, B=4)
    tlb = {
        0: [(0x03, 0x00, 0), (0x09, 0x0D, 1), (0x00, 0x00, 0), (0x07, 0x02, 1)],
        1: [(0x03, 0x2D, 1), (0x02, 0x00, 0), (0x04, 0x00, 0), (0x0A, 0x00, 0)],
        2: [(0x02, 0x00, 0), (0x08, 0x00, 0), (0x06, 0x00, 0), (0x03, 0x00, 0)],
        3: [(0x07, 0x00, 0), (0x03, 0x0D, 1), (0x0A, 0x34, 1), (0x02, 0x00, 0)],
    }
    pt = {
        0x00: (0x28, 1), 0x01: (None, 0), 0x02: (0x33, 1), 0x03: (0x02, 1),
        0x04: (None, 0), 0x05: (0x16, 1), 0x06: (None, 0), 0x07: (None, 0),
        0x08: (0x13, 1), 0x09: (0x17, 1), 0x0A: (0x09, 1), 0x0B: (None, 0),
        0x0C: (None, 0), 0x0D: (0x2D, 1), 0x0E: (0x11, 1), 0x0F: (0x0D, 1),
    }
    sms_cache = {
        0x0: (0x19, 1, [0x99, 0x11, 0x23, 0x11]), 0x1: (0x15, 0, []),
        0x2: (0x1B, 1, [0x00, 0x02, 0x04, 0x08]), 0x3: (0x36, 0, []),
        0x4: (0x32, 1, [0x43, 0x6D, 0x8F, 0x09]), 0x5: (0x0D, 1, [0x36, 0x72, 0xF0, 0x1D]),
        0x6: (0x31, 0, []), 0x7: (0x16, 1, [0x11, 0xC2, 0xDF, 0x03]),
        0x8: (0x24, 1, [0x3A, 0x00, 0x51, 0x89]), 0x9: (0x2D, 0, []),
        0xA: (0x2D, 1, [0x93, 0x15, 0xDA, 0x3B]), 0xB: (0x0B, 0, []),
        0xC: (0x12, 0, []), 0xD: (0x16, 1, [0x04, 0x96, 0x34, 0x15]),
        0xE: (0x13, 1, [0x83, 0x77, 0x1B, 0xD3]), 0xF: (0x14, 0, []),
    }

    def sms_lookup(va: int) -> tuple:
        vpn = (va >> 6) & 0xFF
        vpo = va & 0x3F
        tlbi = vpn & 0x3
        tlbt = (vpn >> 2) & 0x3F
        ppn = None
        tlb_hit = False
        for tag, p, v in tlb[tlbi]:
            if v == 1 and tag == tlbt:
                tlb_hit = True
                ppn = p
                break
        pf = False
        if not tlb_hit:
            p, v = pt[vpn]
            if v == 0:
                pf = True
            else:
                ppn = p
        if pf:
            return (vpn, tlbi, tlbt, tlb_hit, True, None, None, None, None, False, None)
        pa = (ppn << 6) | vpo
        ct, ci, co = decode_cache_addr(pa, 12, 16, 4)
        c_tag, c_v, c_bytes = sms_cache[ci]
        c_hit = (c_v == 1 and c_tag == ct)
        byte_out = c_bytes[co] if c_hit else None
        return (vpn, tlbi, tlbt, tlb_hit, pf, ppn, pa, ct, ci, co, c_hit, byte_out)

    r1 = sms_lookup(0x03D4)
    assert r1 == (0x0F, 0x3, 0x03, True, False, 0x0D, 0x354, 0x0D, 0x5, 0x0, True, 0x36)
    r2 = sms_lookup(0x0020)
    assert r2 == (0x00, 0x0, 0x00, False, False, 0x28, 0xA20, 0x28, 0x8, 0x0, False, None)
    r3 = sms_lookup(0x0369)
    assert r3 == (0x0D, 0x1, 0x03, True, False, 0x2D, 0xB69, 0x2D, 0xA, 0x1, True, 0x15)

    # Sv32 flat vs 2-level & VIPT check
    assert (2**20) * 4 == 4 * 1024 * 1024  # 4 MiB flat
    assert (2**10) * 4 == 4096              # 4 KiB L1 directory
    assert 32768 // (64 * 64) == 8          # 8-way VIPT min for 32 KiB L1, 4 KiB page, 64B block
    print("  Bank Soal 02 ALL CHECKS PASSED.")


# ---------------------------------------------------------------------------
# 6. Simulasi UAS Verification (2026 Kisi-Kisi: Parts A, B, C, D - 150 min, 100 pts)
# ---------------------------------------------------------------------------
def verify_simulasi_uas() -> None:
    print("=== [Simulasi UAS 2026 Kisi-Kisi] Verifying Parts A, B, C, D ===")

    # Bagian A (Soal 1): Teori Dasar Komputer (25 pts)
    # 1A: Iron Law & Amdahl
    n_inst = 6.0e8
    f0 = 2.0e9
    cpi_avg = 0.50 * 1 + 0.30 * 4 + 0.20 * 3
    t_exec = (n_inst * cpi_avg) / f0
    f_mem = (0.30 * 4) / cpi_avg
    speedup_amdahl = 1.0 / ((1.0 - f_mem) + (f_mem / 4.0))
    t_new = t_exec / speedup_amdahl
    assert abs(cpi_avg - 2.3) < 1e-12
    assert abs(t_exec - 0.69) < 1e-12
    assert abs(f_mem - 12.0 / 23.0) < 1e-12
    assert abs(speedup_amdahl - 23.0 / 14.0) < 1e-12
    assert abs(t_new - 0.42) < 1e-12

    # 1B: 5-bit overflow & 32-bit C shift-25 casting
    x5, y5 = 0b11011, 0b10110
    assert x5 == 27 and y5 == 22
    assert s_bits(x5, 5) == -5 and s_bits(y5, 5) == -10
    assert u_bits(x5 + y5, 5) == 17 and (x5 + y5) > 31   # unsigned overflow!
    assert s_bits(x5 + y5, 5) == -15 and (-16 <= (-5 + -10) <= 15)  # no signed overflow!
    for w_in, e1, e2 in [(63, 63, 63), (64, 64, -64), (127, 127, -1)]:
        funA = s_bits(u32(w_in << 25) >> 25, 32)
        funB = s_bits(u32(s_bits(w_in, 32) << 25), 32) >> 25
        assert funA == e1 and funB == e2

    # 1C: IEEE-754 32-bit
    d1 = ieee754_single_decode(0xC1560000)
    d2 = ieee754_single_decode(0x3E400000)
    d3 = ieee754_single_decode(0x00200000)
    assert d1["val"] == -13.375 and d1["s"] == 1 and d1["E"] == 3 and d1["exp"] == 130
    assert d2["val"] == 0.1875 and d2["E"] == -3 and d2["M"] == 1.5
    assert d3["val"] == 2.0**-128 and d3["kind"] == "denorm" and d3["E"] == -126 and d3["M"] == 0.25

    # 1D: Power Wall / Wafer Yield / SPECratio
    yield_sim = (1.0 + (0.40 * 2.5) / 2.0) ** -2
    cost_sim = 3200.0 / (160.0 * yield_sim)
    spec_sim = (4 * 8 * 16) ** (1 / 3)
    assert abs(yield_sim - 4 / 9) < 1e-12
    assert abs(cost_sim - 45.0) < 1e-9
    assert abs(spec_sim - 8.0) < 1e-9

    # Bagian B (Soal 2): RISC-V Assembly, Branching & Memori Little-Endian (25 pts)
    # 2A: Little-Endian trace
    mem_s2a = {
        0x2000: (0x8C, 0x3A, 0xF1, 0x24),
        0x2004: (0x7F, 0xB4, 0x90, 0x15),
    }
    ms2 = RV32Machine({"sp": 0x4000, "a0": 0x2000}, mem_s2a)
    for ins in [
        "addi sp, sp, -8",
        "lb t0, 3(a0)",
        "lhu t1, 4(a0)",
        "srai t2, t0, 2",
        "add t3, t1, t2",
        "sw t3, 0(sp)",
        "sh t0, 4(sp)",
    ]:
        ms2.step(ins)
    assert ms2.get_reg("sp") == 0x00003FF8
    assert ms2.get_reg("t0") == 0xFFFFFF8C  # -116
    assert ms2.get_reg("t1") == 0x00009015  # 36885
    assert ms2.get_reg("t2") == 0xFFFFFFE3  # -29
    assert ms2.get_reg("t3") == 0x00008FF8  # 36856
    assert ms2.lw(0x3FF8) == 0x00008FF8
    assert (ms2.mem[0x3FF8], ms2.mem[0x3FF9], ms2.mem[0x3FFA], ms2.mem[0x3FFB]) == (0xF8, 0x8F, 0x00, 0x00)
    assert (ms2.mem[0x3FFC], ms2.mem[0x3FFD]) == (0x8C, 0xFF)

    # 2B: sum_above(arr, n, thr) for arr=[-4, 15, 7, 22, 3], n=5, thr=7
    arr_2b = [-4, 15, 7, 22, 3]
    thr_2b = 7
    acc_2b = sum(v for v in arr_2b if v > thr_2b)
    assert acc_2b == 37
    # Branch counts in loop: bge t0, a1, done (5 not-taken, 1 taken exit = 6 evals)
    # bge a2, t3, skip (for i=0:-4<=7 taken; i=1:15>7 not-taken; i=2:7<=7 taken; i=3:22>7 not-taken; i=4:3<=7 taken -> 3 taken, 2 not-taken)

    # Bagian C (Soal 3): Instruction Format R/I/S/B/U/J & Bit-Scrambling (25 pts)
    w_c1 = encode_b("bne", "s3", "s4", 0x00401000 - 0x00401028)  # offset = -40 (0x1FD8)
    w_c2 = encode_j("ra", 0x00402494 - 0x00402010)               # offset = +1156 (0x484)
    w_c3 = encode_i("srai", "a2", "s1", 9)
    w_c4 = encode_s("sw", "s0", "sp", -12)
    w_c5 = encode_b("bltu", "t0", "t1", -16)
    w_c6 = encode_i("lhu", "s1", "a0", -4)
    assert decode_rv32i(w_c1)["asm"] == "bne s3, s4, -40"
    assert decode_rv32i(w_c2)["asm"] == "jal ra, 1156"
    assert decode_rv32i(w_c3)["asm"] == "srai a2, s1, 9"
    assert decode_rv32i(w_c4)["asm"] == "sw s0, -12(sp)"
    assert decode_rv32i(w_c5)["asm"] == "bltu t0, t1, -16"
    assert decode_rv32i(w_c6)["asm"] == "lhu s1, -4(a0)"
    # lui + addi for 0x12345800:
    lui_val = 0x12346 << 12
    addi_val = sext(0x800, 12)
    assert u32(lui_val + addi_val) == 0x12345800
    print(
        f"  SIM-C Encoded: bne=0x{w_c1:08X}, jal=0x{w_c2:08X}, "
        f"srai=0x{w_c3:08X}, sw=0x{w_c4:08X}, bltu=0x{w_c5:08X}, lhu=0x{w_c6:08X}"
    )

    # Bagian D (Soal 4): Single-Cycle Datapath (25 pts)
    w_d1 = encode_s("sw", "s2", "sp", -8)
    assert w_d1 == 0xFF212C23
    pc_d = 0x00006014
    ea_d = 0x00007FF8 - 8
    assert ea_d == 0x00007FF0 and pc_d + 4 == 0x00006018
    # Critical path latencies (ps): clk_q=20, IMEM=200, RegRead=90, ImmGen=40, BrComp=70, MUX=20, ALU=180, DMEM=250, Add4=50, setup=20
    tcq, tim, treg, timg, tbrc, tmux, talu, tdm, tadd4, tsu = 20, 200, 90, 40, 70, 20, 180, 250, 50, 20
    lat_orig = {
        "R-type": tcq + tim + treg + tmux + talu + tmux + tsu,
        "lw":     tcq + tim + max(treg, timg) + tmux + talu + tdm + tmux + tsu,
        "sw":     tcq + tim + max(treg, timg) + tmux + talu + tdm + tsu,
        "bgeu":   tcq + tim + max(treg + tbrc, timg + tmux + talu) + tmux + tsu,
        "jalr":   tcq + tim + max(max(treg, timg) + tmux + talu, tadd4) + tmux + tsu,
    }
    assert lat_orig == {"R-type": 550, "lw": 800, "sw": 780, "bgeu": 500, "jalr": 550}
    fmax_orig = 1000.0 / max(lat_orig.values())  # 1000 / 800 = 1.2500 GHz
    lat_fast_dmem = dict(
        lat_orig,
        lw=tcq + tim + max(treg, timg) + tmux + talu + 150 + tmux + tsu,
        sw=tcq + tim + max(treg, timg) + tmux + talu + 150 + tsu,
    )
    assert lat_fast_dmem["lw"] == 700 and lat_fast_dmem["sw"] == 680
    fmax_new = 1000.0 / max(lat_fast_dmem.values())
    assert abs(fmax_orig - 1.25) < 1e-9 and abs(fmax_new - 1000.0 / 700.0) < 1e-9
    print(f"  SIM-D Critical Path: orig lw=800ps (fmax={fmax_orig:.4f}GHz), fast_dmem lw=700ps (fmax={fmax_new:.4f}GHz)")
    print("  Simulasi UAS ALL CHECKS PASSED.")


if __name__ == "__main__":
    verify_bank_soal_01()
    verify_bank_soal_02()
    verify_simulasi_uas()
    print("\nALL EL3011 EXAM VERIFICATIONS PASSED.")
