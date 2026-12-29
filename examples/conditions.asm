# Branch when the values match. Expected x3 = 42.
ADDI x1, x0, 7
ADDI x2, x0, 7
BEQ x1, x2, equal
ADDI x3, x0, -1
equal:
ADDI x3, x0, 42
