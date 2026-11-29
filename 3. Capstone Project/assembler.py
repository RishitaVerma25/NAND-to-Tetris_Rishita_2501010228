#!/usr/bin/env python3
"""
Hack Computer Assembler (assembler.py)
Translates Hack assembly language (.asm) into 16-bit binary machine code (.hack).

Implemented for:
- Course: Nand to Tetris - I (ETCCNT301)
- Student Roll No: 2501010228 (K = 28)
- Extra Feature (K mod 3 = 1):
  Graceful line-by-line syntax error reporting:
  For any invalid line, prints a clear message with the original line number
  (e.g., 'Line 7: invalid instruction') instead of crashing.
"""

import sys
import os

# =====================================================================
# 1. Lookup Tables for Hack Machine Code
# =====================================================================

# Comp field translations: map assembly computation expressions to 7 bits (a + 6 c-bits)
COMP_TABLE = {
    # When a = 0 (operations on A register and D register)
    "0":   "0101010",
    "1":   "0111111",
    "-1":  "0111010",
    "D":   "0001100",
    "A":   "0110000",
    "!D":  "0001101",
    "!A":  "0110001",
    "-D":  "0001111",
    "-A":  "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    # When a = 1 (operations on Memory inM and D register)
    "M":   "1110000",
    "!M":  "1110001",
    "-M":  "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101",
}

# Dest field translations: 3 bits (d1=A, d2=D, d3=M)
DEST_TABLE = {
    "":    "000",
    "M":   "001",
    "D":   "010",
    "MD":  "011",
    "A":   "100",
    "AM":  "101",
    "AD":  "110",
    "AMD": "111",
}

# Jump field translations: 3 bits (j1: out<0, j2: out=0, j3: out>0)
JUMP_TABLE = {
    "":    "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111",
}

def get_predefined_symbols():
    """Initializes and returns the predefined Hack symbol table."""
    symbols = {
        "SP": 0,
        "LCL": 1,
        "ARG": 2,
        "THIS": 3,
        "THAT": 4,
        "SCREEN": 16384,
        "KBD": 24576,
    }
    # Virtual registers R0 through R15
    for i in range(16):
        symbols[f"R{i}"] = i
    return symbols

# =====================================================================
# 2. Parsing Helpers
# =====================================================================

def strip_comment_and_whitespace(line):
    """
    Strips inline comments (//...) and surrounding whitespace.
    Returns clean code string.
    """
    comment_pos = line.find("//")
    if comment_pos != -1:
        line = line[:comment_pos]
    return line.strip()

def parse_c_instruction(inst_text):
    """
    Parses a C-instruction into (dest, comp, jump).
    Format: [dest=]comp[;jump]
    """
    dest = ""
    jump = ""
    comp = inst_text

    # Check for jump part (;jump)
    if ";" in comp:
        comp, jump = comp.split(";", 1)
        comp = comp.strip()
        jump = jump.strip()

    # Check for dest part (dest=)
    if "=" in comp:
        dest, comp = comp.split("=", 1)
        dest = dest.strip()
        comp = comp.strip()

    return dest, comp, jump

# =====================================================================
# 3. Two-Pass Assembly Process
# =====================================================================

def first_pass(raw_lines):
    """
    Pass 1:
    - Scans every line while tracking the 1-based source line numbers.
    - Strips comments and blank lines.
    - Identifies labels in the format (LABEL).
    - Records (LABEL -> next ROM address) in the symbol table.
    - Returns:
        instructions: list of (orig_line_num, instruction_text)
        symbol_table: populated with predefined symbols and label addresses
        errors: list of error strings if any label is malformed
    """
    symbol_table = get_predefined_symbols()
    instructions = []
    errors = []
    rom_address = 0

    for line_num, raw_line in enumerate(raw_lines, start=1):
        clean = strip_comment_and_whitespace(raw_line)
        if not clean:
            continue  # Skip comments and blank lines

        # Check for label declaration: (LABEL)
        if clean.startswith("(") and clean.endswith(")"):
            label_name = clean[1:-1].strip()
            if not label_name:
                errors.append(f"Line {line_num}: invalid empty label declaration '()'")
            elif label_name in symbol_table:
                # Store label address; duplicate label check can be warned or updated
                symbol_table[label_name] = rom_address
            else:
                symbol_table[label_name] = rom_address
        elif clean.startswith("(") and not clean.endswith(")"):
            errors.append(f"Line {line_num}: invalid instruction - unclosed label '{clean}'")
        else:
            # Regular instruction line (A-instruction or C-instruction)
            instructions.append((line_num, clean))
            rom_address += 1

    return instructions, symbol_table, errors

def second_pass(instructions, symbol_table):
    """
    Pass 2:
    - Translates each instruction into a 16-bit binary string.
    - Translates A-instructions (@value / @symbol).
      - New variables are allocated sequentially starting at RAM address 16.
    - Translates C-instructions (dest=comp;jump).
    - Features Error Handling (K mod 3 = 1):
      Detects invalid syntax and records informative messages with line numbers.
    - Returns:
        binary_code: list of 16-bit binary strings
        errors: list of error strings
    """
    binary_code = []
    errors = []
    next_variable_address = 16

    for line_num, inst in instructions:
        # -------------------------------------------------------------
        # Case A: A-Instruction (@value or @symbol)
        # -------------------------------------------------------------
        if inst.startswith("@"):
            symbol = inst[1:].strip()
            if not symbol:
                errors.append(f"Line {line_num}: invalid instruction - missing symbol after '@'")
                continue

            # Check if symbol is a non-negative decimal constant
            if symbol.isdigit():
                address = int(symbol)
                if address > 32767:
                    errors.append(f"Line {line_num}: invalid instruction - constant @{address} exceeds 15-bit address space")
                    continue
            else:
                # Check for invalid variable/label characters
                if not (symbol[0].isalpha() or symbol[0] in "_.$:"):
                    errors.append(f"Line {line_num}: invalid instruction - illegal symbol name '{symbol}'")
                    continue

                # Look up symbol or allocate new variable starting at RAM 16
                if symbol in symbol_table:
                    address = symbol_table[symbol]
                else:
                    address = next_variable_address
                    symbol_table[symbol] = address
                    next_variable_address += 1

            # Format as 16-bit binary: leading 0 followed by 15-bit binary address
            bin_16 = f"0{address:015b}"
            binary_code.append(bin_16)

        # -------------------------------------------------------------
        # Case B: C-Instruction (dest=comp;jump)
        # -------------------------------------------------------------
        else:
            dest, comp, jump = parse_c_instruction(inst)

            # Validate comp expression
            if comp not in COMP_TABLE:
                errors.append(f"Line {line_num}: invalid instruction - unrecognized computation expression '{comp}'")
                continue

            # Validate dest field
            if dest not in DEST_TABLE:
                errors.append(f"Line {line_num}: invalid instruction - unrecognized destination '{dest}'")
                continue

            # Validate jump field
            if jump not in JUMP_TABLE:
                errors.append(f"Line {line_num}: invalid instruction - unrecognized jump condition '{jump}'")
                continue

            # Assemble 16-bit C-instruction: 111 + comp(7 bits) + dest(3 bits) + jump(3 bits)
            comp_bits = COMP_TABLE[comp]
            dest_bits = DEST_TABLE[dest]
            jump_bits = JUMP_TABLE[jump]
            bin_16 = "111" + comp_bits + dest_bits + jump_bits
            binary_code.append(bin_16)

    return binary_code, errors

# =====================================================================
# 4. Main Assembly Pipeline
# =====================================================================

def assemble_file(input_file_path, output_file_path=None):
    """
    Reads an assembly file, executes Pass 1 and Pass 2,
    handles errors gracefully, and writes the output .hack file.
    """
    if not os.path.exists(input_file_path):
        print(f"Error: Input file '{input_file_path}' not found.", file=sys.stderr)
        return False

    if output_file_path is None:
        base, _ = os.path.splitext(input_file_path)
        output_file_path = base + ".hack"

    with open(input_file_path, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()

    # Pass 1: Parse labels and record ROM addresses
    instructions, symbol_table, pass1_errors = first_pass(raw_lines)

    # Pass 2: Translate instructions and allocate variables
    binary_code, pass2_errors = second_pass(instructions, symbol_table)

    all_errors = pass1_errors + pass2_errors
    if all_errors:
        print(f"\nAssembly failed with {len(all_errors)} error(s) in '{input_file_path}':", file=sys.stderr)
        for err in all_errors:
            print(f"  {err}", file=sys.stderr)
        return False

    # Write translated 16-bit binary lines to output file
    with open(output_file_path, "w", encoding="utf-8") as f:
        for bin_line in binary_code:
            f.write(bin_line + "\n")

    return True

def main():
    if len(sys.argv) < 2:
        print("Usage: python assembler.py <input.asm> [output.hack]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None

    success = assemble_file(input_path, output_path)
    if success:
        out_name = output_path if output_path else os.path.splitext(input_path)[0] + ".hack"
        print(f"Assembly successful: '{input_path}' -> '{out_name}'")
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
