#!/usr/bin/env python3
"""
Hack Assembler - Nand to Tetris capstone
Name: Ansh Khan   Roll no: 2501010163   K = 63   (K mod 3 = 0)
Extra feature for K mod 3 = 0: write every label and variable, with its
address, to symbols.txt.

Usage:  python assembler.py Prog.asm      ->  Prog.hack  (+ symbols.txt)
"""
import sys

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101", "!A": "0110001",
    "-D": "0001111", "-A": "0110011", "D+1": "0011111", "A+1": "0110111",
    "D-1": "0001110", "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011", "M+1": "1110111",
    "M-1": "1110010", "D+M": "1000010", "D-M": "1010011", "M-D": "1000111",
    "D&M": "1000000", "D|M": "1010101",
}
DEST = {"": "000", "M": "001", "D": "010", "MD": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111"}
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

PREDEFINED = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
              "SCREEN": 16384, "KBD": 24576}
for i in range(16):
    PREDEFINED["R%d" % i] = i


def clean(line):
    """Remove comments and all whitespace."""
    return line.split("//")[0].replace(" ", "").replace("\t", "").strip()


def first_pass(lines):
    """Pass 1: strip comments/blank lines, record label -> ROM address."""
    symbols = dict(PREDEFINED)
    labels = {}
    code = []
    for raw in lines:
        line = clean(raw)
        if not line:
            continue
        if line.startswith("(") and line.endswith(")"):
            name = line[1:-1]
            symbols[name] = len(code)   # address of the NEXT real instruction
            labels[name] = len(code)
        else:
            code.append(line)
    return code, symbols, labels


def translate_c(line):
    dest, comp, jump = "", line, ""
    if "=" in line:
        dest, comp = line.split("=", 1)
    if ";" in comp:
        comp, jump = comp.split(";", 1)
    return "111" + COMP[comp] + DEST[dest] + JUMP[jump]


def second_pass(code, symbols):
    """Pass 2: translate each line to 16 bits; new variables start at 16."""
    variables = {}
    next_var = 16
    out = []
    for line in code:
        if line.startswith("@"):
            sym = line[1:]
            if sym.isdigit():
                addr = int(sym)
            else:
                if sym not in symbols:
                    symbols[sym] = next_var
                    variables[sym] = next_var
                    next_var += 1
                addr = symbols[sym]
            out.append(format(addr, "016b"))
        else:
            out.append(translate_c(line))
    return out, variables


def write_symbols(labels, variables, path="symbols.txt"):
    """Extra feature (K mod 3 = 0): save labels and variables with addresses."""
    with open(path, "w") as f:
        f.write("Labels (ROM addresses)\n")
        for n, a in labels.items():
            f.write("%s\t%d\n" % (n, a))
        f.write("\nVariables (RAM addresses)\n")
        for n, a in variables.items():
            f.write("%s\t%d\n" % (n, a))


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".asm"):
        print("Usage: python assembler.py File.asm")
        sys.exit(1)
    src = sys.argv[1]
    with open(src) as f:
        lines = f.read().splitlines()
    code, symbols, labels = first_pass(lines)
    binary, variables = second_pass(code, symbols)
    dst = src[:-4] + ".hack"
    with open(dst, "w") as f:
        f.write("\n".join(binary) + "\n")
    write_symbols(labels, variables)
    print("Wrote %s (%d instructions) and symbols.txt" % (dst, len(binary)))


if __name__ == "__main__":
    main()
