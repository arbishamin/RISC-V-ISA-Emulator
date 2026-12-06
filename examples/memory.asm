# Memory Test: Store value 100 in memory, then load it back
ADDI x1, x0, 100   # x1 = 100
SW   x1, 0(x0)     # Memory[0] = 100
LW   x2, 0(x0)     # x2 = Memory[0]