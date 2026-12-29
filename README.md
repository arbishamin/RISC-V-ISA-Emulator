# Windows quick launch

Double-click **Run Dashboard.cmd** in this project folder. Keep **python-runtime-312.zip** beside it. The first launch extracts a local Python 3.12 and Tkinter runtime under LocalAppData. No global Python installation or PATH change is required. This bundle is for 64-bit Windows.

From the VS Code PowerShell terminal in this folder run

`powershell
& '.\Run Dashboard.cmd'
``r

# RV32 Architecture Lab

A desktop teaching simulator built around the existing Python RISC-V emulator and assembler. It executes a documented subset of RV32I sequentially and exposes each committed instruction's execution details.

## Run

Install Python 3.10 or later with Tcl/Tk support. No third-party packages are required. From this folder run

```text
python main.py
```

On Windows, `py main.py` works with the Python launcher.

## Dashboard

- Load an example or open and edit assembly source. Assemble before running.
- Step with F10, run with F5, pause with Escape, or reset the loaded program.
- Double-click a machine-code row to toggle a breakpoint. Run again to continue.
- Select a machine-code row to inspect its 32-bit binary representation. Export assembled words as hexadecimal or binary text.
- Inspect the last committed instruction's fetch, decode, execute and write-back information.
- Switch between registers, memory and the instruction trace. The memory view shows the most recent data access within the displayed word.
- The speed control changes the rate of execution. Statistics count committed instructions, data loads, stores and control transfers.

## Supported instructions

| Group | Instructions |
| --- | --- |
| Register ALU | ADD, SUB, AND, OR, XOR, SLT, SLTU, SLL, SRL, SRA |
| Immediate ALU | ADDI, ANDI, ORI, XORI, SLTI |
| Loads | LB, LH, LW |
| Stores | SB, SH, SW |
| Branches | BEQ, BNE, BLT, BGE, BLTU, BGEU |
| Jumps | JAL, JALR |

Registers use `x0` through `x31`. x0 is hardwired to zero. Comments start with `#`. Labels and PC-relative byte offsets are supported for branches and JAL. Use memory operands such as `LW x1, 4(x10)` and `JALR x1, 0(x2)`. Immediates accept decimal and hexadecimal values.

Memory is 4 KiB, little-endian, shared by instructions and data. LB and LH sign-extend. Halfword and word accesses require natural alignment. Instruction targets must be four-byte aligned. A zero word is a simulator halt marker. Put data away from the program, for example at `0x200`.

This is a sequential teaching model. The four displayed stages describe a committed instruction and do not represent a hardware pipeline. The simulator does not model cache timing, hardware cycles, CPI, interrupts, system calls, compressed instructions or pseudoinstructions.

## CLI and tests

```text
python main.py run examples/factorial.asm
python main.py step examples/loops.asm
python main.py assemble examples/memory.asm --output memory.hex
python -m unittest discover -s tests -t . -v
```

## Demonstration

1. Load `arithmetic`, assemble and step three times. x3 becomes 30.
2. Load `memory`, assemble and run. x2 and the word at 0x200 become 100.
3. Load `loops`, set a breakpoint on the loop body, and run. Continue to observe the repeated PC in the trace.
4. Load `factorial` and run. x2 becomes 120.

## Structure

- `assembler/` parses source, resolves labels, encodes and disassembles words.
- `cpu/` implements the register file, ALU, memory, decoder and processor.
- `interface/` contains the dashboard and CLI.
- `examples/` contains runnable demonstrations.
- `tests/` verifies encodings, execution, memory and error cases.
- `docs/` contains the architecture, instruction formats and project notes.

## Learn CPU

Open **Run Dashboard.cmd** and select the **Learn CPU** tab. Explore the clickable architecture diagram, replay a committed step, inspect instruction bits, and practice with lessons and viva questions.

See [Learn CPU guide](docs/learning_guide.md).
