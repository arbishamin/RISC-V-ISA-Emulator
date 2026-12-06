"""Arithmetic Logic Unit (ALU)."""

from utils.exceptions import ALUError

class ALU:
    @staticmethod
    def _to_signed(val):
        val = val & 0xFFFFFFFF
        return val - 0x100000000 if val & 0x80000000 else val

    def execute(self, op, a, b):
        if op == "ADD":
            return self._to_signed(a + b)
        elif op == "SUB":
            return self._to_signed(a - b)
        elif op == "AND":
            return self._to_signed(a & b)
        elif op == "OR":
            return self._to_signed(a | b)
        elif op == "XOR":
            return self._to_signed(a ^ b)
        elif op == "SLT":
            return 1 if a < b else 0
        else:
            raise ALUError(f"Operation {op} not supported by ALU yet.")