"""Processor: The main CPU simulation (Fetch, Decode, Execute)."""

from config import PC_START, PC_INCREMENT
from cpu.registers import RegisterFile
from cpu.alu import ALU
from cpu.memory import Memory
from cpu.control_unit import ControlUnit
from utils.exceptions import EmulatorError

class Processor:
    def __init__(self):
        self.registers = RegisterFile()
        self.alu = ALU()
        self.memory = Memory()
        self.control_unit = ControlUnit()
        self.pc = PC_START
        self.running = False

    def load_program(self, machine_code_list):
        """Loads machine code into memory starting at PC_START."""
        addr = PC_START
        for code in machine_code_list:
            self.memory.write_word(addr, code)
            addr += PC_INCREMENT

    def step(self):
        """Executes ONE cycle: Fetch, Decode, Execute."""
        # 1. FETCH
        instruction = self.memory.read_word(self.pc)
        if instruction == 0:
            self.running = False
            return "End of program"

        # 2. DECODE
        try:
            decoded = self.control_unit.decode(instruction)
        except Exception as e:
            raise EmulatorError(f"Error decoding at PC {self.pc}: {e}")

        mnemonic = decoded["mnemonic"]
        
        # 3. EXECUTE
        next_pc = self.pc + PC_INCREMENT # Default: move to next instruction
        
        if mnemonic == "ADD":
            a = self.registers.read(decoded["rs1"])
            b = self.registers.read(decoded["rs2"])
            res = self.alu.execute("ADD", a, b)
            self.registers.write(decoded["rd"], res)
            
        elif mnemonic == "SUB":
            a = self.registers.read(decoded["rs1"])
            b = self.registers.read(decoded["rs2"])
            res = self.alu.execute("SUB", a, b)
            self.registers.write(decoded["rd"], res)

        elif mnemonic == "ADDI":
            a = self.registers.read(decoded["rs1"])
            imm = decoded["imm"]
            res = self.alu.execute("ADD", a, imm)
            self.registers.write(decoded["rd"], res)
            
        elif mnemonic == "AND":
            a = self.registers.read(decoded["rs1"])
            b = self.registers.read(decoded["rs2"])
            res = self.alu.execute("AND", a, b)
            self.registers.write(decoded["rd"], res)
            
        elif mnemonic == "OR":
            a = self.registers.read(decoded["rs1"])
            b = self.registers.read(decoded["rs2"])
            res = self.alu.execute("OR", a, b)
            self.registers.write(decoded["rd"], res)
            
        elif mnemonic == "XOR":
            a = self.registers.read(decoded["rs1"])
            b = self.registers.read(decoded["rs2"])
            res = self.alu.execute("XOR", a, b)
            self.registers.write(decoded["rd"], res)
            
        elif mnemonic == "SLT":
            a = self.registers.read(decoded["rs1"])
            b = self.registers.read(decoded["rs2"])
            res = self.alu.execute("SLT", a, b)
            self.registers.write(decoded["rd"], res)

        elif mnemonic == "LW":
            # LW rd, offset(rs1) -> Load word from memory
            base_addr = self.registers.read(decoded["rs1"])
            mem_addr = base_addr + decoded["imm"]
            val = self.memory.read_word(mem_addr)
            self.registers.write(decoded["rd"], val)

        elif mnemonic == "SW":
            # SW rs2, offset(rs1) -> Store word to memory
            base_addr = self.registers.read(decoded["rs1"])
            mem_addr = base_addr + decoded["imm"]
            val = self.registers.read(decoded["rs2"])
            self.memory.write_word(mem_addr, val)
            
        elif mnemonic == "JAL":
            # JAL x0, offset => Jump
            imm = decoded["imm"]
            next_pc = self.pc + imm
            # Save return address if rd is not x0
            if decoded["rd"] != 0:
                self.registers.write(decoded["rd"], self.pc + PC_INCREMENT)
                
        elif mnemonic == "BEQ":
            a = self.registers.read(decoded["rs1"])
            b = self.registers.read(decoded["rs2"])
            if a == b:
                next_pc = self.pc + decoded["imm"]
                
        elif mnemonic == "BNE":
            a = self.registers.read(decoded["rs1"])
            b = self.registers.read(decoded["rs2"])
            if a != b:
                next_pc = self.pc + decoded["imm"]

        # 4. UPDATE PC
        self.pc = next_pc
        
        return f"Executed {mnemonic}"

    def run(self, max_steps=100):
        """Runs the CPU until it hits an empty instruction or max_steps."""
        self.running = True
        steps = 0
        while self.running and steps < max_steps:
            status = self.step()
            steps += 1
            if status == "End of program":
                print(f"Program finished in {steps} steps.")
                break