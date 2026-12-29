"""Sequential RV32I-subset processor with observable instruction stages."""
from collections import Counter
from config import PC_START, PC_INCREMENT
from cpu.registers import RegisterFile
from cpu.alu import ALU
from cpu.memory import Memory
from cpu.control_unit import ControlUnit
from utils.exceptions import EmulatorError

REGISTER_ALU = {"ADD", "SUB", "AND", "OR", "XOR", "SLT", "SLTU", "SLL", "SRL", "SRA"}
IMMEDIATE_ALU = {"ADDI": "ADD", "ANDI": "AND", "ORI": "OR", "XORI": "XOR", "SLTI": "SLT"}
LOADS = {"LB": 1, "LH": 2, "LW": 4}
STORES = {"SB": 1, "SH": 2, "SW": 4}
BRANCHES = {"BEQ", "BNE", "BLT", "BGE", "BLTU", "BGEU"}


class Processor:
    def __init__(self):
        self.registers = RegisterFile()
        self.alu = ALU()
        self.memory = Memory()
        self.control_unit = ControlUnit()
        self.pc = PC_START
        self.running = False
        self.last_cycle = None
        self.counts = Counter()
        self.instructions = 0
        self.reads = 0
        self.writes = 0
        self.taken_branches = 0

    def load_program(self, machine_code_list):
        for i, code in enumerate(machine_code_list):
            self.memory.write_word(PC_START + i * PC_INCREMENT, code)

    def step(self):
        """Execute one instruction and publish its committed stage details."""
        pc = self.pc
        word = self.memory.read_word(pc) & 0xffffffff
        if word == 0:
            self.running = False
            return "End of program"
        try:
            d = self.control_unit.decode(word)
        except Exception as exc:
            raise EmulatorError(f"Decode at PC {pc:#x}: {exc}") from exc
        op = d["mnemonic"]
        read = self.registers.read
        next_pc = (pc + PC_INCREMENT) & 0xffffffff
        cycle = {"pc": pc, "word": word, "decoded": d, "alu": None,
                 "memory": None, "writeback": None, "branch_taken": False}
        rd = value = None
        if op in REGISTER_ALU or op in IMMEDIATE_ALU:
            operation = IMMEDIATE_ALU.get(op, op)
            a = read(d["rs1"])
            b = d["imm"] if op in IMMEDIATE_ALU else read(d["rs2"])
            value = self.alu.execute(operation, a, b)
            rd = d["rd"]
            cycle["alu"] = (operation, a, b, value)
        elif op in LOADS or op in STORES:
            a, b = read(d["rs1"]), d["imm"]
            address = (a + b) & 0xffffffff
            cycle["alu"] = ("ADD", a, b, address)
            if op in LOADS:
                size = LOADS[op]
                value = self.memory.read(address, size)
                rd = d["rd"]
                cycle["memory"] = ("read", address, size, value)
                self.reads += 1
            else:
                size = STORES[op]
                data = read(d["rs2"])
                self.memory.write(address, data, size)
                cycle["memory"] = ("write", address, size, data & ((1 << (size * 8)) - 1))
                self.writes += 1
        elif op in BRANCHES:
            a, b = read(d["rs1"]), read(d["rs2"])
            u, v = a & 0xffffffff, b & 0xffffffff
            taken = {"BEQ": a == b, "BNE": a != b, "BLT": a < b,
                     "BGE": a >= b, "BLTU": u < v, "BGEU": u >= v}[op]
            cycle["alu"] = ("COMPARE", a, b, int(taken))
            if taken:
                next_pc = (pc + d["imm"]) & 0xffffffff
                cycle["branch_taken"] = True
        elif op in ("JAL", "JALR"):
            rd, value = d["rd"], next_pc
            if op == "JAL":
                next_pc = (pc + d["imm"]) & 0xffffffff
            else:
                a, b = read(d["rs1"]), d["imm"]
                next_pc = ((a + b) & 0xffffffff) & ~1
                cycle["alu"] = ("ADD", a, b, next_pc)
            cycle["branch_taken"] = True
        else:
            raise EmulatorError(f"Unimplemented instruction {op}")
        if next_pc % 4:
            raise EmulatorError(f"Instruction target is not 4-byte aligned: {next_pc:#x}")
        if rd is not None:
            self.registers.write(rd, value)
            if rd != 0:
                cycle["writeback"] = (rd, self.registers.read(rd))
        self.pc = next_pc
        cycle["next_pc"] = next_pc
        self.last_cycle = cycle
        self.instructions += 1
        self.counts[op] += 1
        self.taken_branches += int(cycle["branch_taken"])
        return f"Executed {op}"

    def run(self, max_steps=100):
        self.running = True
        steps = 0
        try:
            while self.running and steps < max_steps:
                if self.step() == "End of program":
                    return "finished", steps
                steps += 1
            return "limit", steps
        finally:
            self.running = False
