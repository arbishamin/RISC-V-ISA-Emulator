import unittest
from assembler.assembler import Assembler


class EncodingTests(unittest.TestCase):
    def test_known_words(self):
        words = Assembler().assemble("ADDI x1, x0, 10\nADD x3, x1, x2\nSW x1, 0(x10)\nLW x2, 0(x10)")
        self.assertEqual(words, [0x00A00093, 0x002081B3, 0x00152023, 0x00052103])
