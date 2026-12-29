import unittest
from cpu.alu import ALU


class ALUTests(unittest.TestCase):
    def test_signed_wrap(self):
        self.assertEqual(ALU().execute("ADD", 2147483647, 1), -2147483648)
        self.assertEqual(ALU().execute("SUB", -2147483648, 1), 2147483647)

    def test_signed_comparison(self):
        self.assertEqual(ALU().execute("SLT", -1, 0), 1)
        self.assertEqual(ALU().execute("SLT", 1, -1), 0)
