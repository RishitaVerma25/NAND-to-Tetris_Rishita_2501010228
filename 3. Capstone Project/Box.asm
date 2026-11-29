// This file is part of Nand to Tetris Capstone Project
// File name: capstone/part-c-box/Box.asm
// Student: Rishita (Roll No: 2501010228, Personal K = 28)
//
// Requirements:
// - When any keyboard key is pressed: display a black box on screen.
// - When key is released: clear the box (display white).
// - Box start row: K = 28
// - Box height: 20 rows (rows 28 to 47 inclusive)
// - Box width: 16 * ((K mod 4) + 1) = 16 * ((28 mod 4) + 1) = 16 pixels
//   Positioned from left edge (exactly 1 word wide per row).
// - Starting screen address: SCREEN + 32 * K = 16384 + 32 * 28 = 17280.

(LOOP)
    // ---------------------------------------------------------
    // 1. Read Keyboard input at memory address KBD (24576)
    // ---------------------------------------------------------
    @KBD
    D=M
    @KEY_PRESSED
    D;JNE              // If KBD != 0 (key is pressed), jump to KEY_PRESSED

    // If KBD == 0 (no key pressed), set fill color to 0 (white / clear)
    @color
    M=0
    @DRAW
    0;JMP

(KEY_PRESSED)
    // Key is pressed, set fill color to -1 (black, all 16 bits set to 1)
    @color
    M=-1

(DRAW)
    // ---------------------------------------------------------
    // 2. Initialize starting address and row counter
    // ---------------------------------------------------------
    // Starting row address for row 28 = 16384 + 32 * 28 = 17280
    @17280
    D=A
    @addr
    M=D

    // Total rows to draw = 20
    @20
    D=A
    @rows
    M=D

(ROW_LOOP)
    // Check if all 20 rows have been processed
    @rows
    D=M
    @LOOP
    D;JEQ              // If rows == 0, return to main keyboard listener loop

    // Write color (black or white) to current screen word
    @color
    D=M
    @addr
    A=M
    M=D                // RAM[addr] = color (16 pixels)

    // Advance address by 32 words to move down exactly 1 screen row
    @32
    D=A
    @addr
    M=D+M

    // Decrement remaining row counter
    @rows
    M=M-1

    @ROW_LOOP
    0;JMP
