# Learn CPU guide

Open the dashboard using **Run Dashboard.cmd**, then choose **Learn CPU** at the top of the window.

## Explore

Select a block in the diagram to read its role and see values from the most recently executed instruction. The instruction and data memory blocks refer to the same 4 KiB backing memory in this simulator.

On the Dashboard, load an example and assemble it. In Learn CPU, select **Step program** to execute one instruction. The flow highlights the components involved in that committed instruction. **Replay flow** repeats the explanation without executing anything.

The diagram is conceptual. The animation explains a completed sequential step and does not model hardware clock cycles.

## Lessons, bits and viva

- **Lessons** contains seven short topics with practical exercises.
- **Bits** follows the last executed word by default. Select an assembled instruction to inspect its fields, bit positions and values. Select a field for its purpose.
- **Viva** contains short questions and answers about the simulator.

## Quick experiment

1. Load and assemble the arithmetic example on the Dashboard.
2. Open Learn CPU and select the PC block. The initial PC is 0.
3. Step three times. The next PC becomes 4, 8 and 12.
4. Select Write back to inspect the last register write. The last instruction writes 30 to x3.
5. Load the loops example on the Dashboard and observe how a taken branch changes the next PC.

## Tests

Run `python -m unittest discover -s tests -t . -v` with a Python interpreter, or use the bundled runtime from the Windows launcher after its first run. The suite includes independent execution checks for all 29 supported mnemonics, parser and processor checks, and bit-field reconstruction tests.
