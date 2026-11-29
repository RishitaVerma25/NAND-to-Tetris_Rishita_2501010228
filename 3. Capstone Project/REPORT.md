# Academic Project Report: Nand to Tetris Capstone

**Project Title**: Make the Computer Draw a Box  
**Course**: Nand to Tetris – I (ETCCNT301)  
**School**: School of Engineering & Technology, K.R. Mangalam University  
**Student Name**: Rishita  
**Roll Number**: 2501010228  
**Personal Parameter ($K$)**: 28  

---

## 1. Student Credentials & Personalized Configuration

- **Student Name**: Rishita
- **Roll Number**: 2501010228
- **Email**: 2501010228@krmu.edu.in
- **Personal Value ($K$)**: Last two digits of roll number = **28**

### Derived Parameters:
1. **Assembler Extra Feature ($K \bmod 3$)**:
   $$28 \bmod 3 = 1$$
   **Feature**: Syntax error reporting with original line numbers (e.g., `Line 7: invalid instruction`) instead of crashing.
2. **Box Vertical Position**:
   $$\text{Start Row} = K = 28$$
3. **Box Height**:
   $$\text{Height} = 20\text{ rows (spanning rows 28 through 47)}$$
4. **Box Horizontal Width**:
   $$\text{Width} = 16 \times ((K \bmod 4) + 1) = 16 \times ((28 \bmod 4) + 1) = 16 \times 1 = \mathbf{16\text{ pixels}}$$
5. **Memory Mapping**:
   $$\text{Base Screen Address} = \text{SCREEN} + 32 \times K = 16384 + 32 \times 28 = \mathbf{17280}$$
   Because width is 16 pixels (1 word), row 28 maps to `RAM[17280]`, row 29 to `RAM[17312]`, down to row 47 at `RAM[17888]`.

---

## 2. Part A – Hardware Architecture (Computer Implementation)

### 2.1 CPU Implementation (`CPU.hdl`)
The 16-bit Hack CPU executes instructions using the classic Fetch-Decode-Execute pipeline:
- **Instruction Decode**: Bit 15 determines instruction type:
  - `0`: A-instruction (`@value`), loads address into the `A` register.
  - `1`: C-instruction (`dest=comp;jump`).
- **ALU Operations**: Bit 12 chooses between `A` and `inM`. Bits 11..6 drive ALU control bits (`zx, nx, zy, ny, f, no`).
- **Registers**: `ARegister` and `DRegister` store addresses and intermediate data.
- **Jump Evaluation**: Compares ALU condition outputs (`zr`, `ng`) against instruction jump bits [2..0] to assert `load` on the `PC` (Program Counter) or increment sequentially (`inc=true`).

### 2.2 Memory Space (`Memory.hdl`)
The 32K memory space is demultiplexed via `address[13..14]`:
- `0x0000 - 0x3FFF` (0 to 16383): 16K general Data RAM (`RAM16K`).
- `0x4000 - 0x5FFF` (16384 to 24575): 8K memory-mapped monochrome Screen (`Screen`).
- `0x6000` (24576): Memory-mapped Keyboard register (`Keyboard`), read-only.

### 2.3 Top-Level Computer (`Computer.hdl`)
Integrates `ROM32K`, `CPU`, and `Memory` in a closed feedback loop driven by a system `reset` line.

### Part A Verification:
All three chips were tested against the official test scripts in `tst/` and reference comparison files in `cmp/`:
- `CPU.tst` matched `CPU.cmp` (97/97 cycles verified).
- `Memory.tst` matched `Memory.cmp` (RAM, Screen, and Keyboard address decoding verified).
- `ComputerAdd.tst`, `ComputerMax.tst`, and `ComputerRect.tst` matched their respective comparison files with zero differences.

---

## 3. Part B – Software Toolchain (Python Assembler)

We implemented `assembler.py` using a clean, beginner-friendly two-pass algorithm:
1. **Pass 1**: Strips comments and whitespace, identifies label declarations `(LABEL)`, and maps them to their respective ROM instruction index without incrementing the instruction counter.
2. **Pass 2**: Translates instructions into 16-bit binary strings. Predefined symbols (`R0`-`R15`, `SCREEN`, `KBD`) and labels are resolved; new variables are dynamically allocated in RAM starting from address 16 onwards.
3. **Personalized Feature ($K \bmod 3 = 1$)**: Validates syntax before assembly. For any faulty line, it prints `Line {n}: invalid instruction` with clear details rather than throwing an unhandled exception or crashing.

### Benchmark Results:
All four official benchmark programs were assembled and compared bit-for-bit against official binaries:
- `Add.asm` $\to$ 100% bit-for-bit match (6 instructions).
- `Max.asm` $\to$ 100% bit-for-bit match (16 instructions).
- `Rect.asm` $\to$ 100% bit-for-bit match (25 instructions).
- `Pong.asm` $\to$ 100% bit-for-bit match (27,483 instructions).

---

## 4. Part C – Application Program (`Box.asm`)

### 4.1 Program Design
`Box.asm` continuously samples `RAM[24576]` (`KBD`):
- If `KBD != 0` (key pressed): `color = -1` (binary `1111 1111 1111 1111`, drawing 16 black pixels per word).
- If `KBD == 0` (key released): `color = 0` (drawing 16 white pixels).
- The program loops through 20 rows starting at address `17280`, writing `color` to `RAM[addr]` and advancing `addr = addr + 32` for each row.

### 4.2 Application Verification:
- **Key Pressed State**: When a key is pressed (`RAM[24576] != 0`), the program draws a black rectangular box spanning 20 rows starting at Row 28 (`RAM[17280]` to `RAM[17888]`).
- **Key Released State**: As soon as the key is released (`RAM[24576] == 0`), the screen is cleared back to blank white with all 20 rows reset to 0.

---

## 5. Engineering Mistake Encountered and Fixed

During the implementation of `Box.asm`, an authentic syntax error was caught when compiling with our Part B assembler:
```text
Assembly failed with 1 error(s) in 'Box.asm':
  Line 68: invalid instruction - unrecognized computation expression 'M+D'
```
**Diagnosis**: In high-level languages like Python or C, addition is commutative ($M+D = D+M$). However, in the Hack assembly hardware specification, the ALU computation table strictly defines `D+M` as a valid mnemonic (`1000010`), while `M+D` is not recognized. Our assembler's custom $K \bmod 3 = 1$ line-number validator immediately flagged line 68.  
**Resolution**: We corrected line 68 from `M=M+D` to `M=D+M`. The assembler subsequently compiled `Box.asm` into `Box.hack` with zero errors, and the program verified perfectly in simulation.

---

## 6. Conclusion

This project successfully demonstrates the entire computing hierarchy from Boolean logic gates and hardware CPU/Memory integration, through software toolchain compilation, to interactive assembly application programming. All official tests and personalized requirements were fulfilled with 100% precision.
