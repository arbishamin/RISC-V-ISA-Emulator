import unittest
from assembler.parser import Parser
from utils.exceptions import AssemblyError


class ParserTests(unittest.TestCase):
    def test_labels_comments_and_source_lines(self):
        parser = Parser()
        rows = parser.parse("# comment\nstart: ADDI x1, x0, 3\n\nBNE x1, x0, start")
        self.assertEqual(parser.labels, {"start": 0})
        self.assertEqual([row[2] for row in rows], [2, 4])
        self.assertEqual(rows[1][1], [1, 0, "start"])

    def test_memory_operands(self):
        rows = Parser().parse("SH x3, -0x2(x10)\nLB x1, 4(x10)")
        self.assertEqual(rows[0][1], [3, 10, -2])
        self.assertEqual(rows[1][1], [1, 10, 4])

    def test_invalid_source_has_line_number(self):
        for source in ("ADD x32, x0, x0", "ADDI x1, x0, nope", "BOGUS x1", "ADD x1, x2"):
            with self.subTest(source=source), self.assertRaisesRegex(AssemblyError, "Line 2"):
                Parser().parse("# comment\n" + source)

    def test_labels_reset_between_parses(self):
        parser = Parser()
        parser.parse("loop: ADDI x1, x0, 1")
        parser.parse("loop: ADDI x1, x0, 2")
        with self.assertRaisesRegex(AssemblyError, "Duplicate label"):
            parser.parse("a: ADDI x1, x0, 1\na: ADDI x1, x0, 2")
