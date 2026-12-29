"""End-to-end tests for the supported instruction subset."""
import unittest
from pathlib import Path
from assembler.assembler import Assembler
from assembler.disassembler import disassemble
from cpu.processor import Processor
from utils.exceptions import AssemblyError

ROOT = Path(__file__).resolve().parent.parent


def execute(source, limit=1000):
    cpu = Processor()
    cpu.load_program(Assembler().assemble(source))
    for _ in range(limit):
        if cpu.step() == "End of program":
            return cpu
    raise AssertionError("Program did not halt within the step limit")


class IntegrationTests(unittest.TestCase):
    def example(self, name):
        return execute((ROOT / "examples" / (name + ".asm")).read_text(encoding="utf-8"))

    def test_arithmetic(self):
        cpu = self.example("arithmetic")
        self.assertEqual(cpu.registers.read(3), 30)

    def test_loop(self):
        cpu = self.example("loops")
        self.assertEqual(cpu.registers.read(1), 0)
        self.assertEqual(cpu.registers.read(2), 3)

    def test_factorial(self):
        self.assertEqual(self.example("factorial").registers.read(2), 120)

    def test_branch(self):
        self.assertEqual(self.example("conditions").registers.read(3), 42)

    def test_memory(self):
        cpu = self.example("memory")
        self.assertEqual(cpu.memory.read_word(512), 100)
        self.assertEqual(cpu.registers.read(2), 100)

    def test_zero_and_overflow(self):
        cpu = execute("ADDI x0, x0, 9\nADDI x1, x0, -1\nADDI x2, x1, 1")
        self.assertEqual(cpu.registers.read(0), 0)
        self.assertEqual(cpu.registers.read(1), -1)
        self.assertEqual(cpu.registers.read(2), 0)

    def test_jump_link(self):
        cpu = execute("JAL x1, target\nADDI x2, x0, 9\ntarget: ADDI x3, x0, 7")
        self.assertEqual(cpu.registers.read(1), 4)
        self.assertEqual(cpu.registers.read(2), 0)
        self.assertEqual(cpu.registers.read(3), 7)

    def test_reuse_and_errors(self):
        asm = Assembler()
        asm.assemble("loop: ADDI x1, x0, 1")
        asm.assemble("loop: ADDI x1, x0, 2")
        for source in ("ADD x32, x0, x0", "ADDI x1, x0, 2048",
                       "BEQ x0, x0, missing", "BAD x1", "JAL x0, 2"):
            with self.subTest(source=source), self.assertRaises(AssemblyError):
                asm.assemble(source)

    def test_disassembly_round_trip(self):
        asm = Assembler()
        source = "ADD x1, x2, x3\nADDI x1, x2, -4\nSW x3, 8(x2)\nLW x1, 8(x2)\nBEQ x1, x2, -4\nJAL x1, 8"
        codes = asm.assemble(source)
        self.assertEqual(asm.assemble("\n".join(map(disassemble, codes))), codes)
