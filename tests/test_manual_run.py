"""Manual demonstration helper, safe to import during test discovery."""
from pathlib import Path
from assembler.assembler import Assembler
from cpu.processor import Processor


def main():
    root = Path(__file__).resolve().parent.parent
    source = (root / "examples" / "arithmetic.asm").read_text(encoding="utf-8")
    cpu = Processor()
    cpu.load_program(Assembler().assemble(source))
    status, steps = cpu.run(1000)
    print(status, steps, cpu.registers.dump())


if __name__ == "__main__":
    main()
