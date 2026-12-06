"""Command Line Interface for the CPU emulator."""
import sys
import os
from assembler.assembler import Assembler
from cpu.processor import Processor

def print_registers(cpu):
    print("\n--- Registers ---")
    regs = cpu.registers.dump()
    # Print only non-zero registers to keep it clean
    for i in range(32):
        val = regs[f"x{i}"]
        if val != 0 or i == 0:
            print(f"x{i}: {val}")
    print(f"PC: {cpu.pc}")

def run_cli():
    if len(sys.argv) < 3:
        print("Usage:")
        print("  py main.py run <file.asm>        (Run full program)")
        print("  py main.py step <file.asm>       (Run step-by-step)")
        return

    command = sys.argv[1].lower()
    filepath = sys.argv[2]

    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        return

    # Assemble
    asm = Assembler()
    try:
        machine_code = asm.assemble_file(filepath, filepath.replace('.asm', '.bin'))
    except Exception as e:
        print(f"Assembly Error: {e}")
        return

    # Load
    cpu = Processor()
    cpu.load_program(machine_code)

    if command == "run":
        print(f"Running {filepath}...\n")
        cpu.run()
        print_registers(cpu)

    elif command == "step":
        print(f"Stepping through {filepath}...")
        print("Press Enter to execute the next instruction (or type 'q' to quit).\n")
        
        steps = 0
        # Yahan humne while True lagaya hai taake user khud control kare
        while True:
            instruction = cpu.memory.read_word(cpu.pc)
            if instruction == 0:
                print(f"\nReached empty memory at PC {cpu.pc}. Halted.")
                break
                
            status = cpu.step()
            steps += 1
            print(f"[Step {steps}] {status} (PC changed to {cpu.pc})")
            
            # Wait for user input
            user_input = input("> ")
            if user_input.lower() == 'q':
                print("Execution stopped by user.")
                break

        print_registers(cpu)
    else:
        print(f"Unknown command: {command}. Use 'run' or 'step'.")