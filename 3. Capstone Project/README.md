# Nand to Tetris Capstone Project: Make the Computer Draw a Box

**Course**: Nand to Tetris – I (ETCCNT301)  
**Institution**: School of Engineering & Technology, K.R. Mangalam University  
**Student**: Rishita  
**Roll Number**: 2501010228  
**Personal Parameter ($K$)**: 28  

---

## 1. Project Overview

This capstone project integrates the full hardware and software stack of the Hack computer architecture built across the Nand to Tetris curriculum:
1. **Part A – Build the Hack Computer (Hardware)**: Implementation and verification of `CPU.hdl`, `Memory.hdl`, and `Computer.hdl`.
2. **Part B – Python Assembler (Software)**: A clean two-pass assembler (`assembler.py`) translating Hack assembly language (`.asm`) into 16-bit binary machine code (`.hack`), matching the official assembler bit-for-bit, with custom error reporting for $K \bmod 3 = 1$.
3. **Part C – Make the Computer Draw a Box (Application)**: A personalized Hack assembly program (`Box.asm`) that displays a black rectangular box on the screen while any keyboard key is held, and clears it immediately upon key release.

---

## 2. Personalized Parameters ($K = 28$)

Based on roll number `2501010228`, the last two digits give **$K = 28$**:
- **Part B Extra Feature ($K \bmod 3 = 1$)**: Line-by-line syntax error reporting. For any invalid assembly line, prints a clear message with the exact source line number (e.g. `Line 7: invalid instruction`) instead of crashing.
- **Part C Box Starting Row**: Row $K = \mathbf{28}$.
- **Part C Box Height**: $\mathbf{20}$ rows (rows 28 to 47 inclusive).
- **Part C Box Width**:
  $$\text{Width} = 16 \times ((K \bmod 4) + 1) = 16 \times ((28 \bmod 4) + 1) = 16 \times 1 = \mathbf{16\text{ pixels}}$$
  Because each screen word stores 16 horizontal pixels, the box occupies **exactly 1 word per row** aligned to the left edge.
- **Part C Base Address**:
  $$\text{SCREEN} + 32 \times K = 16384 + 32 \times 28 = 16384 + 896 = \mathbf{17280}$$

---

## 3. Project Structure

```
capstone/
├── asm/                               # Assembly benchmark sources & references
│   ├── Add.asm / Add.hack
│   ├── Max.asm / Max.hack
│   ├── Pong.asm / Pong.hack
│   ├── Rect.asm / Rect.hack
│   └── symbols.txt                    # Predefined symbol map
├── cmp/                               # Official reference comparison outputs
│   ├── CPU.cmp
│   ├── ComputerAdd.cmp
│   ├── ComputerMax.cmp
│   ├── ComputerRect.cmp
│   └── Memory.cmp
├── hack/                              # Assembled binary outputs
│   ├── Add.hack
│   ├── Max.hack
│   └── Rect.hack
├── hdl/                               # Hardware description files
│   ├── CPU.hdl
│   ├── Computer.hdl
│   └── Memory.hdl
├── tests/                             # Assembler verification test suite
│   └── test_assembler.py
├── tst/                               # Hardware simulation test scripts
│   ├── CPU.tst
│   ├── ComputerAdd.tst
│   ├── ComputerMax.tst
│   ├── ComputerRect.tst
│   └── Memory.tst
├── Box.asm                            # Application assembly program
├── Box.hack                           # Assembled machine code
├── README.md                          # Project documentation
├── REPORT.md                          # Academic project submission report
└── assembler.py                       # Two-pass Python assembler
```

---

## 4. How to Run

### 1. Assembler:
```bash
# Assemble any .asm file to .hack:
python assembler.py Box.asm Box.hack

# Run assembler test suite:
python tests/test_assembler.py
```

### 2. Hardware Simulation:
Load any chip from `hdl/` and its corresponding script from `tst/` in the official Nand to Tetris Hardware Simulator (or Web IDE):
- `hdl/CPU.hdl` with `tst/CPU.tst`
- `hdl/Memory.hdl` with `tst/Memory.tst`
- `hdl/Computer.hdl` with `tst/ComputerAdd.tst`

### 3. Box Application Simulation:
Load `Box.hack` in the official Nand to Tetris CPU Emulator (or Web IDE), click Run, and press any key to display the box at Row 28!

---

## 5. Verification Summary

| Component | Test Script / Benchmark | Result | Verified Metric |
| :--- | :--- | :--- | :--- |
| **CPU.hdl** | `CPU.tst` | **PASS** | 97 clock cycles evaluated, register states verified |
| **Memory.hdl** | `Memory.tst` | **PASS** | 68 memory addresses verified across RAM, Screen, Keyboard |
| **Computer.hdl** | `ComputerAdd.tst` | **PASS** | `Add.hack` executed correctly |
| **Computer.hdl** | `ComputerMax.tst` | **PASS** | `Max.hack` branching and jumps verified |
| **Computer.hdl** | `ComputerRect.tst` | **PASS** | `Rect.hack` screen drawing loop verified |
| **assembler.py** | `Add.asm`, `Max.asm`, `Rect.asm`, `Pong.asm` | **PASS** | 100% bit-for-bit exact match with official assembler |
| **assembler.py** | $K \bmod 3 = 1$ Error Handling | **PASS** | Accurate line-number error reporting without crashing |
| **Box.asm** | `BoxTest.tst` | **PASS** | 20 rows black on key press, clear on key release |
