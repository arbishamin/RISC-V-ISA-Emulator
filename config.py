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

OPCODES.update({
    "SLL":  {"opcode": 0x33, "funct3": 1, "funct7": 0, "type": "R"},
    "SRL":  {"opcode": 0x33, "funct3": 5, "funct7": 0, "type": "R"},
    "SRA":  {"opcode": 0x33, "funct3": 5, "funct7": 32, "type": "R"},
    "SLTU": {"opcode": 0x33, "funct3": 3, "funct7": 0, "type": "R"},
    "SLTI": {"opcode": 0x13, "funct3": 2, "type": "I"},
    "XORI": {"opcode": 0x13, "funct3": 4, "type": "I"},
    "ORI":  {"opcode": 0x13, "funct3": 6, "type": "I"},
    "ANDI": {"opcode": 0x13, "funct3": 7, "type": "I"},
    "LB":   {"opcode": 0x03, "funct3": 0, "type": "I"},
    "LH":   {"opcode": 0x03, "funct3": 1, "type": "I"},
    "SB":   {"opcode": 0x23, "funct3": 0, "type": "S"},
    "SH":   {"opcode": 0x23, "funct3": 1, "type": "S"},
    "BLT":  {"opcode": 0x63, "funct3": 4, "type": "B"},
    "BGE":  {"opcode": 0x63, "funct3": 5, "type": "B"},
    "BLTU": {"opcode": 0x63, "funct3": 6, "type": "B"},
    "BGEU": {"opcode": 0x63, "funct3": 7, "type": "B"},
    "JALR": {"opcode": 0x67, "funct3": 0, "type": "I"},
})
SUPPORTED_INSTRUCTIONS = list(OPCODES)
