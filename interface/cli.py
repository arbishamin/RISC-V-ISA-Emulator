"""Command-line access to the emulator."""
import argparse
from pathlib import Path
from assembler.assembler import Assembler
from cpu.processor import Processor
from utils.exceptions import EmulatorError


def print_registers(cpu):
    for name, value in cpu.registers.dump().items():
        print(f"{name:>3} {value:>12}  0x{value & 0xffffffff:08X}")
    print(f" PC  0x{cpu.pc:08X}")


def run_cli():
    parser = argparse.ArgumentParser(description="RV32 Workbench command line")
    parser.add_argument("command", choices=("run", "step", "assemble"))
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, help="Output hex file for assemble")
    parser.add_argument("--limit", type=int, default=100000)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    if args.command == "assemble" and not args.output:
        parser.error("assemble requires --output")
    try:
        codes = Assembler().assemble(args.source.read_text(encoding="utf-8"))
        if args.command == "assemble":
            if args.source.resolve() == args.output.resolve():
                parser.error("Output must differ from source")
            args.output.write_text("".join(f"{word:08X}\n" for word in codes), encoding="utf-8")
            print(f"Wrote {len(codes)} words to {args.output}")
            return
        cpu = Processor()
        cpu.load_program(codes)
        for count in range(args.limit):
            pc = cpu.pc
            result = cpu.step()
            if result == "End of program":
                print(f"Finished after {count} instructions.")
                break
            if args.command == "step":
                print(f"{pc:08X}  {result}")
                if input("Enter to step, q to quit: ").strip().lower() == "q":
                    break
        else:
            print("Execution limit reached.")
        print_registers(cpu)
    except (OSError, EmulatorError, EOFError) as exc:
        parser.exit(1, f"Error: {exc}\n")
