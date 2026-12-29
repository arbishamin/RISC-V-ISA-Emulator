# RV32 Architecture Lab — Project Report

## Objective

Build an educational assembler and sequential CPU simulator that makes instruction execution visible through a desktop dashboard.

## Design

The assembler parses labels and operands, validates immediates and encodes supported RV32I instructions. The processor decodes each word, reads registers, performs ALU or memory operations and updates the PC and destination register. The dashboard presents the committed instruction, control fields, register values, memory, trace and execution statistics.

## Validation

The automated suite covers known instruction encodings, arithmetic, signed and unsigned comparisons, shifts, branches, jumps, byte and halfword sign extension, memory alignment, bounds and assembler errors. Run `python -m unittest discover -s tests -t . -v` to reproduce the checks.

## Demonstration

Assemble and run the arithmetic example to obtain x3 = 30. Use the memory example to observe x2 = 100 and the word at 0x200. Set a breakpoint in the loop example and inspect repeated PCs in the trace. The factorial example produces x2 = 120.

## Limitations

This model implements a subset of RV32I. Memory is shared between code and data. A zero word halts execution. The simulator does not implement operating-system services, interrupts, compressed instructions, caches or a hardware pipeline. Statistics describe committed instructions and data accesses.
