"""Control Unit: Decodes 32-bit machine code into readable parts."""

from cpu.instruction_set import get_instruction_by_opcode
from utils.exceptions import DecodingError

class ControlUnit:
    def decode(self, machine_code):
        """Takes a 32-bit integer, returns a dictionary of decoded parts."""
        # 1. Extract common fields
        opcode = machine_code & 0x7F
        rd = (machine_code >> 7) & 0x1F
        funct3 = (machine_code >> 12) & 0x7
        
        # Determine funct7 for R-type
        funct7 = (machine_code >> 25) & 0x7F
        
        # 2. Figure out which instruction it is
        mnemonic, itype = get_instruction_by_opcode(opcode, funct3, funct7)
        
        if not mnemonic:
            raise DecodingError(f"Unknown opcode/instruction: {machine_code:08X}")

        decoded = {
            "mnemonic": mnemonic,
            "type": itype,
            "rd": rd,
            "machine_code": machine_code
        }

        # 3. Extract operands based on instruction type
        if itype == "R":
            decoded["rs1"] = (machine_code >> 15) & 0x1F
            decoded["rs2"] = (machine_code >> 20) & 0x1F
            
        elif itype == "I":
            decoded["rs1"] = (machine_code >> 15) & 0x1F
            imm = (machine_code >> 20) & 0xFFF # 12 bits
            # Sign extension for negative numbers
            if imm & 0x800:
                imm -= 0x1000
            decoded["imm"] = imm
            
        elif itype == "S":
            decoded["rs1"] = (machine_code >> 15) & 0x1F
            decoded["rs2"] = (machine_code >> 20) & 0x1F
            imm_11_5 = (machine_code >> 25) & 0x7F
            imm_4_0 = (machine_code >> 7) & 0x1F
            imm = (imm_11_5 << 5) | imm_4_0
            # Sign extension for S-type (12-bit)
            if imm & 0x800:
                imm -= 0x1000
            decoded["imm"] = imm
            
        elif itype == "B":
            decoded["rs1"] = (machine_code >> 15) & 0x1F
            decoded["rs2"] = (machine_code >> 20) & 0x1F
            imm_12 = (machine_code >> 31) & 0x1
            imm_11 = (machine_code >> 7) & 0x1
            imm_10_5 = (machine_code >> 25) & 0x3F
            imm_4_1 = (machine_code >> 8) & 0xF
            imm = (imm_12 << 12) | (imm_11 << 11) | (imm_10_5 << 5) | (imm_4_1 << 1)
            # Sign extension for B-type (13-bit)
            if imm & 0x1000:
                imm -= 0x2000
            decoded["imm"] = imm
            
        elif itype == "J":
            imm_20 = (machine_code >> 31) & 0x1
            imm_19_12 = (machine_code >> 12) & 0xFF
            imm_11 = (machine_code >> 20) & 0x1
            imm_10_1 = (machine_code >> 21) & 0x3FF
            imm = (imm_20 << 20) | (imm_19_12 << 12) | (imm_11 << 11) | (imm_10_1 << 1)
            # Sign extension for J-type (21-bit)
            if imm & 0x100000:
                imm -= 0x200000
            decoded["imm"] = imm

        return decoded