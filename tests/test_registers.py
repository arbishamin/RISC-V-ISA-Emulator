import unittest
from cpu.registers import RegisterFile
from utils.exceptions import RegisterError


class RegisterTests(unittest.TestCase):
    def test_zero_and_signed_values(self):
        registers = RegisterFile()
        registers.write(0, 42)
        registers.write(1, 0xffffffff)
        self.assertEqual(registers.read(0), 0)
        self.assertEqual(registers.read(1), -1)

    def test_invalid_index(self):
        with self.assertRaises(RegisterError):
            RegisterFile().read(32)
