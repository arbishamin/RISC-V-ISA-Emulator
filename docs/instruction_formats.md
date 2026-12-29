# Instruction formats

The supported formats use 32-bit RV32I field layouts.

| Format | Example |
| --- | --- |
| R | `ADD x3, x1, x2` |
| I | `ADDI x1, x0, -10` |
| I load | `LH x1, 2(x10)` |
| S | `SH x1, 2(x10)` |
| B | `BLT x1, x2, loop` |
| J | `JAL x1, target` |
| I jump | `JALR x1, 0(x2)` |

Branch and JAL offsets are signed byte offsets from the current PC. This simulator requires four-byte aligned targets. I and S immediates are signed 12-bit values. LB and LH sign-extend their loaded values. Shift amounts use the low five bits of the second register. JALR clears the low bit of its computed target.
