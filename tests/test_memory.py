import unittest
from cpu.memory import Memory
from utils.exceptions import MemoryError


class MemoryTests(unittest.TestCase):
    def test_word_round_trip(self):
        memory = Memory()
        memory.write_word(512, -123)
        self.assertEqual(memory.read_word(512), -123)

    def test_invalid_addresses(self):
        for address in (-4, 1, 4096):
            with self.subTest(address=address), self.assertRaises(MemoryError):
                Memory().read_word(address)
