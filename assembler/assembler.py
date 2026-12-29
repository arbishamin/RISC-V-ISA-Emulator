"""Two-pass assembler for the supported RV32I instruction subset."""
from assembler.parser import Parser
from assembler.encoder import Encoder
from config import PC_START, PC_INCREMENT, OPCODES, MEMORY_SIZE
from utils.exceptions import AssemblyError


class Assembler:
    def __init__(self):
        self.parser = Parser()
        self.encoder = Encoder()
        self.source_lines = []

    def assemble(self, assembly_text):
        self.source_lines = []
        parsed = self.parser.parse(assembly_text)
        if len(parsed) * PC_INCREMENT > MEMORY_SIZE:
            raise AssemblyError("Program exceeds available memory")
        codes = []
        for mnemonic, args, line, original in parsed:
            kind = OPCODES[mnemonic]["type"]
            args = list(args)
            if kind in ("B", "J") and isinstance(args[-1], str):
                label = args[-1]
                if label not in self.parser.labels:
                    raise AssemblyError(f"Line {line}: Undefined label '{label}'")
                args[-1] = (self.parser.labels[label] - len(codes)) * PC_INCREMENT
            if kind in ("I", "S", "B", "J"):
                imm = args[-1]
                bits = {"I": 12, "S": 12, "B": 13, "J": 21}[kind]
                if not -(1 << (bits - 1)) <= imm < (1 << (bits - 1)):
                    raise AssemblyError(f"Line {line}: Immediate outside signed {bits}-bit range")
                if kind in ("B", "J") and imm % 4:
                    raise AssemblyError(f"Line {line}: Target must be 4-byte aligned")
            try:
                operands = [args[1], args[0], args[2]] if kind == "S" else args
                codes.append(self.encoder.encode(mnemonic, *operands))
            except Exception as exc:
                raise AssemblyError(f"Line {line}: {exc}") from exc
        self.source_lines = [item[2] for item in parsed]
        return codes

    def assemble_file(self, input_path, output_path):
        with open(input_path, encoding="utf-8") as source:
            codes = self.assemble(source.read())
        with open(output_path, "w", encoding="utf-8") as output:
            output.writelines(f"{code:08X}\n" for code in codes)
        return codes
