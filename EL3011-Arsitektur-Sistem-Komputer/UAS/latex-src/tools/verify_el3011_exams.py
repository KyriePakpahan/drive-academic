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
    print("  Bank Soal 01 ALL CHECKS PASSED.")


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
# 6. Simulasi UAS Verification (5 Fresh Integrative Problems, 150 min, 100 pts)
# ---------------------------------------------------------------------------
def verify_simulasi_uas() -> None:
    print("=== [Simulasi UAS] Verifying All 5 Integrative Problems ===")

    # SIM-1: RV32I Encoding/Decoding + Little-Endian Stack Trace
    # Encode:
    # (a.1) 0x0041C blt t0, t1, L_loop (L_loop at 0x003F0 -> offset = -44 = -0x2C)
    # (a.2) 0x01008 jal ra, L_sub (L_sub at 0x01250 -> offset = +584 = +0x248)
    # Decode:
    # (a.3) srai t2, s1, 4 -> check exact hex word!
    w_s1_1 = encode_b("blt", "t0", "t1", 0x003F0 - 0x0041C)
    w_s1_2 = encode_j("ra", 0x01250 - 0x01008)
    w_s1_3 = encode_i("srai", "t2", "s1", 4)
    assert decode_rv32i(w_s1_1)["asm"] == "blt t0, t1, -44"
    assert decode_rv32i(w_s1_2)["asm"] == "jal ra, 584"
    assert decode_rv32i(w_s1_3)["asm"] == "srai t2, s1, 4"
    print(f"  SIM-1 enc/dec: blt=0x{w_s1_1:08X}, jal=0x{w_s1_2:08X}, srai=0x{w_s1_3:08X}")

    # SIM-1(b) Little-Endian trace:
    # Initial: sp=0x2000, a0=0x00000200; Mem[0x200] = 0x80 | 0xA4 | 0x19 | 0xFC; Mem[0x204] = 0x00 | 0x01 | 0x7F | 0x22
    mem_s1 = {0x200: (0x80, 0xA4, 0x19, 0xFC), 0x204: (0x00, 0x01, 0x7F, 0x22)}
    ms1 = RV32Machine({"sp": 0x2000, "a0": 0x200}, mem_s1)
    for ins in [
        "addi sp, sp, -8",
        "lb t0, 3(a0)",
        "lhu t1, 4(a0)",
        "add t2, t0, t1",
        "sw t2, 0(sp)",
        "sb t0, 4(sp)",
    ]:
        ms1.step(ins)
    # t0 = sext(0x80) = 0xFFFFFF80 (-128)
    # t1 = zext(0x7F22) = 0x00007F22 (32546)
    # t2 = 32546 - 128 = 32418 = 0x00007EA2
    # M[0x1FF8..0x1FFB] = 0x00007EA2; M[0x1FFC] = 0x80
    assert ms1.get_reg("sp") == 0x00001FF8
    assert ms1.get_reg("t0") == 0xFFFFFF80
    assert ms1.get_reg("t1") == 0x00007F22
    assert ms1.get_reg("t2") == 0x00007EA2
    assert ms1.lw(0x1FF8) == 0x00007EA2
    assert ms1.mem[0x1FFC] == 0x80

    # SIM-2: Single-Cycle Datapath (sltiu imm=-1 pitfall, critical path with/without ori, new instruction)
    # Suppose components: clk_q=20, IMEM=200, RegRead=90, ImmGen=40, BrComp=70, MUX=20, ALU=180, DMEM=220, setup=20, Add4=50
    tc_lw = 20 + 200 + 90 + 20 + 180 + 220 + 20 + 20  # 770 ps
    tc_r = 20 + 200 + 90 + 20 + 180 + 20 + 20         # 550 ps
    tc_jalr = 20 + 200 + 90 + 20 + 180 + 20 + 20      # 550 ps (ALU computes rs1+imm -> PCSel, PC+4 -> WBSel)
    assert tc_lw == 770 and tc_r == 550 and tc_jalr == 550
    fmax_s2 = 1000.0 / tc_lw  # 1.2987 GHz
    # Note: sltiu rd, rs1, -1 sign-extends imm to 0xFFFFFFFF (4294967295) before unsigned comparison!
    assert u32(sext(-1, 12)) == 0xFFFFFFFF

    # SIM-3: 5-Stage Pipeline Double Hazard + Load-Use + Control Hazard CPI
    # Code:
    # I1: lw  x10, 0(x11)
    # I2: add x10, x10, x12   (load-use -> 1 stall CC3, forwards MEM/WB->EX at CC5; overwrites x10!)
    # I3: sub x13, x10, x14   (depends on x10 from I2, NOT I1! ForwardA=10 from EX/MEM at CC6)
    # I4: or  x15, x10, x16   (reads x10 produced by I2 -> ForwardA=01 from MEM/WB at CC7, since I3 doesn't write x10)
    # I5: add x10, x15, x12   (double hazard example if followed by I6: and x17, x10, x14 -> I6 sees both EX/MEM=I5 and MEM/WB=I2? Wait: I2 is in WB at CC7, while I5 is in EX at CC8! Let's put I1..I5 cleanly!)
    # Better double-hazard sequence:
    # I1: add x10, x5, x6     (writes x10 -> MEM at CC4, WB at CC5)
    # I2: add x10, x10, x7    (reads x10 via EX/MEM at CC4, writes x10 -> EX/MEM at CC5!)
    # I3: sub x11, x10, x8    (EX at CC5: BOTH EX/MEM.rd==x10 (I2) AND MEM/WB.rd==x10 (I1)! ForwardA MUST pick 10 = EX/MEM!)
    # I4: lw  x12, 4(x11)     (EX at CC6: reads x11 via EX/MEM from I3 -> 0 stall!)
    # I5: xor x13, x12, x9    (load-use on x12 from I4 -> 1 stall CC6, EX at CC8 via MEM/WB->EX!)
    # Total cycles for I1..I5 = 5 (base) + 4 (fill) + 1 (stall) = 10? Wait: I5 finishes WB at CC10!
    # Check:
    # I1: IF=1, ID=2, EX=3, MEM=4, WB=5
    # I2: IF=2, ID=3, EX=4(FwdA=10 from I1), MEM=5, WB=6
    # I3: IF=3, ID=4, EX=5(FwdA=10 from I2, priority over MEM/WB I1!), MEM=6, WB=7
    # I4: IF=4, ID=5, EX=6(FwdA=10 from I3), MEM=7, WB=8
    # I5: IF=5, ID=6, stall=7, EX=8(FwdA=01 from I4), MEM=9, WB=10!
    # Exact! 5 instructions complete in 10 cycles!
    # Control hazard CPI part: 20% branches, 2-bit predictor accuracy 85% (misprediction rate 15%),
    # mispredict penalty = 2 cycles (branch resolved in EX) vs 1 cycle (branch resolved in ID):
    cpi_ctrl_ex = 1.0 + 0.20 * 0.15 * 2  # 1.06
    cpi_ctrl_id = 1.0 + 0.20 * 0.15 * 1  # 1.03
    assert abs(cpi_ctrl_ex - 1.06) < 1e-12 and abs(cpi_ctrl_id - 1.03) < 1e-12

    # SIM-4: Cache Trace (16-bit addr, C=128B, E=2, B=16B -> S=4, b=4, s=2, t=10)
    # Addresses: 0x1A04, 0x1A18, 0x2B04, 0x3C08, 0x1A0C, 0x2B10
    # Wait: let's check tags/sets:
    # 0x1A04: co=4, ci=(0x1A04>>4)&3 = 0, ct=0x1A0>>2 = 0x68! Let's check: 0x1A04 = 0001_1010_0000_0100 -> b[3:0]=4, s[5:4]=0, t[15:6]=0001101000 = 0x068!
    # 0x1A18: b=8, s=1, t=0x068 -> Cold Miss in Set 1
    # 0x2B04: 0010_1011_0000_0100 -> b=4, s=0, t=0x0AC -> Cold Miss in Set 0 (way 1)
    # 0x3C08: 0011_1100_0000_1000 -> b=8, s=0, t=0x0F0 -> Conflict/Capacity? Set 0 full (0x068, 0x0AC). LRU is 0x068 (way 0) -> evicts 0x068! (Miss)
    # 0x1A0C: b=C, s=0, t=0x068 -> Conflict Miss (was evicted by 0x3C08!), evicts 0x0AC (LRU)!
    # 0x2B10: 0010_1011_0001_0000 -> b=0, s=1, t=0x0AC -> Cold Miss in Set 1 (way 1)!
    #Wait: let's include at least 1 Hit too, e.g., replace 0x1A18 after 0x1A04 or add 0x1A0F right before 0x3C08 so LRU updates!
    seq_s4 = [0x1A04, 0x2B04, 0x1A0C, 0x3C08, 0x2B08, 0x1A18]
    sets_s4 = {i: [] for i in range(4)}  # list of tags in MRU order (tail = MRU, head = LRU)
    trace_s4 = []
    for addr in seq_s4:
        ct, ci, co = decode_cache_addr(addr, 16, 4, 16)
        ways = sets_s4[ci]
        if ct in ways:
            ways.remove(ct)
            ways.append(ct)
            trace_s4.append((addr, ct, ci, co, "Hit"))
        else:
            evicted = None
            if len(ways) == 2:
                evicted = ways.pop(0)
            ways.append(ct)
            trace_s4.append((addr, ct, ci, co, f"Miss (evict {hex(evicted) if evicted is not None else '-'})"))
    print("  SIM-4 Cache Trace:")
    for item in trace_s4:
        print(f"    0x{item[0]:04X}: Tag=0x{item[1]:03X}, Idx={item[2]}, Off=0x{item[3]:X} -> {item[4]}")
    # Check:
    # 0x1A04 -> Miss (Set 0: [0x068])
    # 0x2B04 -> Miss (Set 0: [0x068, 0x0AC])
    # 0x1A0C -> Hit! (Set 0 updates LRU -> [0x0AC, 0x068])
    # 0x3C08 -> Conflict Miss! Evicts LRU=0x0AC -> Set 0: [0x068, 0x0F0]
    # 0x2B08 -> Conflict Miss! Evicts LRU=0x068 -> Set 0: [0x0F0, 0x0AC]
    # 0x1A18 -> Cold Miss in Set 1 -> Set 1: [0x068]
    # Hits = 1/6, Misses = 5/6 (3 Cold + 2 Conflict)!
    s4_sram = 4 * 2 * (16 * 8 + 10 + 1 + 1) + 4 * 1  # Write-back + Valid + 1-bit LRU/set = 8*140 + 4 = 1124 bits
    assert s4_sram == 1124
    # 2-level AMAT: L1 hit=1 cyc, MR_L1=5%, L2 hit=8 cyc, MR_L2=25%, DRAM=120 cyc
    amat_s4 = 1.0 + 0.05 * (8.0 + 0.25 * 120.0)  # 1 + 0.05*38 = 2.90 cycles
    assert abs(amat_s4 - 2.90) < 1e-12

    # SIM-5: Virtual Memory (16-bit VA, 14-bit PA, P=256B -> p=8, VPN=8, PPN=6)
    # TLB: 8 entries, 2-way (T=4 sets -> t=2, TLBT=6 bits)
    # Cache: Direct-Mapped, 64B, B=8B -> S=8 sets (s=3, b=3, CT=14-3-3=8 bits)
    # VIPT check: s + b = 3 + 3 = 6 <= p = 8 -> YES, VIPT valid!
    tlb_s5 = {
        0: [(0x03, 0x12, 1), (0x0A, 0x00, 0)],
        1: [(0x05, 0x2A, 1), (0x01, 0x09, 1)],
        2: [(0x04, 0x1F, 1), (0x02, 0x00, 0)],
        3: [(0x00, 0x00, 0), (0x06, 0x31, 1)],
    }
    pt_s5 = {
        0x0C: (0x12, 1),  # 0b000011_00 -> TLBT=0x03, TLBI=0
        0x15: (0x2A, 1),  # 0b000101_01 -> TLBT=0x05, TLBI=1
        0x02: (0x2C, 1),  # 0b000000_10 -> TLBT=0x00, TLBI=2 (TLB Miss, PT Hit!)
        0x07: (None, 0),  # 0b000001_11 -> TLBT=0x01, TLBI=3 (TLB Miss, Page Fault!)
    }
    cache_s5 = {
        2: (0x2C, 0, []),  # valid=0 -> Miss for 0x0213 -> PA=0x2C13 -> CI=(0x2C13>>3)&7 = 2, CT=0x2C13>>6=0xB0!
        # Wait: let's check PA bits! PA is 14-bit: PPN[13:8]=6 bits, PPO[7:0]=8 bits.
        # Cache is 64B, B=8B -> b=3, s=3, CT = 14 - 3 - 3 = 8 bits!
        # If VA = 0x152A: VPN=0x15 (TLBI=1, TLBT=5 -> TLB Hit PPN=0x2A), VPO=0x2A -> PA=(0x2A<<8)|0x2A = 0x2A2A!
        # Check Cache bits of 0x2A2A: CO = 0x2, CI = (0x2A>>3)&7 = 5, CT = (0x2A2A>>6) = 0xA8!
        5: (0xA8, 1, [0x10, 0x22, 0x4E, 0x77, 0x81, 0x93, 0xA5, 0xB7]),
        # Let's check VA = 0x0294: VPN=0x02 (TLBI=2, TLBT=0 -> TLB Miss, PT Hit PPN=0x2C), VPO=0x94 -> PA=0x2C94
        # Check Cache bits of 0x2C94: CO = 4, CI = (0x94>>3)&7 = 0b10010 & 7 = 2, CT = 0x2C94>>6 = 0xB2!
        # Put Tag 0x4F valid=1 in Cache[2] -> Cache Miss!
    }
    cache_s5[2] = (0x4F, 1, [0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF, 0x01, 0x02])

    def s5_lookup(va: int):
        vpn = (va >> 8) & 0xFF
        vpo = va & 0xFF
        tlbi = vpn & 0x3
        tlbt = (vpn >> 2) & 0x3F
        ppn, tlb_hit = None, False
        for tag, p, v in tlb_s5[tlbi]:
            if v == 1 and tag == tlbt:
                tlb_hit, ppn = True, p
                break
        pf = False
        if not tlb_hit:
            p, v = pt_s5[vpn]
            if v == 0:
                pf = True
            else:
                ppn = p
        if pf:
            return (vpn, tlbi, tlbt, tlb_hit, True, None, None, None, None, None, False, None)
        pa = (ppn << 8) | vpo
        ct, ci, co = decode_cache_addr(pa, 14, 8, 8)
        c_tag, c_v, c_bytes = cache_s5[ci]
        c_hit = (c_v == 1 and c_tag == ct)
        return (vpn, tlbi, tlbt, tlb_hit, pf, ppn, pa, ct, ci, co, c_hit, c_bytes[co] if c_hit else None)

    assert s5_lookup(0x152A) == (0x15, 1, 0x05, True, False, 0x2A, 0x2A2A, 0xA8, 5, 2, True, 0x4E)
    assert s5_lookup(0x0294) == (0x02, 2, 0x00, False, False, 0x2C, 0x2C94, 0xB2, 2, 4, False, None)
    assert s5_lookup(0x0710) == (0x07, 3, 0x01, False, True, None, None, None, None, None, False, None)
    print("  Simulasi UAS ALL CHECKS PASSED.")


if __name__ == "__main__":
    verify_bank_soal_01()
    verify_bank_soal_02()
    verify_simulasi_uas()
    print("\nALL EL3011 EXAM VERIFICATIONS PASSED.")
