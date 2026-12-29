import unittest
from assembler.assembler import Assembler
from cpu.processor import Processor
from utils.exceptions import EmulatorError


class ProcessorTests(unittest.TestCase):
    def test_cycle_snapshot_and_pc(self):
        cpu = Processor()
        cpu.load_program(Assembler().assemble("ADDI x1, x0, 5\nADDI x2, x1, -2"))
        cpu.step()
        self.assertEqual(cpu.pc, 4)
        self.assertEqual(cpu.last_cycle["writeback"], (1, 5))
        cpu.step()
        self.assertEqual(cpu.last_cycle["alu"], ("ADD", 5, -2, 3))
        self.assertEqual(cpu.pc, 8)
        self.assertEqual(cpu.step(), "End of program")
        self.assertEqual(cpu.instructions, 2)

    def test_invalid_word_does_not_commit(self):
        cpu = Processor()
        cpu.load_program([0xffffffff])
        with self.assertRaises(EmulatorError):
            cpu.step()
        self.assertEqual((cpu.pc, cpu.instructions), (0, 0))
        self.assertIsNone(cpu.last_cycle)

    def test_loop_limit(self):
        cpu = Processor()
        cpu.load_program(Assembler().assemble("loop: JAL x0, loop"))
        self.assertEqual(cpu.run(7), ("limit", 7))
        self.assertEqual(cpu.pc, 0)
        self.assertEqual(cpu.registers.read(0), 0)
