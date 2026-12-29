"""Little-endian byte-addressable simulator memory."""
from config import MEMORY_SIZE, MEMORY_BASE
from utils.exceptions import MemoryError


class Memory:
    def __init__(self):
        self.data = bytearray(MEMORY_SIZE)
        self.last_access = None

    def _check(self, address, size):
        if size not in (1, 2, 4):
            raise MemoryError(f"Invalid access size: {size}")
        if address % size:
            raise MemoryError(f"Unaligned {size}-byte access at {address:#x}")
        if address < MEMORY_BASE or address + size > MEMORY_BASE + MEMORY_SIZE:
            raise MemoryError(f"Memory out of bounds at {address:#x}")

    def read(self, address, size, signed=True, track=True):
        self._check(address, size)
        offset = address - MEMORY_BASE
        value = int.from_bytes(self.data[offset:offset + size], "little", signed=signed)
        if track:
            self.last_access = ("read", address, size, value)
        return value

    def write(self, address, value, size, track=True):
        self._check(address, size)
        offset = address - MEMORY_BASE
        value &= (1 << (size * 8)) - 1
        self.data[offset:offset + size] = value.to_bytes(size, "little")
        if track:
            self.last_access = ("write", address, size, value)

    def read_word(self, address):
        return self.read(address, 4, track=False)

    def write_word(self, address, value):
        self.write(address, value, 4, track=False)
