import unittest
from assembler.assembler import Assembler
from assembler.disassembler import disassemble
from cpu.processor import Processor
from utils.exceptions import MemoryError, EmulatorError


def run(source):
    cpu = Processor()
    cpu.load_program(Assembler().assemble(source))
    status, _ = cpu.run(500)
    if status != "finished":
        raise AssertionError("Program did not finish")
    return cpu


class ExtendedISATests(unittest.TestCase):
    def test_shifts_and_comparisons(self):
        cpu = run("""ADDI x1, x0, -8
ADDI x2, x0, 33
SLL x3, x1, x2
SRL x4, x1, x2
SRA x5, x1, x2
SLTU x6, x1, x2
SLTI x7, x1, 0
""")
        self.assertEqual([cpu.registers.read(i) for i in range(3, 8)],
                         [-16, 2147483644, -4, 0, 1])

    def test_immediate_logic(self):
        cpu = run("""ADDI x1, x0, 10
ANDI x2, x1, 6
ORI x3, x1, 5
XORI x4, x1, -1
""")
        self.assertEqual([cpu.registers.read(i) for i in range(2, 5)], [2, 15, -11])

    def test_signed_and_unsigned_branches(self):
        for op, taken in (("BLT", True), ("BGE", False), ("BLTU", False), ("BGEU", True)):
            with self.subTest(op=op):
                cpu = run(f"""ADDI x1, x0, -1
ADDI x2, x0, 1
{op} x1, x2, target
ADDI x3, x0, 7
target: ADDI x4, x0, 9
""")
                self.assertEqual(cpu.registers.read(3), 0 if taken else 7)
                self.assertEqual(cpu.registers.read(4), 9)

    def test_byte_halfword_and_sign_extension(self):
        cpu = run("""ADDI x10, x0, 512
ADDI x1, x0, -128
SB x1, 1(x10)
LB x2, 1(x10)
ADDI x3, x0, -300
SH x3, 2(x10)
LH x4, 2(x10)
""")
        self.assertEqual(cpu.registers.read(2), -128)
        self.assertEqual(cpu.registers.read(4), -300)
        self.assertEqual(cpu.memory.read_word(512) & 0xffffffff, 0xfed48000)
        self.assertEqual((cpu.reads, cpu.writes), (2, 2))

    def test_jalr_clears_low_bit_and_links(self):
        cpu = run("""ADDI x1, x0, 13
JALR x2, 0(x1)
ADDI x3, x0, 99
ADDI x4, x0, 7
""")
        self.assertEqual(cpu.registers.read(2), 8)
        self.assertEqual(cpu.registers.read(3), 0)
        self.assertEqual(cpu.registers.read(4), 7)

    def test_alignment_and_bounds(self):
        for source in ("LH x1, 1(x0)", "SW x1, 2(x0)", "LB x1, -1(x0)"):
            with self.subTest(source=source), self.assertRaises(MemoryError):
                run(source)
        with self.assertRaises(EmulatorError):
            run("ADDI x1, x0, 6\nJALR x2, 0(x1)")

    def test_new_encodings_round_trip(self):
        source = """SLL x1, x2, x3
SRL x1, x2, x3
SRA x1, x2, x3
SLTU x1, x2, x3
SLTI x1, x2, -2
ANDI x1, x2, 15
ORI x1, x2, 15
XORI x1, x2, 15
LB x1, -1(x2)
LH x1, 2(x2)
SB x1, 1(x2)
SH x1, 2(x2)
BLT x1, x2, -4
BGE x1, x2, -4
BLTU x1, x2, -4
BGEU x1, x2, -4
JALR x1, 0(x2)"""
        asm = Assembler()
        words = asm.assemble(source)
        self.assertEqual(asm.assemble("\n".join(map(disassemble, words))), words)
