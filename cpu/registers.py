"""32-bit Register File (x0 to x31)."""

from config import NUM_REGISTERS, REGISTER_ZERO
from utils.exceptions import RegisterError

class RegisterFile:
    def __init__(self):
        # Create 32 registers, all initialized to 0
        self.regs = [0] * NUM_REGISTERS

    def read(self, index):
        """Read value from a register."""
        if index < 0 or index >= NUM_REGISTERS:
            raise RegisterError(f"Register index {index} out of bounds (0-31).")
        return self.regs[index]

    def write(self, index, value):
        """Write value to a register. (x0 remains 0)"""
        if index < 0 or index >= NUM_REGISTERS:
            raise RegisterError(f"Register index {index} out of bounds (0-31).")
        
        # x0 is hardwired to zero
        if index == REGISTER_ZERO:
            return 
            
        # Keep values within 32-bit signed integer range
        value = value & 0xFFFFFFFF
        if value & 0x80000000:
            value -= 0x100000000
            
        self.regs[index] = value

    def dump(self):
        """Return a dictionary of all registers for display."""
        return {f"x{i}": self.regs[i] for i in range(NUM_REGISTERS)}