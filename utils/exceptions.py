"""Custom exceptions for the emulator."""

class EmulatorError(Exception):
    """Base class for all emulator errors."""
    pass

class RegisterError(EmulatorError):
    """Raised on invalid register access."""
    pass

class ALUError(EmulatorError):
    """Raised on invalid ALU operation."""
    pass

class AssemblyError(EmulatorError):
    """Raised on invalid assembly code."""
    pass

class MemoryError(EmulatorError):
    """Raised on invalid memory access."""
    pass

class EncodingError(EmulatorError):
    """Raised when an instruction cannot be encoded to machine code."""
    pass

class DecodingError(EmulatorError):
    """Raised when machine code cannot be decoded."""
    pass