"""Assembler: Orchestrates parsing and encoding to create machine code."""

from assembler.parser import Parser
from assembler.encoder import Encoder
from config import PC_START, PC_INCREMENT, OPCODES
from utils.exceptions import AssemblyError

class Assembler:
    def __init__(self):
        self.parser = Parser()
        self.encoder = Encoder()

    def assemble(self, assembly_text):
        parsed_instructions = self.parser.parse(assembly_text)
        labels = self.parser.labels
        machine_code = []
        
        for mnemonic, args, line_num, original_line in parsed_instructions:
            current_pc = PC_START + (len(machine_code) * PC_INCREMENT)
            
            # 1. Resolve Labels
            if mnemonic in ["BEQ", "BNE", "JAL"]:
                label_idx = -1
                if isinstance(args[label_idx], str):
                    label_name = args[label_idx]
                    if label_name not in labels:
                        raise AssemblyError(f"Line {line_num}: Undefined label '{label_name}'")
                    target_pc = PC_START + (labels[label_name] * PC_INCREMENT)
                    offset = target_pc - current_pc
                    args[label_idx] = offset
            
            # 2. Instruction Encoding
            itype = OPCODES[mnemonic]["type"]
            
            try:
                if itype == "R":
                    code = self.encoder.encode(mnemonic, args[0], args[1], args[2])
                elif itype == "I":
                    code = self.encoder.encode(mnemonic, args[0], args[1], args[2])
                elif itype == "S":
                    code = self.encoder.encode(mnemonic, args[1], args[0], args[2]) 
                elif itype == "B":
                    code = self.encoder.encode(mnemonic, args[0], args[1], args[2])
                elif itype == "J":
                    code = self.encoder.encode(mnemonic, args[0], args[1])
                    
                machine_code.append(code)
            except Exception as e:
                raise AssemblyError(f"Line {line_num}: Encoding failed for '{original_line}'. Error: {str(e)}")
                
        return machine_code

    def assemble_file(self, input_path, output_path):
        with open(input_path, 'r') as f:
            assembly_text = f.read()
        machine_code = self.assemble(assembly_text)
        with open(output_path, 'w') as f:
            for code in machine_code:
                f.write(f"{code:08X}\n")
        return machine_code