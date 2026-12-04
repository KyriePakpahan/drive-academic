#!/usr/bin/env python3
"""Verifikasi matematis, simulasi pipeline, cache, dan virtual memory untuk EL3011 Modul 03-05.

Memeriksa seluruh perhitungan, tabel trace, dan contoh/latihan sebelum dituangkan ke LaTeX:
  1. Modul 03 (Pipeline Hazards):
     - Simulator pipeline 5-tahap RV32I (no-bypassing vs EX/MEM & MEM/WB forwarding +
       load-use hazard detection + double hazard priority + branch ID/EX flush).
     - Verifikasi Problem 0..4 dari slide kuliah + contoh terpadu + latihan mandiri.
     - Perbandingan prediktor branch 1-bit vs 2-bit saturating counter pada loop bersarang.
  2. Modul 04 (Memory Hierarchy & Cache):
     - Akses disk magnetik (seek + rotational + transfer).
     - Dekomposisi alamat (CT | CI | CO), simulator penuh Direct-Mapped, N-Way
       Set-Associative (LRU & FIFO), dan Fully Associative, serta anggaran bit SRAM.
     - Klasifikasi 3C misses (Compulsory, Capacity, Conflict), AMAT 1/2/3-level, CPI total,
       dan tingkat miss perkalian matriks C (ijk, kij, jki, serta blocking).
  3. Modul 05 (Virtual Memory, TLB, & Cache Integration):
     - Ukuran page table datar vs multi-level (32-bit 2-level, 48-bit 4-level).
     - Penalti page fault, TLB miss AMAT, dan syarat keselarasan VIPT (s + b <= p).
     - Simulator end-to-end Simple Memory System (VA -> TLB -> Page Table -> Cache -> DRAM)
       untuk 0x03D4, 0x0369, 0x0020, 0x0058 serta latihan mandiri 32-bit Sv32/VIPT.
"""
from collections import OrderedDict
from dataclasses import dataclass
from fractions import Fraction
import math


def assert_close(a: float, b: float, tol: float = 1e-6, msg: str = "") -> None:
    err = abs(a - b)
    assert err <= tol, f"MISMATCH {msg}: {a} vs {b} (err={err})"


# ==============================================================================
# 1. VERIFIKASI MODUL 03: PIPELINE HAZARDS, FORWARDING, STALL, BRANCH PREDICTION
# ==============================================================================
@dataclass
class PipeInstr:
    asm: str
    op: str            # 'ALU', 'LW', 'SW', 'BEQ', 'NOP'
    rd: str | None     # register written (if any)
    rs1: str | None    # source reg 1
    rs2: str | None    # source reg 2 (for ALU, SW, BEQ)
    branch_taken: bool = False
    target_idx: int | None = None


def simulate_pipeline_program(
    prog: list[PipeInstr],
    forwarding: bool = True,
    mem_to_mem_fwd: bool = False,
    branch_stage: str = "ID",      # 'ID' (1 cyc penalty if taken) or 'EX' (2 cyc penalty if taken)
    split_cycle_regfile: bool = True,
    max_cycles: int = 80,
) -> dict:
    """Cycle-accurate 5-stage RV32I pipeline simulator (IF, ID, EX, MEM, WB)."""
    # Stage state holds dicts: {'pc_idx': int, 'instr': PipeInstr, 'id': int} or None (bubble)
    IF_slot = None
    ID_slot = None
    EX_slot = None
    MEM_slot = None
    WB_slot = None

    next_pc = 0
    uid_counter = 0
    cycles_log = []
    flushes = 0
    stalls = 0
    fwd_events = []
    retired = 0

    def reg_nonzero(r: str | None) -> bool:
        return r is not None and r != "x0" and r != "zero"

    for cc in range(1, max_cycles + 1):
        # 1. Check completion of WB from previous cycle before next cycle begins?
        # Model standard synchronous cycle: at clock cycle `cc`, we record what each stage executes.
        # Determine hazards between ID (current ID_slot) and EX/MEM/WB!
        # First retire old WB_slot from previous cycle
        if WB_slot is not None and WB_slot["instr"].op != "NOP":
            retired += 1

        # Advance pipeline state at clock edge entering cycle `cc`
        # Wait: let's track transitions cleanly per cycle!
        # Let's define state AT cycle `cc` directly:
        if cc == 1:
            if next_pc < len(prog):
                uid_counter += 1
                IF_slot = {"pc_idx": next_pc, "instr": prog[next_pc], "id": uid_counter}
                next_pc += 1
            else:
                IF_slot = None
        else:
            # Determine forwarding / hazard BEFORE advancing from cc-1 -> cc
            # Wait: load-use stall is detected when consumer is in ID and producer is in EX (at cc-1)!
            load_use_stall = False
            no_fwd_stall = False
            id_branch_stall = False

            # Forwarding detection in EX (for instruction currently entering EX, which was ID_slot at cc-1)
            # Check stalls on ID_slot (at cc-1) before moving ID_slot -> EX
            if ID_slot is not None and ID_slot["instr"].op != "NOP":
                ci = ID_slot["instr"]
                reads = [r for r in (ci.rs1, ci.rs2) if reg_nonzero(r)]

                if forwarding:
                    # Standard Load-Use Hazard Detection Unit:
                    # EX_slot (producer at cc-1) is LW and rd matches consumer's rs1 or rs2
                    if EX_slot is not None and EX_slot["instr"].op == "LW":
                        prd = EX_slot["instr"].rd
                        if reg_nonzero(prd):
                            if ci.op == "SW" and mem_to_mem_fwd:
                                # SW only needs rs1 in EX (base addr); rs2 is needed in MEM!
                                if ci.rs1 == prd:
                                    load_use_stall = True
                            else:
                                if prd in reads:
                                    load_use_stall = True

                    # If branch is resolved in ID, check ID-stage data hazards
                    if branch_stage == "ID" and ci.op == "BEQ":
                        # Need rs1/rs2 at ID: if EX_slot writes rs1/rs2 -> 1 stall; if MEM_slot is LW writing rs1/rs2 -> 1 stall
                        if EX_slot is not None and reg_nonzero(EX_slot["instr"].rd) and EX_slot["instr"].rd in reads:
                            id_branch_stall = True
                        if MEM_slot is not None and MEM_slot["instr"].op == "LW" and reg_nonzero(MEM_slot["instr"].rd) and MEM_slot["instr"].rd in reads:
                            id_branch_stall = True
                else:
                    # No forwarding: consumer in ID must stall if producer in EX or MEM (or WB if not split-cycle) writes its sources
                    for prod_slot, allow_same_wb in ((EX_slot, False), (MEM_slot, False), (WB_slot, split_cycle_regfile)):
                        if prod_slot is not None and not allow_same_wb:
                            prd = prod_slot["instr"].rd
                            if reg_nonzero(prd) and prd in reads:
                                no_fwd_stall = True

            # Determine if a taken branch resolves at end of cc-1
            branch_flush = False
            branch_target = None
            if branch_stage == "ID" and not load_use_stall and not id_branch_stall and not no_fwd_stall:
                if ID_slot is not None and ID_slot["instr"].op == "BEQ" and ID_slot["instr"].branch_taken:
                    branch_flush = True
                    branch_target = ID_slot["instr"].target_idx
            elif branch_stage == "EX":
                if EX_slot is not None and EX_slot["instr"].op == "BEQ" and EX_slot["instr"].branch_taken:
                    branch_flush = True
                    branch_target = EX_slot["instr"].target_idx

            # Shift MEM -> WB, EX -> MEM
            WB_slot = MEM_slot
            MEM_slot = EX_slot

            if load_use_stall or no_fwd_stall or id_branch_stall:
                stalls += 1
                EX_slot = {"pc_idx": -1, "instr": PipeInstr("nop (bubble)", "NOP", None, None, None), "id": 0}
                # Hold ID_slot and IF_slot (and PC)
            elif branch_flush:
                if branch_stage == "ID":
                    # ID_slot advances to EX, IF_slot is flushed, fetch from target
                    EX_slot = ID_slot
                    if IF_slot is not None and IF_slot["instr"].op != "NOP":
                        flushes += 1
                    ID_slot = {"pc_idx": -1, "instr": PipeInstr("flush (nop)", "NOP", None, None, None), "id": 0}
                    next_pc = branch_target
                    if next_pc < len(prog):
                        uid_counter += 1
                        IF_slot = {"pc_idx": next_pc, "instr": prog[next_pc], "id": uid_counter}
                        next_pc += 1
                    else:
                        IF_slot = None
                else:  # branch_stage == "EX"
                    # EX_slot advances to MEM; ID_slot and IF_slot are flushed!
                    if ID_slot is not None and ID_slot["instr"].op != "NOP":
                        flushes += 1
                    if IF_slot is not None and IF_slot["instr"].op != "NOP":
                        flushes += 1
                    EX_slot = {"pc_idx": -1, "instr": PipeInstr("flush (nop)", "NOP", None, None, None), "id": 0}
                    ID_slot = {"pc_idx": -1, "instr": PipeInstr("flush (nop)", "NOP", None, None, None), "id": 0}
                    next_pc = branch_target
                    if next_pc < len(prog):
                        uid_counter += 1
                        IF_slot = {"pc_idx": next_pc, "instr": prog[next_pc], "id": uid_counter}
                        next_pc += 1
                    else:
                        IF_slot = None
            else:
                EX_slot = ID_slot
                ID_slot = IF_slot
                if next_pc < len(prog):
                    uid_counter += 1
                    IF_slot = {"pc_idx": next_pc, "instr": prog[next_pc], "id": uid_counter}
                    next_pc += 1
                else:
                    IF_slot = None

        # Record forwarding events happening during cycle `cc` (reading into EX_slot)
        if forwarding and EX_slot is not None and EX_slot["instr"].op not in ("NOP",):
            ei = EX_slot["instr"]
            # Check ForwardA (rs1) and ForwardB (rs2, for ALU/BEQ; or data in SW)
            for label, rsrc in (("ForwardA", ei.rs1), ("ForwardB", ei.rs2)):
                if not reg_nonzero(rsrc):
                    continue
                if ei.op == "SW" and label == "ForwardB" and mem_to_mem_fwd:
                    continue  # handled at MEM stage
                if MEM_slot is not None and MEM_slot["instr"].op in ("ALU",) and reg_nonzero(MEM_slot["instr"].rd) and MEM_slot["instr"].rd == rsrc:
                    fwd_events.append((cc, ei.asm, label, "EX/MEM (10)", rsrc))
                elif WB_slot is not None and WB_slot["instr"].op in ("ALU", "LW") and reg_nonzero(WB_slot["instr"].rd) and WB_slot["instr"].rd == rsrc:
                    fwd_events.append((cc, ei.asm, label, "MEM/WB (01)", rsrc))
        if forwarding and mem_to_mem_fwd and MEM_slot is not None and MEM_slot["instr"].op == "SW":
            mi = MEM_slot["instr"]
            if WB_slot is not None and WB_slot["instr"].op in ("ALU", "LW") and reg_nonzero(WB_slot["instr"].rd) and WB_slot["instr"].rd == mi.rs2:
                fwd_events.append((cc, mi.asm, "MemDataFwd", "MEM/WB->MEM", mi.rs2))

        cycles_log.append({
            "cc": cc,
            "IF": IF_slot["instr"].asm if IF_slot else "-",
            "ID": ID_slot["instr"].asm if ID_slot else "-",
            "EX": EX_slot["instr"].asm if EX_slot else "-",
            "MEM": MEM_slot["instr"].asm if MEM_slot else "-",
            "WB": WB_slot["instr"].asm if WB_slot else "-",
        })

        if IF_slot is None and ID_slot is None and EX_slot is None and MEM_slot is None and WB_slot is None:
            break

    # Remove trailing empty cycle if any
    while cycles_log and all(cycles_log[-1][s] == "-" for s in ("IF", "ID", "EX", "MEM", "WB")):
        cycles_log.pop()

    total_cycles = len(cycles_log)
    return {
        "total_cycles": total_cycles,
        "stalls": stalls,
        "flushes": flushes,
        "retired": retired,
        "fwd_events": fwd_events,
        "log": cycles_log,
    }


def verify_modul_03() -> None:
    print("[M03] Memeriksa simulasi pipeline, forwarding, stall, dan prediksi branch...")

    # 1. Slide Problem 0: add x1, x2, x3; add x5, x1, x4
    p0 = [
        PipeInstr("add x1, x2, x3", "ALU", "x1", "x2", "x3"),
        PipeInstr("add x5, x1, x4", "ALU", "x5", "x1", "x4"),
    ]
    res_p0_nofwd_split = simulate_pipeline_program(p0, forwarding=False, split_cycle_regfile=True)
    res_p0_nofwd_full = simulate_pipeline_program(p0, forwarding=False, split_cycle_regfile=False)
    res_p0_fwd = simulate_pipeline_program(p0, forwarding=True)
    assert res_p0_nofwd_split["stalls"] == 2 and res_p0_nofwd_split["total_cycles"] == 8
    assert res_p0_nofwd_full["stalls"] == 3 and res_p0_nofwd_full["total_cycles"] == 9
    assert res_p0_fwd["stalls"] == 0 and res_p0_fwd["total_cycles"] == 6

    # 2. Slide Example 2: I1: x3=x1+x2, I2: x5=x3+x4, I3: x9=x3+x8
    ex2 = [
        PipeInstr("add x3, x1, x2", "ALU", "x3", "x1", "x2"),
        PipeInstr("add x5, x3, x4", "ALU", "x5", "x3", "x4"),
        PipeInstr("add x9, x3, x8", "ALU", "x9", "x3", "x8"),
    ]
    res_ex2 = simulate_pipeline_program(ex2, forwarding=True)
    assert res_ex2["stalls"] == 0 and res_ex2["total_cycles"] == 7
    assert res_ex2["fwd_events"] == [
        (4, "add x5, x3, x4", "ForwardA", "EX/MEM (10)", "x3"),
        (5, "add x9, x3, x8", "ForwardA", "MEM/WB (01)", "x3"),
    ]

    # 3. Double Data Hazard: I1: add x1,x2,x3; I2: add x1,x1,x4; I3: add x1,x1,x5
    # On I3 in CC5, BOTH EX/MEM (I2) and MEM/WB (I1) write x1! EX/MEM must win!
    dbl = [
        PipeInstr("add x1, x2, x3", "ALU", "x1", "x2", "x3"),
        PipeInstr("add x1, x1, x4", "ALU", "x1", "x1", "x4"),
        PipeInstr("add x1, x1, x5", "ALU", "x1", "x1", "x5"),
    ]
    res_dbl = simulate_pipeline_program(dbl, forwarding=True)
    assert res_dbl["stalls"] == 0 and res_dbl["total_cycles"] == 7
    assert res_dbl["fwd_events"] == [
        (4, "add x1, x1, x4", "ForwardA", "EX/MEM (10)", "x1"),
        (5, "add x1, x1, x5", "ForwardA", "EX/MEM (10)", "x1"),
    ]

    # 4. Slide Problem 1: add x1,x2,x3; lw x4,8(x1)
    p1 = [
        PipeInstr("add x1, x2, x3", "ALU", "x1", "x2", "x3"),
        PipeInstr("lw x4, 8(x1)", "LW", "x4", "x1", None),
    ]
    res_p1 = simulate_pipeline_program(p1, forwarding=True)
    assert res_p1["stalls"] == 0 and res_p1["total_cycles"] == 6

    # 5. Slide Problem 2 (Load-Use Hazard): lw x1, 8(x2); add x4, x1, x3
    p2 = [
        PipeInstr("lw x1, 8(x2)", "LW", "x1", "x2", None),
        PipeInstr("add x4, x1, x3", "ALU", "x4", "x1", "x3"),
    ]
    res_p2 = simulate_pipeline_program(p2, forwarding=True)
    assert res_p2["stalls"] == 1 and res_p2["total_cycles"] == 7
    assert res_p2["fwd_events"] == [(5, "add x4, x1, x3", "ForwardA", "MEM/WB (01)", "x1")]

    # 6. Slide Problem 3 (Load-Store Hazard): lw x1, 8(x2); sw x1, 8(x3)
    p3 = [
        PipeInstr("lw x1, 8(x2)", "LW", "x1", "x2", None),
        PipeInstr("sw x1, 8(x3)", "SW", None, "x3", "x1"),
    ]
    res_p3_nomem = simulate_pipeline_program(p3, forwarding=True, mem_to_mem_fwd=False)
    res_p3_mem = simulate_pipeline_program(p3, forwarding=True, mem_to_mem_fwd=True)
    assert res_p3_nomem["stalls"] == 1 and res_p3_nomem["total_cycles"] == 7
    assert res_p3_mem["stalls"] == 0 and res_p3_mem["total_cycles"] == 6

    # 7. Comprehensive Modul 03 Worked Example (6 instructions with EX fwd, load-use stall, and taken branch)
    # Program:
    # 0: add  x5, x6, x7     # CC1..CC5
    # 1: lw   x8, 0(x5)      # EX fwd x5 from EX/MEM (CC4)
    # 2: sub  x9, x8, x10    # Load-Use Hazard on x8 -> 1 bubble stall! Runs EX in CC6 (MEM/WB fwd x8)
    # 3: beq  x9, x0, L1(5)  # Taken branch!
    # 4: or   x11, x12, x13  # Wrong-path instruction (flushed!)
    # 5: and  x14, x9, x15   # Target L1: MEM/WB fwd x9 if ID branch, or direct from RegFile if EX branch!
    m3_ex = [
        PipeInstr("add x5, x6, x7", "ALU", "x5", "x6", "x7"),
        PipeInstr("lw x8, 0(x5)", "LW", "x8", "x5", None),
        PipeInstr("sub x9, x8, x10", "ALU", "x9", "x8", "x10"),
        PipeInstr("beq x9, x0, L1", "BEQ", None, "x9", "x0", branch_taken=True, target_idx=5),
        PipeInstr("or x11, x12, x13", "ALU", "x11", "x12", "x13"),
        PipeInstr("and x14, x9, x15", "ALU", "x14", "x9", "x15"),
    ]
    # Check both branch resolved in EX (no ID comparator) and branch resolved in ID
    res_ex_br = simulate_pipeline_program(m3_ex, forwarding=True, branch_stage="EX")
    # Also check a clean no-branch-dependency trace for clarity:
    # Let's test a 5-instruction straight-line + load-use + double hazard program for Example 3.2,
    # and a separate branch example for Example 3.3!
    ex32 = [
        PipeInstr("add x5, x1, x2", "ALU", "x5", "x1", "x2"),     # I1
        PipeInstr("sub x5, x5, x3", "ALU", "x5", "x5", "x3"),     # I2: EX/MEM fwd x5 from I1
        PipeInstr("lw  x6, 4(x5)", "LW", "x6", "x5", None),       # I3: EX/MEM fwd x5 from I2 (not I1!)
        PipeInstr("add x7, x6, x5", "ALU", "x7", "x6", "x5"),     # I4: Load-use stall 1 cyc for x6 (MEM/WB->EX); x5 from RegFile
        PipeInstr("sw  x7, 8(x4)", "SW", None, "x4", "x7"),       # I5: EX/MEM fwd x7 from I4 (via ForwardB)
    ]
    res_ex32 = simulate_pipeline_program(ex32, forwarding=True)
    # Ideal 5 instructions = 5 + 5 - 1 = 9 cycles; 1 load-use stall -> 10 cycles!
    assert res_ex32["stalls"] == 1 and res_ex32["total_cycles"] == 10
    assert res_ex32["fwd_events"] == [
        (4, "sub x5, x5, x3", "ForwardA", "EX/MEM (10)", "x5"),
        (5, "lw  x6, 4(x5)", "ForwardA", "EX/MEM (10)", "x5"),
        (7, "add x7, x6, x5", "ForwardA", "MEM/WB (01)", "x6"),
        (8, "sw  x7, 8(x4)", "ForwardB", "EX/MEM (10)", "x7"),
    ]
    # Verify CPI = 10/5? Wait: steady-state CPI for this 5-instr block = (5 + 1)/5 = 1.20 (or total 10 cycles vs 9 ideal)
    assert_close((5 + 1) / 5.0, 1.20, 1e-9, "Ex3.2 steady-state CPI")

    # Check Branch Example: Loop with 4 iterations repeated 3 times (T,T,T,N, T,T,T,N, T,T,T,N)
    outcomes = [True, True, True, False] * 3
    # 1-bit predictor initialized to NT (0)
    state_1b = 0
    miss_1b = 0
    for actual in outcomes:
        pred = (state_1b == 1)
        if pred != actual:
            miss_1b += 1
        state_1b = 1 if actual else 0

    # 2-bit saturating counter initialized to Weakly NT (1) or Strongly NT (0)
    # Standard loop steady-state check (starting at 10 Weakly Taken after warmup, or from 01):
    # From 01 (Weakly NT): T->10(miss), T->11, T->11, N->10(miss); next iter: T->11(hit!), T->11, T->11, N->10(miss)
    state_2b = 1
    miss_2b = 0
    for idx, actual in enumerate(outcomes):
        pred = (state_2b >= 2)
        if pred != actual:
            miss_2b += 1
        if actual:
            state_2b = min(3, state_2b + 1)
        else:
            state_2b = max(0, state_2b - 1)
    # In steady state (passes 2 and 3, 8 branches): 1-bit misses 4 times (50% acc), 2-bit misses 2 times (75% acc)
    # Total over 12 branches from cold state 0 (NT=0 for 1-bit, WNT=1 for 2-bit):
    assert miss_1b == 6  # miss on 1st T and N of every pass = 2 * 3 = 6
    assert miss_2b == 4  # miss 2 on pass 1 (startup), then only 1 miss per pass (on exit N) on passes 2 & 3!

    # 8. Instruction reordering verification (Hennessy & Patterson classic):
    # lw x1,0(x10); lw x2,4(x10); add x3,x1,x2 [1 stall]; sw x3,12(x10); lw x4,8(x10); add x5,x3,x4 [1 stall]; sw x5,16(x10)
    # Reorder: lw x1; lw x2; lw x4; add x3,x1,x2; sw x3; add x5,x3,x4; sw x5 -> 0 stalls!
    unsched = [
        PipeInstr("lw x1, 0(x10)", "LW", "x1", "x10", None),
        PipeInstr("lw x2, 4(x10)", "LW", "x2", "x10", None),
        PipeInstr("add x3, x1, x2", "ALU", "x3", "x1", "x2"),
        PipeInstr("sw x3, 12(x10)", "SW", None, "x10", "x3"),
        PipeInstr("lw x4, 8(x10)", "LW", "x4", "x10", None),
        PipeInstr("add x5, x3, x4", "ALU", "x5", "x3", "x4"),
        PipeInstr("sw x5, 16(x10)", "SW", None, "x10", "x5"),
    ]
    sched = [
        PipeInstr("lw x1, 0(x10)", "LW", "x1", "x10", None),
        PipeInstr("lw x2, 4(x10)", "LW", "x2", "x10", None),
        PipeInstr("lw x4, 8(x10)", "LW", "x4", "x10", None),
        PipeInstr("add x3, x1, x2", "ALU", "x3", "x1", "x2"),
        PipeInstr("sw x3, 12(x10)", "SW", None, "x10", "x3"),
        PipeInstr("add x5, x3, x4", "ALU", "x5", "x3", "x4"),
        PipeInstr("sw x5, 16(x10)", "SW", None, "x10", "x5"),
    ]
    r_un = simulate_pipeline_program(unsched, forwarding=True)
    r_sc = simulate_pipeline_program(sched, forwarding=True)
    assert r_un["stalls"] == 2 and r_un["total_cycles"] == 13
    assert r_sc["stalls"] == 0 and r_sc["total_cycles"] == 11

    # 9. Latihan Mandiri M03 checks
    # Lat 3.1: add x5,x1,x2; sub x5,x5,x3; and x6,x5,x4; or x7,x5,x6
    lat31 = [
        PipeInstr("add x5, x1, x2", "ALU", "x5", "x1", "x2"),
        PipeInstr("sub x5, x5, x3", "ALU", "x5", "x5", "x3"),
        PipeInstr("and x6, x5, x4", "ALU", "x6", "x5", "x4"),
        PipeInstr("or  x7, x5, x6", "ALU", "x7", "x5", "x6"),
    ]
    r_lat31 = simulate_pipeline_program(lat31, forwarding=True)
    assert r_lat31["stalls"] == 0 and r_lat31["total_cycles"] == 8
    assert r_lat31["fwd_events"] == [
        (4, "sub x5, x5, x3", "ForwardA", "EX/MEM (10)", "x5"),
        (5, "and x6, x5, x4", "ForwardA", "EX/MEM (10)", "x5"),  # Double hazard: x5 from sub, not add!
        (6, "or  x7, x5, x6", "ForwardA", "MEM/WB (01)", "x5"),
        (6, "or  x7, x5, x6", "ForwardB", "EX/MEM (10)", "x6"),
    ]

    # Lat 3.2: 25% lw (20% load-use -> 1 stall), 20% branch (25% mispred -> 2 flush)
    cpi_lat32 = 1.0 + 0.25 * 0.20 * 1.0 + 0.20 * 0.25 * 2.0
    assert_close(cpi_lat32, 1.15, 1e-9, "Lat 3.2 CPI")

    # Lat 3.3: a=b+c; d=e-f reordering
    lat33_un = [
        PipeInstr("lw x5, 0(x10)", "LW", "x5", "x10", None),
        PipeInstr("lw x6, 4(x10)", "LW", "x6", "x10", None),
        PipeInstr("add x7, x5, x6", "ALU", "x7", "x5", "x6"),
        PipeInstr("sw x7, 8(x10)", "SW", None, "x10", "x7"),
        PipeInstr("lw x28, 12(x10)", "LW", "x28", "x10", None),
        PipeInstr("lw x29, 16(x10)", "LW", "x29", "x10", None),
        PipeInstr("sub x30, x28, x29", "ALU", "x30", "x28", "x29"),
        PipeInstr("sw x30, 20(x10)", "SW", None, "x10", "x30"),
    ]
    lat33_sc = [
        PipeInstr("lw x5, 0(x10)", "LW", "x5", "x10", None),
        PipeInstr("lw x6, 4(x10)", "LW", "x6", "x10", None),
        PipeInstr("lw x28, 12(x10)", "LW", "x28", "x10", None),
        PipeInstr("add x7, x5, x6", "ALU", "x7", "x5", "x6"),
        PipeInstr("lw x29, 16(x10)", "LW", "x29", "x10", None),
        PipeInstr("sw x7, 8(x10)", "SW", None, "x10", "x7"),
        PipeInstr("sub x30, x28, x29", "ALU", "x30", "x28", "x29"),
        PipeInstr("sw x30, 20(x10)", "SW", None, "x10", "x30"),
    ]
    r33_u = simulate_pipeline_program(lat33_un, forwarding=True)
    r33_s = simulate_pipeline_program(lat33_sc, forwarding=True)
    assert r33_u["stalls"] == 2 and r33_u["total_cycles"] == 14
    assert r33_s["stalls"] == 0 and r33_s["total_cycles"] == 12

    # Lat 3.4: [T, T, N, T, T, N, T, T], 1-bit starts Taken(1), 2-bit starts Weakly Taken(2)
    seq34 = [True, True, False, True, True, False, True, True]
    s1, m1 = 1, 0
    for act in seq34:
        if (s1 == 1) != act:
            m1 += 1
        s1 = 1 if act else 0
    s2, m2 = 2, 0
    for act in seq34:
        if (s2 >= 2) != act:
            m2 += 1
        s2 = min(3, s2 + 1) if act else max(0, s2 - 1)
    assert m1 == 4 and m2 == 2  # 1-bit misses at N, T, N, T (4); 2-bit misses ONLY at the two N's (2)!

    # Lat 3.5: (a) lw x5,0(x10); sw x5,4(x11) with/without mem_to_mem; (b) add x5,x1,x2; beq x5,x6,L1 (ID branch, taken -> target)
    lat35a = [
        PipeInstr("lw x5, 0(x10)", "LW", "x5", "x10", None),
        PipeInstr("sw x5, 4(x11)", "SW", None, "x11", "x5"),
    ]
    r35a_no = simulate_pipeline_program(lat35a, forwarding=True, mem_to_mem_fwd=False)
    r35a_yes = simulate_pipeline_program(lat35a, forwarding=True, mem_to_mem_fwd=True)
    assert r35a_no["stalls"] == 1 and r35a_no["total_cycles"] == 7
    assert r35a_yes["stalls"] == 0 and r35a_yes["total_cycles"] == 6

    lat35b = [
        PipeInstr("add x5, x1, x2", "ALU", "x5", "x1", "x2"),
        PipeInstr("beq x5, x6, L1", "BEQ", None, "x5", "x6", branch_taken=True, target_idx=3),
        PipeInstr("sub x7, x8, x9", "ALU", "x7", "x8", "x9"),
        PipeInstr("or  x10, x11, x12", "ALU", "x10", "x11", "x12"),
    ]
    r35b = simulate_pipeline_program(lat35b, forwarding=True, branch_stage="ID")
    # CC1: add IF; CC2: add ID, beq IF; CC3: add EX, beq ID (stall 1 cyc!); CC4: add MEM, beq ID (cmp ok, flush sub!), sub IF;
    # CC5: add WB, beq EX, nop ID, or IF -> target finishes WB at CC9! (1 stall + 1 flush)
    assert r35b["stalls"] == 1 and r35b["flushes"] == 1 and r35b["total_cycles"] == 9

    print(
        f"  PASS M03: Ex3.2 ({res_ex32['total_cycles']} cyc, {res_ex32['stalls']} stall), "
        f"Reordering ({r_un['total_cycles']} -> {r_sc['total_cycles']} cyc), "
        f"1-bit vs 2-bit misses = {miss_1b} vs {miss_2b}"
    )


# ==============================================================================
# 2. VERIFIKASI MODUL 04: MEMORY HIERARCHY, CACHE SIMULATOR, SRAM BITS, AMAT
# ==============================================================================
def simulate_cache(
    addrs: list[int],
    m_bits: int,
    S: int,
    E: int,
    B: int,
    repl: str = "LRU",
    indexing: str = "middle",
) -> dict:
    """Exact bit-accurate Cache Simulator supporting Direct-Mapped, N-Way SA, and FA."""
    b = int(math.log2(B))
    s = int(math.log2(S))
    t = m_bits - s - b
    assert 2**b == B and 2**s == S and t >= 0

    sets = [OrderedDict() for _ in range(S)]
    trace = []
    hits = 0
    misses = 0

    for step, addr in enumerate(addrs, 1):
        co = addr & ((1 << b) - 1)
        if indexing == "middle":
            ci = (addr >> b) & ((1 << s) - 1) if s > 0 else 0
            ct = addr >> (b + s)
        else:  # high-bit indexing SSTTBB
            ct = (addr >> b) & ((1 << t) - 1) if t > 0 else 0
            ci = addr >> (b + t)

        block_id = addr >> b
        cset = sets[ci]
        if ct in cset:
            hits += 1
            status = "HIT"
            evicted = "-"
            if repl == "LRU":
                cset.move_to_end(ct)
        else:
            misses += 1
            status = "MISS"
            if len(cset) >= E:
                ev_tag, ev_blk = cset.popitem(last=False)
                evicted = f"Tag 0x{ev_tag:X} (Blok {ev_blk})"
            else:
                evicted = "-"
            cset[ct] = block_id

        trace.append({
            "step": step,
            "addr": addr,
            "co": co,
            "ci": ci,
            "ct": ct,
            "block": block_id,
            "status": status,
            "evicted": evicted,
            "ways": [(k, v) for k, v in cset.items()],
        })

    return {"hits": hits, "misses": misses, "hit_rate": hits / len(addrs), "trace": trace, "bits": (t, s, b)}


def classify_3c_misses(addrs: list[int], m_bits: int, S: int, E: int, B: int, repl: str = "LRU") -> dict:
    """Classify misses using Hill & Smith 3C definition (Compulsory, Capacity, Conflict)."""
    C_blocks = S * E
    # 1. Compulsory: first reference to each unique block
    seen_blocks = set()
    compulsory = 0
    for a in addrs:
        blk = a >> int(math.log2(B))
        if blk not in seen_blocks:
            compulsory += 1
            seen_blocks.add(blk)

    # 2. Fully associative cache of same total block capacity C_blocks
    fa_res = simulate_cache(addrs, m_bits=m_bits, S=1, E=C_blocks, B=B, repl=repl)
    # 3. Actual cache
    act_res = simulate_cache(addrs, m_bits=m_bits, S=S, E=E, B=B, repl=repl)

    capacity = fa_res["misses"] - compulsory
    conflict = act_res["misses"] - fa_res["misses"]
    return {
        "total_misses": act_res["misses"],
        "compulsory": compulsory,
        "capacity": capacity,
        "conflict": conflict,
    }


def cache_sram_bits(m_bits: int, C_bytes: int, E: int, B: int, write_back: bool = True, lru_bits_per_line: int = 0) -> dict:
    """Compute exact total SRAM bits for a cache."""
    S = C_bytes // (E * B)
    b = int(math.log2(B))
    s = int(math.log2(S))
    t = m_bits - s - b
    valid_bits = 1
    dirty_bits = 1 if write_back else 0
    data_bits = 8 * B
    per_line = data_bits + t + valid_bits + dirty_bits + lru_bits_per_line
    total_lines = S * E
    total_bits = total_lines * per_line
    return {
        "S": S, "E": E, "B": B, "t": t, "s": s, "b": b,
        "per_line": per_line,
        "total_bits": total_bits,
        "total_bytes": total_bits / 8.0,
        "overhead_pct": (1.0 - (8 * B) / per_line) * 100.0,
    }


def verify_modul_04() -> None:
    print("[M04] Memeriksa hierarki memori, simulator cache, SRAM bit, 3C, AMAT, dan matriks...")

    # 1. Disk Access Time Example (7200 RPM, avg seek 6 ms, 512 B/sector, 400 sectors/track)
    rpm = 7200
    t_rot_ms = 0.5 * (60.0 / rpm) * 1000.0  # 4.16667 ms
    t_xfer_ms = (60.0 / rpm) * (1.0 / 400.0) * 1000.0  # 0.020833 ms
    t_disk_ms = 6.0 + t_rot_ms + t_xfer_ms
    assert_close(t_rot_ms, 4.166667, 1e-4, "Disk avg rot 7200 RPM")
    assert_close(t_disk_ms, 10.1875, 1e-4, "Disk total access time")

    # 2. Slide Middle-Bit (TTSSBB) vs High-Bit (SSTTBB) 6-bit indexing (M=64, C=16, B=4, S=4, E=1)
    # Sequential access of 4 consecutive blocks: bytes 0, 4, 8, 12 -> again 0, 4, 8, 12
    seq_addrs = [0, 4, 8, 12, 0, 4, 8, 12]
    res_mid = simulate_cache(seq_addrs, m_bits=6, S=4, E=1, B=4, indexing="middle")
    res_hi = simulate_cache(seq_addrs, m_bits=6, S=4, E=1, B=4, indexing="high")
    assert res_mid["hits"] == 4 and res_mid["misses"] == 4   # 50% hit (second pass all hits!)
    assert res_hi["hits"] == 0 and res_hi["misses"] == 8    # 0% hit (all conflict in Set 0!)

    # 3. Core i7 L1 d-cache example from slide [Mod14 #36]
    # 32 KB (32768 B), 8-way, B=64 B, 47-bit address, addr = 0x00007f7262a1e010
    i7_sram = cache_sram_bits(47, 32768, 8, 64, write_back=True, lru_bits_per_line=3)
    assert i7_sram["S"] == 64 and i7_sram["s"] == 6 and i7_sram["b"] == 6 and i7_sram["t"] == 35
    addr_i7 = 0x00007F7262A1E010
    assert (addr_i7 & 0x3F) == 0x10
    assert ((addr_i7 >> 6) & 0x3F) == 0x0
    assert (addr_i7 >> 12) == 0x7F7262A1E

    # 4. Worked Cache Trace Comparison across DM, 2-Way SA, and FA (all capacity = 16 B, B = 4 B, m = 8 bit)
    # Trace (byte addresses): 0x00, 0x04, 0x10, 0x02, 0x10, 0x00, 0x14, 0x20, 0x10
    # Note blocks (addr >> 2): 0, 1, 4, 0, 4, 0, 5, 8, 4
    # In DM (S=4, E=1): block % 4 -> 0, 1, 0(evict 0), 0(evict 4), 0(evict 0), 0(evict 4), 1(evict 1), 0(evict 0), 0(evict 8)!
    trace_addrs = [0x00, 0x04, 0x10, 0x02, 0x10, 0x00, 0x14, 0x20, 0x10]
    r_dm = simulate_cache(trace_addrs, m_bits=8, S=4, E=1, B=4, repl="LRU")
    r_2w = simulate_cache(trace_addrs, m_bits=8, S=2, E=2, B=4, repl="LRU")
    r_fa = simulate_cache(trace_addrs, m_bits=8, S=1, E=4, B=4, repl="LRU")
    # Let's check exact hits/misses:
    # DM: all 9 are misses! (0% hit rate because blocks 0 and 4 thrash Set 0, then 5 evicts 1 in Set 1, 8 evicts 0!)
    assert r_dm["hits"] == 0 and r_dm["misses"] == 9
    # 2-Way (S=2, E=2):
    # 0x00(blk 0,set0)->M; 0x04(blk 1,set1)->M; 0x10(blk 4,set0)->M; 0x02(blk 0,set0)->H;
    # 0x10(blk 4,set0)->H; 0x00(blk 0,set0)->H; 0x14(blk 5,set1)->M; 0x20(blk 8,set0)->M (evicts blk 4 LRU!);
    # 0x10(blk 4,set0)->M (evicts blk 0!) -> 3 hits, 6 misses!
    assert r_2w["hits"] == 3 and r_2w["misses"] == 6
    # Fully Associative (S=1, E=4, LRU):
    # Unique blocks up to step 7: {0, 1, 4, 5} fit in 4 ways!
    # 0x00(M), 0x04(M), 0x10(M), 0x02(H), 0x10(H), 0x00(H), 0x14(M), 0x20(M, evicts blk 1 LRU!), 0x10(H!) -> 4 hits, 5 misses!
    assert r_fa["hits"] == 4 and r_fa["misses"] == 5

    # 3C Classification for DM above (capacity = 4 blocks, 5 unique blocks {0, 1, 4, 5, 8}):
    c3_dm = classify_3c_misses(trace_addrs, m_bits=8, S=4, E=1, B=4, repl="LRU")
    assert c3_dm == {"total_misses": 9, "compulsory": 5, "capacity": 0, "conflict": 4}
    # Check FIFO vs LRU example (2-way Set-Associative, single set E=2 or S=1, E=2):
    # Access blocks: A, B, A, C, A (with byte addrs 0, 4, 0, 8, 0 on 1-set 2-way B=4):
    # LRU: A(M)->[A], B(M)->[A,B], A(H)->[B,A], C(M, evict B)->[A,C], A(H)->[C,A] -> 2 hits, 3 misses
    # FIFO: A(M)->[A], B(M)->[A,B], A(H)->[A,B], C(M, evict A)->[B,C], A(M, evict B)->[C,A] -> 1 hit, 4 misses!
    fifo_lru_addrs = [0x00, 0x04, 0x00, 0x08, 0x00]
    r_lru_cmp = simulate_cache(fifo_lru_addrs, m_bits=8, S=1, E=2, B=4, repl="LRU")
    r_fifo_cmp = simulate_cache(fifo_lru_addrs, m_bits=8, S=1, E=2, B=4, repl="FIFO")
    assert r_lru_cmp["hits"] == 2 and r_fifo_cmp["hits"] == 1

    # 5. SRAM Bit Budget Worked Example (32-bit physical address, 64 KiB cache, B=64 B, 4-way, Write-Back + 2-bit LRU)
    sram_ex = cache_sram_bits(32, 65536, 4, 64, write_back=True, lru_bits_per_line=2)
    assert sram_ex["S"] == 256 and sram_ex["s"] == 8 and sram_ex["b"] == 6 and sram_ex["t"] == 18
    # per line = 512 (data) + 18 (tag) + 1 (V) + 1 (D) + 2 (LRU) = 534 bits
    # total lines = 256 * 4 = 1024 -> total = 1024 * 534 = 546816 bits = 68352 bytes = 66.75 KiB!
    assert sram_ex["per_line"] == 534 and sram_ex["total_bits"] == 546816
    assert_close(sram_ex["total_bytes"], 68352.0, 1e-9, "SRAM total bytes")

    # 6. AMAT & CPI checks
    # Slide [Mod14 #38]: 1 + 0.03*100 = 4 vs 1 + 0.01*100 = 2
    assert_close(1.0 + 0.03 * 100.0, 4.0, 1e-9, "Slide AMAT 97%")
    assert_close(1.0 + 0.01 * 100.0, 2.0, 1e-9, "Slide AMAT 99%")

    # 2-Level AMAT & CPI Example:
    # Base CPI = 1.0, freq = 2 GHz (Tc = 0.5 ns), 30% loads/stores (0.30 data access/instr + 1.0 instr fetch/instr)
    # Suppose unified or split: let's do clean standard 2-level AMAT + CPU CPI:
    # L1 hit = 1 cyc, L1 miss rate (local) = 5% (0.05)
    # L2 hit = 10 cyc, L2 local miss rate = 20% (0.20) -> Global MR = 0.05 * 0.20 = 1% (0.01)
    # DRAM miss penalty = 150 cyc
    # Without L2: AMAT = 1 + 0.05 * 150 = 8.5 cycles
    # With L2: AMAT = 1 + 0.05 * (10 + 0.20 * 150) = 1 + 0.05 * 40 = 3.0 cycles
    amat_no_l2 = 1.0 + 0.05 * 150.0
    amat_with_l2 = 1.0 + 0.05 * (10.0 + 0.20 * 150.0)
    assert_close(amat_no_l2, 8.5, 1e-9, "AMAT without L2")
    assert_close(amat_with_l2, 3.0, 1e-9, "AMAT with L2")
    # Effective CPI if I-cache miss=2% (1+0.02*40? or unified AMAT stalls)
    # Using classic H&P CPU CPI with 1.0 I-fetch/instr (miss=2%) and 0.30 D-access/instr (miss=5%), both backed by L2(hit=10, local miss=20%, DRAM=150 -> L1 miss penalty = 40 cyc):
    # CPI_total = 1.0 + 1.0*(0.02*40) + 0.30*(0.05*40) = 1.0 + 0.8 + 0.6 = 2.40!
    # Without L2 (miss penalty 150 cyc): CPI_total = 1.0 + 1.0*(0.02*150) + 0.30*(0.05*150) = 1.0 + 3.0 + 2.25 = 6.25!
    cpi_no_l2 = 1.0 + 1.0 * (0.02 * 150.0) + 0.30 * (0.05 * 150.0)
    cpi_l2 = 1.0 + 1.0 * (0.02 * 40.0) + 0.30 * (0.05 * 40.0)
    assert_close(cpi_no_l2, 6.25, 1e-9, "CPI no L2")
    assert_close(cpi_l2, 2.40, 1e-9, "CPI with L2")
    assert_close(cpi_no_l2 / cpi_l2, 2.604167, 1e-4, "Speedup from L2")

    # 7. Matrix Multiplication Miss Rate [Mod14 #45-54] (B=32 B = 4 doubles)
    # ijk/jik: A(0.25) + B(1.00) + C(0.00) = 1.25 misses/iter
    # kij/ikj: A(0.00) + B(0.25) + C(0.25) = 0.50 misses/iter
    # jki/kji: A(1.00) + B(0.00) + C(1.00) = 2.00 misses/iter
    assert_close(0.25 + 1.0 + 0.0, 1.25, 1e-9, "MatMul ijk")
    assert_close(0.0 + 0.25 + 0.25, 0.50, 1e-9, "MatMul kij")
    assert_close(1.0 + 0.0 + 1.0, 2.00, 1e-9, "MatMul jki")
    # Also check Blocking [Mod14 #58-63]: B_line = 8 doubles (64B), block tile b x b where 3*b^2*8 < C_bytes
    # For C = 32 KiB (32768 B): 3 * b^2 * 8 < 32768 -> b^2 < 1365.33 -> b_max = 36 (or power-of-2 b = 32)!
    assert 3 * (32**2) * 8 == 24576 < 32768
    assert 3 * (64**2) * 8 == 98304 > 32768

    # 8. Latihan Mandiri M04 checks
    # Lat 4.1: 32 KiB, 4-way, 64 B block, 32-bit PA, Write-Back + 2-bit LRU
    lat41 = cache_sram_bits(32, 32768, 4, 64, write_back=True, lru_bits_per_line=2)
    assert lat41["S"] == 128 and lat41["s"] == 7 and lat41["b"] == 6 and lat41["t"] == 19
    assert lat41["per_line"] == 535 and lat41["total_bits"] == 273920 and lat41["total_bytes"] == 34240

    # Lat 4.2: 8-bit addr: 0x04, 0x24, 0x05, 0x25, 0x04 on C=16B, B=4B -> DM (S=4,E=1) vs 2-Way (S=2,E=2)
    # Note block(0x04)=1, block(0x24)=9 -> both map to Set 1 in DM (and Set 1 in 2-Way!)
    lat42_addrs = [0x04, 0x24, 0x05, 0x25, 0x04]
    r42_dm = simulate_cache(lat42_addrs, m_bits=8, S=4, E=1, B=4, repl="LRU")
    r42_2w = simulate_cache(lat42_addrs, m_bits=8, S=2, E=2, B=4, repl="LRU")
    assert r42_dm["hits"] == 0 and r42_dm["misses"] == 5
    assert r42_2w["hits"] == 3 and r42_2w["misses"] == 2

    # Lat 4.3: L1 hit=1, MR_L1=4%, L2 hit=12, MR_L2_local=25%, DRAM=160; 1.4 mem access/instr, CPI_base=1.0
    l1_pen = 12.0 + 0.25 * 160.0  # 52 cyc
    amat_43 = 1.0 + 0.04 * l1_pen  # 3.08 cyc
    cpi_43 = 1.0 + 1.4 * 0.04 * l1_pen  # 1.0 + 2.912 = 3.912
    assert_close(0.04 * 0.25, 0.01, 1e-9, "Lat 4.3 Global MR")
    assert_close(amat_43, 3.08, 1e-9, "Lat 4.3 AMAT")
    assert_close(cpi_43, 3.912, 1e-9, "Lat 4.3 CPI_total")

    # Lat 4.4: int32_t (4 B), B = 32 B (8 elems/block): row-major miss rate = 4/32 = 12.5%, col-major = 100%
    assert_close(4.0 / 32.0, 0.125, 1e-9, "Lat 4.4 row-major miss rate")

    # Lat 4.5: 3C classification on C=8 B, B=4 B DM (S=2, E=1) for trace 0x00, 0x08, 0x00, 0x08, 0x00, 0x08
    c3_45 = classify_3c_misses([0x00, 0x08, 0x00, 0x08, 0x00, 0x08], m_bits=8, S=2, E=1, B=4, repl="LRU")
    assert c3_45 == {"total_misses": 6, "compulsory": 2, "capacity": 0, "conflict": 4}

    print(
        f"  PASS M04: DM/2W/FA hits=({r_dm['hits']},{r_2w['hits']},{r_fa['hits']}), "
        f"SRAM={sram_ex['total_bits']}b, AMAT={amat_no_l2}->{amat_with_l2} cyc, "
        f"CPI={cpi_no_l2}->{cpi_l2}"
    )


# ==============================================================================
# 3. VERIFIKASI MODUL 05: VIRTUAL MEMORY, PAGE TABLE, TLB, VIPT/PIPT
# ==============================================================================
def verify_modul_05() -> None:
    print("[M05] Memeriksa Virtual Memory, Page Table, TLB, VIPT/PIPT, dan Simple Memory System...")

    # 1. Flat vs Multi-Level Page Table Size
    # Case A: 32-bit VA, 4 KiB page (p=12), 4-byte PTE -> 2^20 entries * 4B = 4 MiB flat
    flat_32 = (2**(32 - 12)) * 4
    assert flat_32 == 4 * 1024 * 1024  # 4 MiB
    # 2-level (10 | 10 | 12): L1 = 1024 * 4B = 4 KiB. Suppose process uses 1 L2 for code/data + 1 L2 for stack = 3 pages (12 KiB)!
    assert 1024 * 4 == 4096
    two_lvl_sparse = 3 * 4096  # 12 KiB vs 4096 KiB -> 99.7% reduction!
    assert_close((1 - two_lvl_sparse / flat_32) * 100.0, 99.70703125, 1e-6, "2-level savings")

    # Case B: 48-bit VA, 4 KiB page (p=12), 8-byte PTE [Mod15 #37] -> 2^36 * 8 = 2^39 = 512 GiB flat!
    flat_48 = (2**(48 - 12)) * 8
    assert flat_48 == 512 * (1024**3)
    # 4-level (9 | 9 | 9 | 9 | 12): each table = 512 * 8B = 4 KiB!

    # 2. Page Fault AMAT impact
    # DRAM hit = 100 ns, Disk page fault = 10 ms = 10,000,000 ns
    # If p_fault = 1e-4 (0.01%): EAT = (1 - p)*100 + p*10_000_000 ~ 1100 ns (11x slowdown!)
    # For slowdown < 10% (EAT <= 110 ns): p * (10_000_000 - 100) <= 10 -> p <= 1.0e-6 (1 in a million!)
    p_max = 10.0 / (10_000_000.0 - 100.0)
    assert_close(p_max, 1.00001e-6, 1e-10, "Page fault max rate for <10% slowdown")

    # 3. TLB AMAT Effect
    # Without TLB (2-level PT walk): each memory access needs 2 PT reads + 1 data read
    # With TLB (hit rate 99%, TLB hit = 0 extra cyc, L1 hit = 1 cyc, DRAM = 100 cyc)
    # Suppose 1-level PT in DRAM (hit=1, miss=100): EAT_no_tlb = 100 (PT) + cache_EAT
    # Suppose page walk on TLB miss costs 100 cycles (flat) or 200 cycles (2-level DRAM):
    # EAT_with_tlb_penalty = 0.01 * 200 = 2.0 extra cycles per mem ref vs 200 cycles without TLB!
    assert_close(0.01 * 200.0, 2.0, 1e-9, "TLB miss penalty amortized")

    # 4. VIPT Condition: s + b <= p  <=>  C / E <= P
    # Core i7 [Mod15 #62]: P = 4 KiB (p=12), L1 = 32 KiB, E = 8, B = 64 B -> b=6, S=64 -> s=6 -> s+b = 12 <= 12 (VALID!)
    assert 32768 // 8 == 4096
    # What if L1 = 64 KiB, 8-way, B=64 B, P=4 KiB? s=7, b=6 -> s+b=13 > 12 (aliasing risk!) -> must raise E to 16-way (64 KiB / 16 = 4 KiB)!
    assert 65536 // 16 == 4096

    # 5. Simple Memory System End-to-End Walkthrough [Mod15 #47-55]
    # n=14 VA, m=12 PA, P=64 B (p=6), TLB 16 entries 4-way (4 sets, t=2), Cache DM 16 lines 4B/line (s=4, b=2, CT=6)
    tlb = {
        0: [(0x03, None, 0), (0x09, 0x0D, 1), (0x00, None, 0), (0x07, 0x02, 1)],
        1: [(0x03, 0x2D, 1), (0x02, None, 0), (0x04, None, 0), (0x0A, None, 0)],
        2: [(0x02, None, 0), (0x08, None, 0), (0x06, None, 0), (0x03, None, 0)],
        3: [(0x07, None, 0), (0x03, 0x0D, 1), (0x0A, 0x34, 1), (0x02, None, 0)],
    }
    pt = {
        0x00: (0x28, 1), 0x01: (None, 0), 0x02: (0x33, 1), 0x03: (0x02, 1),
        0x04: (None, 0), 0x05: (0x16, 1), 0x06: (None, 0), 0x07: (None, 0),
        0x08: (0x13, 1), 0x09: (0x17, 1), 0x0A: (0x09, 1), 0x0B: (None, 0),
        0x0C: (None, 0), 0x0D: (0x2D, 1), 0x0E: (0x11, 1), 0x0F: (0x0D, 1),
    }
    cache = {
        0x0: (0x19, 1, [0x99, 0x11, 0x23, 0x11]),
        0x1: (0x15, 0, None),
        0x2: (0x1B, 1, [0x00, 0x02, 0x04, 0x08]),
        0x3: (0x36, 0, None),
        0x4: (0x32, 1, [0x43, 0x6D, 0x8F, 0x09]),
        0x5: (0x0D, 1, [0x36, 0x72, 0xF0, 0x1D]),
        0x6: (0x31, 0, None),
        0x7: (0x16, 1, [0x11, 0xC2, 0xDF, 0x03]),
        0x8: (0x24, 1, [0x3A, 0x00, 0x51, 0x89]),
        0x9: (0x2D, 0, None),
        0xA: (0x2D, 1, [0x93, 0x15, 0xDA, 0x3B]),
        0xB: (0x0B, 0, None),
        0xC: (0x12, 0, None),
        0xD: (0x16, 1, [0x04, 0x96, 0x34, 0x15]),
        0xE: (0x13, 1, [0x83, 0x77, 0x1B, 0xD3]),
        0xF: (0x14, 0, None),
    }

    def sms_translate(va: int) -> dict:
        vpo = va & 0x3F
        vpn = (va >> 6) & 0xFF
        tlbi = vpn & 0x3
        tlbt = vpn >> 2
        tlb_hit = False
        ppn = None
        for tag, p, v in tlb[tlbi]:
            if v == 1 and tag == tlbt:
                tlb_hit = True
                ppn = p
                break
        page_fault = False
        if not tlb_hit:
            p, v = pt[vpn]
            if v == 0:
                page_fault = True
            else:
                ppn = p
        if page_fault:
            return {"va": va, "vpn": vpn, "vpo": vpo, "tlbi": tlbi, "tlbt": tlbt,
                    "tlb_hit": False, "page_fault": True, "pa": None, "cache_hit": False, "byte": None}
        pa = (ppn << 6) | vpo
        co = pa & 0x3
        ci = (pa >> 2) & 0xF
        ct = pa >> 6
        c_tag, c_val, c_bytes = cache[ci]
        c_hit = (c_val == 1 and c_tag == ct)
        byte_val = c_bytes[co] if c_hit else None
        return {
            "va": va, "vpn": vpn, "vpo": vpo, "tlbi": tlbi, "tlbt": tlbt,
            "tlb_hit": tlb_hit, "page_fault": False, "ppn": ppn, "pa": pa,
            "co": co, "ci": ci, "ct": ct, "cache_hit": c_hit, "byte": byte_val,
        }

    r1 = sms_translate(0x03D4)
    assert r1["vpn"] == 0x0F and r1["tlbi"] == 0x3 and r1["tlbt"] == 0x03 and r1["tlb_hit"]
    assert r1["ppn"] == 0x0D and r1["pa"] == 0x354 and r1["ci"] == 0x5 and r1["ct"] == 0x0D and r1["co"] == 0 and r1["cache_hit"] and r1["byte"] == 0x36

    r2 = sms_translate(0x0369)
    assert r2["vpn"] == 0x0D and r2["tlbi"] == 0x1 and r2["tlbt"] == 0x03 and r2["tlb_hit"]
    assert r2["ppn"] == 0x2D and r2["pa"] == 0xB69 and r2["ci"] == 0xA and r2["ct"] == 0x2D and r2["co"] == 1 and r2["cache_hit"] and r2["byte"] == 0x15

    r3 = sms_translate(0x0020)
    assert r3["vpn"] == 0x00 and r3["tlbi"] == 0x0 and r3["tlbt"] == 0x00 and not r3["tlb_hit"] and not r3["page_fault"]
    assert r3["ppn"] == 0x28 and r3["pa"] == 0xA20 and r3["ci"] == 0x8 and r3["ct"] == 0x28 and r3["co"] == 0 and not r3["cache_hit"]

    r4 = sms_translate(0x0058)
    assert r4["vpn"] == 0x01 and r4["tlbi"] == 0x1 and r4["tlbt"] == 0x00 and not r4["tlb_hit"] and r4["page_fault"]

    # Bonus check: 0x00F1 -> VPN = 0x03, VPO = 0x31 -> TLBI = 3, TLBT = 0x00 -> TLB Miss! PT[0x03] -> PPN = 0x02
    # PA = (0x02 << 6) | 0x31 = 0x0B1 -> CI = (0x0B1 >> 2)&0xF = 0xC, CT = 0x02 -> Cache[C] valid=0 -> Cache Miss!
    r5 = sms_translate(0x00F1)
    assert r5["vpn"] == 0x03 and not r5["tlb_hit"] and not r5["page_fault"] and r5["pa"] == 0x0B1 and r5["ci"] == 0xC and not r5["cache_hit"]

    # Bonus check: 0x028C -> VPN = 0x0A, VPO = 0x0C -> TLBI = 2, TLBT = 0x02 -> TLB Miss! (Set 2 way 0 has tag 02 valid=0!)
    # PT[0x0A] -> PPN = 0x09 -> PA = (0x09 << 6) | 0x0C = 0x24C -> CI = 0x3, CT = 0x09 -> Cache[3] valid=0 -> Miss!
    # What about 0x03AC -> VPN = 0x0E, VPO = 0x2C -> TLBI = 2, TLBT = 0x03 -> TLB Miss! PT[0x0E] -> PPN = 0x11 -> PA = 0x46C -> CI = 0xB -> valid=0
    # What about 0x039F -> VPN = 0x0E (0x0380..0x03BF)?
    # Check all 256*64 or valid VPNs that TLB hits:
    # TLB hits occur ONLY for: VPN 0x0F (PPN 0x0D), VPN 0x0D (PPN 0x2D), VPN 0x1C (Set 0 tag 7 -> PPN 0x02), VPN 0x2B (Set 3 tag A -> PPN 0x34)!
    # Let's check VA = 0x034A (VPN 0x0D, VPO 0x0A): PA = 0xB4A, CI = 0x2, CT = 0x2D vs Cache[2] tag 0x1B -> Miss!
    # Check VA = 0x03D4..0x03D7 (PPN 0x0D, CI=5, CT=0x0D -> Hit!) and VA = 0x0368..0x036B (PPN 0x2D, CI=A, CT=0x2D -> Hit!)

    # 6. RV32I Sv32 + VIPT Integration Exercise Check:
    # Suppose RV32 Sv32: 32-bit VA (10 | 10 | 12), 34-bit or 32-bit PA (PPN=20, PPO=12)
    # Example: VA = 0x80402114 -> VPN1 = 0x201 (513), VPN0 = 0x002 (2), VPO = 0x114
    va_sv32 = 0x80402114
    vpn1 = (va_sv32 >> 22) & 0x3FF
    vpn0 = (va_sv32 >> 12) & 0x3FF
    vpo32 = va_sv32 & 0xFFF
    assert vpn1 == 0x201 and vpn0 == 0x002 and vpo32 == 0x114
    # Suppose TLB 64 entries 4-way -> S_tlb = 16 sets (t=4), TLBI = VPN[3:0] = 0x2, TLBT = VPN[19:4] = 0x8040!
    vpn_full = va_sv32 >> 12
    assert (vpn_full & 0xF) == 0x2 and (vpn_full >> 4) == 0x8040
    # Suppose L1 VIPT Cache: 16 KiB, 4-way, B = 64 B -> S = 64 (s=6), b = 6 -> s+b = 12 <= 12 (VIPT safe!)
    # CI = PA[11:6] = VA[11:6] = (0x114 >> 6) = 0x4; CO = 0x14!
    assert ((vpo32 >> 6) & 0x3F) == 0x4 and (vpo32 & 0x3F) == 0x14

    # 7. Latihan Mandiri M05 checks
    # Lat 5.1: 32-bit VA, 8 KiB page (p=13), 4-byte PTE -> 2^19 entries = 524288 entries * 4B = 2 MiB flat; 2-level (9 | 10 | 13)
    assert (2**(32 - 13)) == 524288
    assert 524288 * 4 == 2 * 1024 * 1024
    assert 9 + 10 + 13 == 32

    # Lat 5.2: Simple Memory System checks for 0x036A, 0x00B4, 0x0184
    l52_a = sms_translate(0x036A)  # VPN=0x0D -> TLB hit (PPN=0x2D), PA=0xB6A, CI=0xA, CT=0x2D, CO=2 -> Byte=0xDA
    l52_b = sms_translate(0x00B4)  # VPN=0x02 -> TLB miss, PT hit (PPN=0x33), PA=0xCF4, CI=0xD, CT=0x33 -> Cache[D] tag=0x16 -> Cache Miss
    l52_c = sms_translate(0x0184)  # VPN=0x06 -> TLB miss, PT[0x06] valid=0 -> Page Fault
    assert l52_a["tlb_hit"] and l52_a["cache_hit"] and l52_a["byte"] == 0xDA and l52_a["pa"] == 0xB6A
    assert not l52_b["tlb_hit"] and not l52_b["page_fault"] and l52_b["pa"] == 0xCF4 and l52_b["ci"] == 0xD and not l52_b["cache_hit"]
    assert not l52_c["tlb_hit"] and l52_c["page_fault"]

    # Lat 5.3: 64 KiB L1 VIPT, B = 64 B, P = 4 KiB (p=12), 34-bit PA -> E_min = 64 KiB / 4 KiB = 16-way
    # S = 64 KiB / (16 * 64) = 64 sets -> s=6, b=6, t = 34 - 6 - 6 = 22 bit
    assert 65536 // 4096 == 16
    assert 65536 // (16 * 64) == 64

    # Lat 5.4: AMAT with TLB + Cache + Page Fault
    # TLB hit=98% (0 extra), TLB miss=2% (100 cyc); L1 hit=1, L1 miss=5% (100 cyc); PF rate=1e-6 (5e6 cyc)
    # EAT = 0.02*100 + (1 + 0.05*100) + 1e-6 * 5_000_000 = 2.0 + 6.0 + 5.0 = 13.0 cyc!
    eat_54 = 0.02 * 100.0 + (1.0 + 0.05 * 100.0) + 1e-6 * 5_000_000.0
    assert_close(eat_54, 13.0, 1e-9, "Lat 5.4 Combined EAT")

    # Lat 5.5: 48-bit VA, 4 KiB page, 8-byte PTE -> 512 GiB flat vs 7 * 4 KiB = 28 KiB 4-level
    assert (2**(48 - 12)) * 8 == 512 * (1024**3)
    assert (2**9) * 8 == 4096 and (1 + 2 + 2 + 2) * 4 == 28

    print(
        f"  PASS M05: Flat32={flat_32//1024}KiB, 2-lvl={two_lvl_sparse//1024}KiB, "
        f"SMS(0x03D4->0x{r1['byte']:02X}, 0x0369->0x{r2['byte']:02X}, 0x0020->Miss, 0x0058->PF), "
        f"Sv32 VPN=({vpn1:#x},{vpn0:#x})"
    )


if __name__ == "__main__":
    verify_modul_03()
    verify_modul_04()
    verify_modul_05()
    print("\nALL EL3011 MODUL 03-05 VERIFICATIONS PASSED.")
