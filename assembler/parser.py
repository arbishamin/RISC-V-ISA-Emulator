"""Parser: Reads assembly text and converts it into a list of instructions."""

import re
from utils.exceptions import AssemblyError

class Parser:
    def __init__(self):
        self.labels = {}

    def parse(self, assembly_text):
        instructions = []
        lines = assembly_text.split('\n')
        
        clean_lines = []
        for line_num, line in enumerate(lines, 1):
            line = line.split('#')[0].strip()
            if not line:
                continue
            
            if ':' in line:
                parts = line.split(':', 1)
                label_name = parts[0].strip()
                if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', label_name):
                    raise AssemblyError(f"Line {line_num}: Invalid label name '{label_name}'")
                
                if label_name in self.labels:
                    raise AssemblyError(f"Line {line_num}: Duplicate label '{label_name}'")
                
                self.labels[label_name] = len(clean_lines)
                line = parts[1].strip()
                if not line:
                    continue
            
            clean_lines.append((line, line_num))

        for line, line_num in clean_lines:
            # Memory instructions ke liye regex (e.g., LW x2, 0(x0))
            match = re.search(r'(-?\d+)\(x(\d+)\)', line)
            if match:
                imm = match.group(1)
                reg = match.group(2)
                # Replace "0(x0)" with "x0, 0" taake split aasani se ho
                line = line.replace(match.group(0), f"x{reg}, {imm}")

            parts = line.replace(',', ' ').split()
            if not parts:
                continue
                
            mnemonic = parts[0].upper()
            args = parts[1:]
            
            parsed_args = []
            for arg in args:
                if arg.startswith('x') and arg[1:].isdigit():
                    reg_num = int(arg[1:])
                    if reg_num < 0 or reg_num > 31:
                        raise AssemblyError(f"Line {line_num}: Invalid register {arg}")
                    parsed_args.append(reg_num)
                else:
                    try:
                        parsed_args.append(int(arg))
                    except ValueError:
                        parsed_args.append(arg)
            
            instructions.append((mnemonic, parsed_args, line_num, line))
            
        return instructions