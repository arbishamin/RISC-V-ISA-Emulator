"""Render a supported machine word as assembly."""
from cpu.control_unit import ControlUnit


def disassemble(word):
    d = ControlUnit().decode(word & 0xffffffff)
    op, kind = d["mnemonic"], d["type"]
    if kind == "R":
        return f"{op} x{d['rd']}, x{d['rs1']}, x{d['rs2']}"
    if kind == "I" and op in ("LB", "LH", "LW", "JALR"):
        return f"{op} x{d['rd']}, {d['imm']}(x{d['rs1']})"
    if kind == "I":
        return f"{op} x{d['rd']}, x{d['rs1']}, {d['imm']}"
    if kind == "S":
        return f"{op} x{d['rs2']}, {d['imm']}(x{d['rs1']})"
    if kind == "B":
        return f"{op} x{d['rs1']}, x{d['rs2']}, {d['imm']}"
    return f"{op} x{d['rd']}, {d['imm']}"
