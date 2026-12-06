"""Byte-addressable Memory."""

from config import MEMORY_SIZE, MEMORY_BASE

class Memory:
    def __init__(self):
        # Create a bytearray of size MEMORY_SIZE (4096 bytes), initialized to 0
        self.data = bytearray(MEMORY_SIZE)

    def _check_bounds(self, address, size):
        if address < MEMORY_BASE or (address + size) > (MEMORY_BASE + MEMORY_SIZE):
            raise Exception(f"Memory out of bounds at address {address}")

    def read_word(self, address):
        """Read 4 bytes (32-bit word) from memory."""
        self._check_bounds(address, 4)
        # Little-endian format (LSB first)
        val = (self.data[address] |
               (self.data[address+1] << 8) |
               (self.data[address+2] << 16) |
               (self.data[address+3] << 24))
        
        # Convert to signed integer
        if val & 0x80000000:
            val -= 0x100000000
        return val

    def write_word(self, address, value):
        """Write 4 bytes (32-bit word) to memory."""
        self._check_bounds(address, 4)
        # Convert to 32-bit unsigned
        val = value & 0xFFFFFFFF
        # Little-endian format
        self.data[address] = val & 0xFF
        self.data[address+1] = (val >> 8) & 0xFF
        self.data[address+2] = (val >> 16) & 0xFF
        self.data[address+3] = (val >> 24) & 0xFF