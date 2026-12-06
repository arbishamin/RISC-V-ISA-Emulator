from assembler.assembler import Assembler
from cpu.processor import Processor

# 1. Assemble the code
print("Assembling examples/arithmetic.asm...")
asm = Assembler()
machine_code = asm.assemble_file('examples/arithmetic.asm', 'examples/arithmetic.bin')

# 2. Load into CPU
cpu = Processor()
cpu.load_program(machine_code)

# 3. Run the CPU
print('Starting Execution...')
cpu.run()

# 4. Print Results
print('\n--- Final Register State ---')
regs = cpu.registers.dump()
for i in range(4):
    print(f"x{i}: {regs[f'x{i}']}")
print(f'PC: {cpu.pc}')