"""Encoder: Converts parsed assembly into 32-bit machine code."""

from config import OPCODES
from utils.exceptions import EncodingError

class Encoder:
    @staticmethod
    def encode_r_type(mnemonic, rd, rs1, rs2):
        info = OPCODES[mnemonic]
        instr = (info["funct7"] << 25) | (rs2 << 20) | (rs1 << 15) | (info["funct3"] << 12) | (rd << 7) | info["opcode"]
        return instr & 0xFFFFFFFF

    @staticmethod
    def encode_i_type(mnemonic, rd, rs1, imm):
        info = OPCODES[mnemonic]
        imm = imm & 0xFFF 
        instr = (imm << 20) | (rs1 << 15) | (info["funct3"] << 12) | (rd << 7) | info["opcode"]
        return instr & 0xFFFFFFFF

    @staticmethod
    def encode_s_type(mnemonic, rs1, rs2, imm):
        info = OPCODES[mnemonic]
        imm = imm & 0xFFF
        # FIX: imm[11:5] aur imm[4:0] alag karein
        imm_11_5 = (imm >> 5) & 0x7F
        imm_4_0 = imm & 0x1F
        # FIX: rs1 aur rs2 ki jagah theek ki
        instr = (imm_11_5 << 25) | (rs2 << 20) | (rs1 << 15) | (info["funct3"] << 12) | (imm_4_0 << 7) | info["opcode"]
        return instr & 0xFFFFFFFF

    @staticmethod
    def encode_b_type(mnemonic, rs1, rs2, imm):
        info = OPCODES[mnemonic]
        imm = imm & 0x1FFF
        # RISC-V B-Type immediate bit packing
        imm_12 = (imm >> 12) & 1
        imm_11 = (imm >> 11) & 1
        imm_10_5 = (imm >> 5) & 0x3F
        imm_4_1 = (imm >> 1) & 0xF
        
        # FIX: B-Type mein rd field (7-11 bits) hamesha 0 hoti hai
        instr = (imm_12 << 31) | (imm_10_5 << 25) | (rs2 << 20) | (rs1 << 15) | (info["funct3"] << 12) | (imm_4_1 << 8) | (imm_11 << 7) | info["opcode"]
        return instr & 0xFFFFFFFF

    @staticmethod
    def encode_j_type(mnemonic, rd, imm):
        info = OPCODES[mnemonic]
        imm = imm & 0x1FFFFF
        imm_20 = (imm >> 20) & 1
        imm_19_12 = (imm >> 12) & 0xFF
        imm_11 = (imm >> 11) & 1
        imm_10_1 = (imm >> 1) & 0x3FF
        instr = (imm_20 << 31) | (imm_10_1 << 21) | (imm_11 << 20) | (imm_19_12 << 12) | (rd << 7) | info["opcode"]
        return instr & 0xFFFFFFFF

    def encode(self, mnemonic, *args):
        try:
            info = OPCODES[mnemonic]
        except KeyError:
            raise EncodingError(f"Unsupported instruction: {mnemonic}")

        itype = info["type"]
        if itype == "R": return self.encode_r_type(mnemonic, *args)
        elif itype == "I": return self.encode_i_type(mnemonic, *args)
        elif itype == "S": return self.encode_s_type(mnemonic, *args)
        elif itype == "B": return self.encode_b_type(mnemonic, *args)
        elif itype == "J": return self.encode_j_type(mnemonic, *args)
        else: raise EncodingError(f"Unknown format type {itype} for {mnemonic}")