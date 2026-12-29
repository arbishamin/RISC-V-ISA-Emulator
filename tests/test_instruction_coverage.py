"""Independent execution checks for every supported mnemonic."""
import unittest
from assembler.assembler import Assembler
from cpu.processor import Processor
from config import SUPPORTED_INSTRUCTIONS


def machine(source):
    cpu = Processor()
    cpu.load_program(Assembler().assemble(source))
    status, _ = cpu.run(100)
    if status != "finished":
        raise AssertionError("Program did not finish")
    return cpu


class InstructionCoverage(unittest.TestCase):
    def check_register(self, op, expected, immediate=False):
        operand = "3" if immediate else "x2"
        cpu = machine(f"ADDI x1, x0, -8\nADDI x2, x0, 3\n{op} x3, x1, {operand}")
        self.assertEqual(cpu.registers.read(3), expected)
        self.assertEqual(cpu.counts[op], 3 if op == "ADDI" else 1)

    def check_branch(self, op, taken):
        cpu = machine(f"ADDI x1, x0, -1\nADDI x2, x0, 1\n{op} x1, x2, end\n"
                      "ADDI x3, x0, 7\nend: ADDI x4, x0, 9")
        self.assertEqual(cpu.registers.read(3), 0 if taken else 7)
        self.assertEqual(cpu.registers.read(4), 9)
        self.assertEqual(cpu.counts[op], 1)

    def check_load(self, op):
        cpu = Processor()
        cpu.load_program(Assembler().assemble(f"ADDI x10, x0, 512\n{op} x1, 0(x10)"))
        cpu.memory.write_word(512, -2)
        cpu.run()
        self.assertEqual(cpu.registers.read(1), -2)
        self.assertEqual(cpu.reads, 1)

    def check_store(self, op, expected):
        cpu = machine(f"ADDI x10, x0, 512\nADDI x1, x0, -2\n{op} x1, 0(x10)")
        self.assertEqual(cpu.memory.read_word(512) & 0xffffffff, expected)
        self.assertEqual(cpu.writes, 1)

    def test_jal(self):
        cpu = machine("JAL x3, end\nADDI x4, x0, 9\nend: ADDI x5, x0, 2")
        self.assertEqual((cpu.registers.read(3), cpu.registers.read(4), cpu.registers.read(5)), (4, 0, 2))

    def test_jalr(self):
        cpu = machine("ADDI x1, x0, 13\nJALR x3, 0(x1)\nADDI x4, x0, 9\nADDI x5, x0, 2")
        self.assertEqual((cpu.registers.read(3), cpu.registers.read(4), cpu.registers.read(5)), (8, 0, 2))


def make_test(fn, *args):
    def test(self):
        fn(self, *args)
    return test


REG = {"ADD": -5, "SUB": -11, "AND": 0, "OR": -5, "XOR": -5, "SLT": 1,
       "SLTU": 0, "SLL": -64, "SRL": 536870911, "SRA": -1}
IMM = {"ADDI": -5, "ANDI": 0, "ORI": -5, "XORI": -5, "SLTI": 1}
BRANCH = {"BEQ": False, "BNE": True, "BLT": True, "BGE": False, "BLTU": False, "BGEU": True}
for op, result in REG.items():
    setattr(InstructionCoverage, "test_" + op.lower(), make_test(InstructionCoverage.check_register, op, result))
for op, result in IMM.items():
    setattr(InstructionCoverage, "test_" + op.lower(), make_test(InstructionCoverage.check_register, op, result, True))
for op, taken in BRANCH.items():
    setattr(InstructionCoverage, "test_" + op.lower(), make_test(InstructionCoverage.check_branch, op, taken))
for op in ("LB", "LH", "LW"):
    setattr(InstructionCoverage, "test_" + op.lower(), make_test(InstructionCoverage.check_load, op))
for op, value in {"SB": 0xfe, "SH": 0xfffe, "SW": 0xfffffffe}.items():
    setattr(InstructionCoverage, "test_" + op.lower(), make_test(InstructionCoverage.check_store, op, value))


class CoverageList(unittest.TestCase):
    def test_every_instruction_has_a_test(self):
        methods = unittest.defaultTestLoader.getTestCaseNames(InstructionCoverage)
        self.assertEqual({m[5:].upper() for m in methods}, set(SUPPORTED_INSTRUCTIONS))
