# Loop Test: Count down from 3 to 0
ADDI x1, x0, 3
ADDI x2, x0, 0
loop:
ADDI x2, x2, 1
ADDI x1, x1, -1
BNE x1, x0, loop