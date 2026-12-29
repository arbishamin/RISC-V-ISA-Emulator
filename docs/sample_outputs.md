# Example results

| Program | Expected result |
| --- | --- |
| arithmetic.asm | x3 = 30 |
| conditions.asm | x3 = 42 |
| loops.asm | x1 = 0, x2 = 3 |
| factorial.asm | x2 = 120 |
| memory.asm | x2 = 100, memory word at 0x200 = 100 |

To reproduce a result, assemble the example in the workbench and select Run, or use `python main.py run examples/factorial.asm`.
