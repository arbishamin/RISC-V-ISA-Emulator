"""Defines the instruction set architecture (decoding rules)."""

from config import OPCODES

def get_instruction_by_opcode(opcode, funct3=None, funct7=None):
    """Reverse lookup: Find mnemonic based on opcode, funct3, and funct7."""
    for mnemonic, info in OPCODES.items():
        if info["opcode"] == opcode:
            # Check type R (needs funct3 and funct7)
            if info["type"] == "R":
                if info.get("funct3") == funct3 and info.get("funct7") == funct7:
                    return mnemonic, info["type"]
            # Check type I/S/B (needs funct3)
            elif info["type"] in ["I", "S", "B"]:
                if info.get("funct3") == funct3:
                    return mnemonic, info["type"]
            # Check type J (only opcode)
            elif info["type"] == "J":
                return mnemonic, info["type"]
    return None, None