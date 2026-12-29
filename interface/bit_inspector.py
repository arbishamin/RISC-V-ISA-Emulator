"""Explain the fields of supported 32-bit instruction words."""
from cpu.control_unit import ControlUnit


def describe_word(word):
    word &= 0xffffffff
    decoded = ControlUnit().decode(word)
    kind = decoded["type"]
    common = [("funct3", 12, 3, "Operation selector"), ("opcode", 0, 7, "Instruction family")]
    if kind == "R":
        fields = [("funct7", 25, 7, "Operation selector"), ("rs2", 20, 5, "Second source register"),
                  ("rs1", 15, 5, "First source register"), common[0],
                  ("rd", 7, 5, "Destination register"), common[1]]
    elif kind == "I":
        fields = [("imm[11:0]", 20, 12, "Signed immediate"), ("rs1", 15, 5, "Source or base register"),
                  common[0], ("rd", 7, 5, "Destination register"), common[1]]
    elif kind in ("S", "B"):
        fields = [("imm high", 25, 7, "Upper immediate bits"), ("rs2", 20, 5, "Second source register"),
                  ("rs1", 15, 5, "First source or base register"), common[0],
                  ("imm low", 7, 5, "Lower immediate bits"), common[1]]
        if kind == "B":
            fields[0] = ("imm[12|10:5]", 25, 7, "Split branch offset bits")
            fields[4] = ("imm[4:1|11]", 7, 5, "Split branch offset bits")
    else:
        fields = [("imm[20|10:1|11|19:12]", 12, 20, "Reordered jump offset bits"),
                  ("rd", 7, 5, "Destination register"), common[1]]
    result = []
    for name, start, width, meaning in fields:
        value = (word >> start) & ((1 << width) - 1)
        result.append((name, f"{start + width - 1}:{start}", f"{value:0{width}b}", meaning))
    return decoded, result
