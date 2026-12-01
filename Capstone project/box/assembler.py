"""
Hack Assembler - Capstone (Ansh Khan, Roll 2501010163, K = 63)
Extra feature (K mod 3 = 0): saves all labels and variables to symbols.txt

Usage:  python assembler.py Box.asm      -> creates Box.hack and symbols.txt
"""
import sys, os

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010", "D": "0001100",
    "A": "0110000", "!D": "0001101", "!A": "0110001", "-D": "0001111",
    "-A": "0110011", "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011", "A-D": "0000111",
    "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011", "M+1": "1110111",
    "M-1": "1110010", "D+M": "1000010", "D-M": "1010011", "M-D": "1000111",
    "D&M": "1000000", "D|M": "1010101",
}
DEST = {"": "000", "M": "001", "D": "010", "MD": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111"}
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

def predefined():
    t = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
         "SCREEN": 16384, "KBD": 24576}
    for i in range(16):
        t["R%d" % i] = i
    return t

def clean(line):
    """Remove comments and spaces."""
    return line.split("//")[0].replace(" ", "").replace("\t", "").strip()

def assemble(lines):
    symbols = predefined()
    predef = set(symbols)
    cleaned = []          # (line_number, code)

    # ---------- FIRST READING: remove comments/blank lines, note labels ----------
    for num, raw in enumerate(lines, 1):
        code = clean(raw)
        if not code:
            continue
        if code.startswith("("):
            if not code.endswith(")"):
                raise ValueError("Line %d: label missing ')'" % num)
            label = code[1:-1]
            if label in symbols:
                raise ValueError("Line %d: label %s already defined" % (num, label))
            symbols[label] = len(cleaned)   # address of next real instruction
        else:
            cleaned.append((num, code))

    # ---------- SECOND READING: convert to 16-bit binary ----------
    out = []
    next_var = 16
    for num, code in cleaned:
        if code.startswith("@"):                      # A-instruction
            val = code[1:]
            if val.isdigit():
                n = int(val)
            else:
                if val not in symbols:                # new variable
                    symbols[val] = next_var
                    next_var += 1
                n = symbols[val]
            if n > 32767:
                raise ValueError("Line %d: number too big" % num)
            out.append(format(n, "016b"))
        else:                                         # C-instruction
            dest, jump = "", ""
            comp = code
            if "=" in comp:
                dest, comp = comp.split("=", 1)
            if ";" in comp:
                comp, jump = comp.split(";", 1)
            if dest not in DEST or comp not in COMP or jump not in JUMP:
                raise ValueError("Line %d: invalid instruction '%s'" % (num, code))
            out.append("111" + COMP[comp] + DEST[dest] + JUMP[jump])
    return out, symbols, predef

def main():
    if len(sys.argv) != 2:
        print("Usage: python assembler.py File.asm")
        sys.exit(1)
    path = sys.argv[1]
    with open(path) as f:
        lines = f.read().splitlines()
    try:
        binary, symbols, predef = assemble(lines)
    except ValueError as e:
        print("Error ->", e)
        sys.exit(1)

    base = os.path.splitext(path)[0]
    with open(base + ".hack", "w") as f:
        f.write("\n".join(binary) + "\n")

    # ---- EXTRA FEATURE (K mod 3 = 0): save labels & variables ----
    folder = os.path.dirname(os.path.abspath(path))
    with open(os.path.join(folder, "symbols.txt"), "w") as f:
        f.write("Symbol\tAddress\n")
        for name, addr in symbols.items():
            if name not in predef:
                f.write("%s\t%d\n" % (name, addr))
    print("Done: %s.hack (%d instructions), symbols.txt saved" % (base, len(binary)))

if __name__ == "__main__":
    main()
