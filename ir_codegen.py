#!/usr/bin/env python3
"""Three-address code IR generator from simple expressions."""
import sys

class IRInstr:
    def __init__(self, op, dst, src1=None, src2=None):
        self.op, self.dst, self.src1, self.src2 = op, dst, src1, src2
    def __repr__(self):
        if self.op == "LOAD": return f"  {self.dst} = {self.src1}"
        if self.op == "NEG": return f"  {self.dst} = -{self.src1}"
        return f"  {self.dst} = {self.src1} {self.op} {self.src2}"

class IRGen:
    def __init__(self): self.instrs, self.temp_count = [], 0
    def new_temp(self): self.temp_count += 1; return f"t{self.temp_count}"
    def emit(self, op, dst, s1=None, s2=None):
        i = IRInstr(op, dst, s1, s2); self.instrs.append(i); return i
    def gen_expr(self, node):
        if isinstance(node, (int, float)):
            t = self.new_temp(); self.emit("LOAD", t, node); return t
        if isinstance(node, tuple):
            if len(node) == 2:  # unary
                s = self.gen_expr(node[1]); t = self.new_temp()
                self.emit("NEG", t, s); return t
            op, l, r = node
            s1 = self.gen_expr(l); s2 = self.gen_expr(r)
            t = self.new_temp(); self.emit(op, t, s1, s2); return t

def parse_simple(text):
    text = text.strip()
    try: return int(text)
    except ValueError: pass
    try: return float(text)
    except ValueError: pass
    for op in ["+", "-", "*", "/"]:
        depth = 0
        for i in range(len(text)-1, -1, -1):
            if text[i] == ")": depth += 1
            elif text[i] == "(": depth -= 1
            elif depth == 0 and text[i] == op and i > 0:
                return (op, parse_simple(text[:i]), parse_simple(text[i+1:]))
    if text.startswith("(") and text.endswith(")"): return parse_simple(text[1:-1])
    raise ValueError(f"Cannot parse: {text}")

def main():
    if len(sys.argv) < 2: print("Usage: ir_codegen.py <demo|test>"); return
    if sys.argv[1] == "test":
        gen = IRGen()
        # (2 + 3) * 4
        result = gen.gen_expr(("*", ("+", 2, 3), 4))
        assert len(gen.instrs) == 5  # load 2, load 3, +, load 4, *
        assert gen.instrs[0].op == "LOAD"
        assert gen.instrs[2].op == "+"
        assert gen.instrs[4].op == "*"
        # Unary
        gen2 = IRGen()
        gen2.gen_expr(("neg", 5))
        t = gen2.gen_expr(("-", 10, 3))
        assert gen2.instrs[-1].op == "-"
        # parse_simple
        assert parse_simple("42") == 42
        assert parse_simple("1+2") == ("+", 1, 2)
        print("All tests passed!")
    else:
        expr = sys.argv[2] if len(sys.argv) > 2 else "2+3*4"
        tree = parse_simple(expr); gen = IRGen()
        gen.gen_expr(tree)
        print("IR:"); [print(i) for i in gen.instrs]

if __name__ == "__main__": main()
