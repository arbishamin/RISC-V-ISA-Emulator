# Compute 5! in x2. Expected result: 120.
ADDI x1, x0, 5
ADDI x2, x0, 1
# Multiplication by repeated addition
outer:
ADDI x3, x0, 0
ADDI x4, x1, 0
inner:
ADD x3, x3, x2
ADDI x4, x4, -1
BNE x4, x0, inner
ADDI x2, x3, 0
ADDI x1, x1, -1
 BNE x1, x0, outer
