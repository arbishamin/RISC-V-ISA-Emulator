"""Parse the supported assembly subset and resolve source line locations."""
import re
from config import OPCODES
from utils.exceptions import AssemblyError


class Parser:
    def __init__(self):
        self.labels = {}

    def parse(self, assembly_text):
        self.labels = {}
        lines = []
        for number, raw in enumerate(assembly_text.splitlines(), 1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            if ":" in line:
                label, line = (part.strip() for part in line.split(":", 1))
                if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", label):
                    raise AssemblyError(f"Line {number}: Invalid label '{label}'")
                if label in self.labels:
                    raise AssemblyError(f"Line {number}: Duplicate label '{label}'")
                self.labels[label] = len(lines)
            if line:
                lines.append((line, number))
        result = []
        for line, number in lines:
            parts = line.split(None, 1)
            mnemonic = parts[0].upper()
            if mnemonic not in OPCODES:
                raise AssemblyError(f"Line {number}: Unknown instruction '{mnemonic}'")
            operands = parts[1].strip() if len(parts) > 1 else ""
            memory = re.fullmatch(r"(x\d+)\s*,\s*(-?(?:0x[0-9a-f]+|\d+))\s*\(\s*(x\d+)\s*\)", operands, re.I)
            if memory and mnemonic in ("LB", "LH", "LW", "SB", "SH", "SW", "JALR"):
                tokens = [memory[1], memory[3], memory[2]]
            else:
                tokens = [part.strip() for part in operands.split(",")] if "," in operands else operands.split()
            kind = OPCODES[mnemonic]["type"]
            pattern = {"R": "rrr", "I": "rri", "S": "rri", "B": "rrt", "J": "rt"}[kind]
            if len(tokens) != len(pattern):
                raise AssemblyError(f"Line {number}: Wrong operand count for {mnemonic}")
            args = []
            for token, expected in zip(tokens, pattern):
                if expected == "r":
                    match = re.fullmatch(r"x(\d+)", token, re.I)
                    if not match or int(match[1]) > 31:
                        raise AssemblyError(f"Line {number}: Invalid register '{token}'")
                    args.append(int(match[1]))
                else:
                    try:
                        args.append(int(token, 0) if token.lower().startswith(("0x", "-0x")) else int(token))
                    except ValueError:
                        if expected == "t" and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", token):
                            args.append(token)
                        else:
                            raise AssemblyError(f"Line {number}: Invalid immediate '{token}'") from None
            result.append((mnemonic, args, number, line))
        return result
