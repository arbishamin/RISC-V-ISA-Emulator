# Store and reload a word in the data area at address 0x200.
ADDI x10, x0, 512
ADDI x1, x0, 100
SW   x1, 0(x10)
LW   x2, 0(x10)
