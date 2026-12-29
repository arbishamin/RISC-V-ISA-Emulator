import unittest
from assembler.assembler import Assembler
from interface.bit_inspector import describe_word


class BitInspectorTests(unittest.TestCase):
    def test_all_formats_cover_the_word(self):
        words = Assembler().assemble("ADD x1, x2, x3\nADDI x1, x2, -4\nSW x1, 8(x2)\n"
                                     "BEQ x1, x2, -4\nJAL x1, 8")
        for word in words:
            with self.subTest(word=hex(word)):
                decoded, fields = describe_word(word)
                self.assertEqual("".join(row[2] for row in fields), f"{word:032b}")
                self.assertIn(decoded["type"], "RISBJ")

    def test_signed_immediate(self):
        word = Assembler().assemble("ADDI x1, x2, -1")[0]
        self.assertEqual(describe_word(word)[0]["imm"], -1)
