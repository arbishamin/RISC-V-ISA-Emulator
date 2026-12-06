"""Central configuration for our educational CPU."""

# CPU Configuration
NUM_REGISTERS = 32
WORD_SIZE = 4
INSTRUCTION_BITS = 32

# Memory Configuration
MEMORY_SIZE = 4096
MEMORY_BASE = 0

# Program Counter
PC_START = 0
PC_INCREMENT = 4

# Supported Instructions
SUPPORTED_INSTRUCTIONS = [
    "ADD", "SUB", "ADDI",
    "AND", "OR", "XOR",
    "LW", "SW",
    "BEQ", "BNE",
    "JAL", "SLT"
]

# Architecture
ARCHITECTURE = "RV32I-Inspired"
REGISTER_ZERO = 0

# Instruction Formats (RISC-V RV32I inspired opcodes)
OPCODES = {
    "ADD":  {"opcode": 0b0110011, "funct3": 0b000, "funct7": 0b0000000, "type": "R"},
    "SUB":  {"opcode": 0b0110011, "funct3": 0b000, "funct7": 0b0100000, "type": "R"},
    "SLT":  {"opcode": 0b0110011, "funct3": 0b010, "funct7": 0b0000000, "type": "R"},
    "AND":  {"opcode": 0b0110011, "funct3": 0b111, "funct7": 0b0000000, "type": "R"},
    "OR":   {"opcode": 0b0110011, "funct3": 0b110, "funct7": 0b0000000, "type": "R"},
    "XOR":  {"opcode": 0b0110011, "funct3": 0b100, "funct7": 0b0000000, "type": "R"},
    
    "ADDI": {"opcode": 0b0010011, "funct3": 0b000, "type": "I"},
    
    "LW":   {"opcode": 0b0000011, "funct3": 0b010, "type": "I"},
    "SW":   {"opcode": 0b0100011, "funct3": 0b010, "type": "S"},
    
    "BEQ":  {"opcode": 0b1100011, "funct3": 0b000, "type": "B"},
    "BNE":  {"opcode": 0b1100011, "funct3": 0b001, "type": "B"},
    
    "JAL":  {"opcode": 0b1101111, "type": "J"},
}