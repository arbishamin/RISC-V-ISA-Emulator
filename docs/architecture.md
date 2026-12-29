# Architecture

```text
Assembly source -> Parser / labels -> Encoder -> Program memory
                                                    |
                                                    v
                  PC -> Fetch -> Control unit / Decoder
                                  |             |
                                  v             v
                             Register file <--> ALU
                                  |             |
                                  +--> Data memory
                                  |
                             Write back / next PC
```

The processor fetches a word at the PC, decodes its fields, executes the operation and commits any register write. Loads and stores use the ALU to calculate a data address. Branches and jumps can replace the sequential next PC. Register x0 remains zero.

The dashboard reports the last committed instruction's stage information. The stages are explanatory views of a sequential simulator. They are not simultaneous pipeline stages. Counts represent executed instructions and actual data accesses. Hardware cycle counts and CPI are outside the model.

Memory is shared, little-endian and 4096 bytes long. Byte, halfword and word accesses require alignment to their size. Invalid accesses and misaligned instruction targets produce errors.
