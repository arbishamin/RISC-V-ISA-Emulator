from assembler.assembler import Assembler
from cpu.control_unit import ControlUnit

asm = Assembler()
cu = ControlUnit()

print("--- Testing SW (Store Word) ---")
# SW x1, 0(x0)
code_sw = asm.assemble("SW x1, 0(x0)")[0]
print(f"Assembled Code: {code_sw:032b} (Hex: {code_sw:08X})")
decoded_sw = cu.decode(code_sw)
print(f"Decoded: {decoded_sw}")

print("\n--- Testing LW (Load Word) ---")
# LW x2, 0(x0)
code_lw = asm.assemble("LW x2, 0(x0)")[0]
print(f"Assembled Code: {code_lw:032b} (Hex: {code_lw:08X})")
decoded_lw = cu.decode(code_lw)
print(f"Decoded: {decoded_lw}")

print("\n--- Testing BNE (Branch) ---")
# BNE x1, x0, -4  (Jump back 4 bytes)
code_bne = asm.assemble("BNE x1, x0, -4")[0]
print(f"Assembled Code: {code_bne:032b} (Hex: {code_bne:08X})")
decoded_bne = cu.decode(code_bne)
print(f"Decoded: {decoded_bne}")