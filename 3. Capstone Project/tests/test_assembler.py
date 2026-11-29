"""
Unit and Integration Tests for Hack Assembler (assembler.py)
Tests:
1. Official benchmark assembly (Add.asm, Max.asm, Rect.asm, Pong.asm)
   and bit-for-bit comparison with official .hack references.
2. Verification of personal K mod 3 = 1 extra feature:
   Validates line-by-line error reporting on syntactically invalid input lines.
"""

import os
import sys
import tempfile
import io

# Add parent directory to import assembler
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, parent_dir)
from assembler import assemble_file, first_pass, second_pass

def test_benchmark_programs():
    print("=" * 65)
    print("Test Suite 1: Official Benchmark Program Verification")
    print("=" * 65)
    
    test_programs = ["Add", "Max", "Rect", "Pong"]
    tp_dir = os.path.join(parent_dir, "asm")
    ref_dir = os.path.join(parent_dir, "asm")
    out_dir = os.path.join(tempfile.gettempdir(), "hack_test_out")
    os.makedirs(out_dir, exist_ok=True)
    
    all_passed = True
    for prog in test_programs:
        asm_path = os.path.join(tp_dir, f"{prog}.asm")
        ref_path = os.path.join(ref_dir, f"{prog}.hack")
        out_path = os.path.join(out_dir, f"{prog}.hack")
        
        # Run our assembler
        success = assemble_file(asm_path, out_path)
        if not success:
            print(f"  [FAIL] {prog}.asm failed to assemble.")
            all_passed = False
            continue
            
        # Compare line-by-line with official reference
        with open(out_path, "r", encoding="utf-8") as f_out:
            out_lines = [l.strip() for l in f_out if l.strip()]
        with open(ref_path, "r", encoding="utf-8") as f_ref:
            ref_lines = [l.strip() for l in f_ref if l.strip()]
            
        if len(out_lines) != len(ref_lines):
            print(f"  [FAIL] {prog}.hack length mismatch: {len(out_lines)} vs {len(ref_lines)} lines")
            all_passed = False
            continue
            
        mismatch = False
        for idx, (out_l, ref_l) in enumerate(zip(out_lines, ref_lines), 1):
            if out_l != ref_l:
                print(f"  [FAIL] {prog}.hack mismatch at line {idx}:")
                print(f"         Generated: {out_l}")
                print(f"         Reference: {ref_l}")
                mismatch = True
                all_passed = False
                break
                
        if not mismatch:
            print(f"  [PASS] {prog}.asm -> {prog}.hack (100% match with official output, {len(out_lines)} instructions)")
            
    return all_passed

def test_error_handling_k_feature():
    print("\n" + "=" * 65)
    print("Test Suite 2: Personalized Extra Feature (K mod 3 = 1 Error Handling)")
    print("=" * 65)
    
    # Test program with intentional errors on specific lines
    faulty_asm = """// Program with intentional syntax errors
@10
D=A
INVALID_COMP_EXPR   // Line 4: completely invalid instruction
@R0
M=D+INVALID         // Line 6: invalid computation
@                   // Line 7: missing symbol after @
0;INVALID_JUMP      // Line 8: invalid jump specification
D=D+1
"""
    
    raw_lines = faulty_asm.splitlines(keepends=True)
    instructions, symbol_table, pass1_errors = first_pass(raw_lines)
    binary_code, pass2_errors = second_pass(instructions, symbol_table)
    all_errors = pass1_errors + pass2_errors
    
    print(f"Detected {len(all_errors)} expected error(s) with accurate line numbers:")
    for err in all_errors:
        print(f"  [VERIFIED] {err}")
        
    # Check that errors reference expected lines (4, 6, 7, 8)
    error_text = " ".join(all_errors)
    expected_lines = ["Line 4", "Line 6", "Line 7", "Line 8"]
    all_found = all(line_tag in error_text for line_tag in expected_lines)
    
    if all_found and len(all_errors) == 4:
        print("  [PASS] Error reporting correctly identified all faulty line numbers without crashing!")
        return True
    else:
        print("  [FAIL] Error reporting missed some faulty lines.")
        return False

def main():
    benchmarks_ok = test_benchmark_programs()
    errors_ok = test_error_handling_k_feature()
    
    print("\n" + "=" * 65)
    if benchmarks_ok and errors_ok:
        print("ALL PART B ASSEMBLER TESTS PASSED SUCCESSFULLY!")
        print("=" * 65)
        sys.exit(0)
    else:
        print("PART B TESTS FAILED.")
        print("=" * 65)
        sys.exit(1)

if __name__ == "__main__":
    main()
