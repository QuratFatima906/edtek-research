"""SymPy discovery probe for EdTEK (plan §9 'Deterministic maths', §6.2 step 3 'Solver').

Each check prints what SymPy returns and asserts the observed behaviour, so a
version change that alters behaviour fails loudly. Synthetic K-8 inputs only.
Run: see README.md in this folder.
"""
import platform
import time

t0 = time.perf_counter()
import sympy
from sympy import Eq, Rational, Symbol, UnevaluatedExpr, gcd, latex, nsimplify, solve, sympify
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)
IMPORT_S = time.perf_counter() - t0

x = Symbol("x")


def show(label, value):
    print(f"{label:<48} -> {value!r}")
    return value


print(f"sympy {sympy.__version__} | python {platform.python_version()} | {platform.machine()} | import {IMPORT_S:.2f}s\n")

print("== H1 exact fractions ==")
assert show("1/2 + 1/3", Rational(1, 2) + Rational(1, 3)) == Rational(5, 6)
assert show("3/4 * 2/9", Rational(3, 4) * Rational(2, 9)) == Rational(1, 6)
assert show("(2/3) / (4/5)", Rational(2, 3) / Rational(4, 5)) == Rational(5, 6)
f = show("python float 0.1 + 0.2", 0.1 + 0.2)
assert f != 0.3
assert show("sympify('1/10 + 2/10')", sympify("1/10 + 2/10")) == Rational(3, 10)
dec = show("sympify('0.1 + 0.2') (float creeps in)", sympify("0.1 + 0.2"))
assert dec.is_Float
assert show("sympify('0.1 + 0.2', rational=True)", sympify("0.1 + 0.2", rational=True)) == Rational(3, 10)

print("\n== H2 auto-simplification hides the child's form ==")
assert show("Rational(2, 4) stored as", Rational(2, 4)) == Rational(1, 2)
unsimpl = show("sympify('2/4', evaluate=False)", sympify("2/4", evaluate=False))
assert str(unsimpl) == "2/4"
assert show("  ... equal in value to 1/2?", unsimpl.equals(Rational(1, 2))) is True
assert show("  ... structurally same as 1/2?", unsimpl == Rational(1, 2)) is False
ue = show("UnevaluatedExpr(2)/4 latex", latex(UnevaluatedExpr(2) / 4))

print("\n== H3 equations ==")
assert show("solve 3x + 5 = 20", solve(Eq(3 * x + 5, 20), x)) == [5]
assert show("solve x/4 = 3/8", solve(Eq(x / 4, Rational(3, 8)), x)) == [Rational(3, 2)]
assert show("solve 2(x - 1) = x + 4", solve(Eq(2 * (x - 1), x + 4), x)) == [6]
assert show("solve 0*x = 5 (no solution)", solve(Eq(0 * x, 5), x)) == []
assert show("solve x = x (identity)", solve(Eq(x, x), x)) == []  # ambiguous: [] for 'all x' too
print("   note: solve() returns [] for both 'no solution' and 'every x'; solveset distinguishes:")
from sympy import S, solveset
assert show("   solveset x = x", solveset(Eq(x, x), x, domain=S.Reals)) == S.Reals
assert show("   solveset 0x = 5", solveset(Eq(0 * x, 5), x, domain=S.Reals)) == S.EmptySet

print("\n== H4 school forms SymPy does not produce ==")
# Mixed numbers: no built-in. divmod is the whole of it.
q, r = divmod(7, 2)
assert show("7/2 as mixed number (custom divmod)", f"{q} {Rational(r, 2)}") == "3 1/2"
# Ratios: gcd reduction is SymPy/stdlib, presentation 'a : b' is ours.
g = gcd(12, 18)
assert show("ratio 12:18 reduced (gcd)", f"{12 // g} : {18 // g}") == "2 : 3"
# Division with remainder
assert show("17 / 5 with remainder (divmod)", divmod(17, 5)) == (3, 2)
# Steps: solve() returns only the answer. No step-by-step API exists for arithmetic/linear equations.
has_steps = any(hasattr(sympy, n) for n in ("steps", "solve_steps", "show_steps"))
assert show("any public step-by-step API?", has_steps) is False

print("\n== H5 output for the client (MathLive interop) ==")
assert show("latex(5/6)", latex(Rational(5, 6))) == "\\frac{5}{6}"
assert show("latex(Eq(3x+5, 20))", latex(Eq(3 * x + 5, 20))) == "3 x + 5 = 20"
assert show("str(5/6)", str(Rational(5, 6))) == "5/6"

print("\n== H6 parsing is NOT a safe or child-aware parser ==")
T = standard_transformations + (implicit_multiplication_application,)
amb = show("parse_expr('1 1/2', implicit mult)", parse_expr("1 1/2", transformations=T))
assert amb == Rational(1, 2)  # read as 1*(1/2), not mixed number 3/2
assert show("parse_expr('1/2+1/3')", parse_expr("1/2+1/3")) == Rational(5, 6)
assert show("parse_expr('1/(2+1)/3')", parse_expr("1/(2+1)/3")) == Rational(1, 9)
# parse_expr / sympify call eval(). Harmless proof that input is executed as Python:
ran = show("parse_expr runs Python: '__import__(\"os\").getpid()'", parse_expr('__import__("os").getpid()'))
import os
assert ran == os.getpid()
print("   -> never pass raw child input to sympify/parse_expr; build expressions from our own parser's AST.")

print("\n== H7 determinism and latency ==")
runs = [str(solve(Eq(3 * x + 5, 20), x)) for _ in range(50)]
assert show("50 repeated solves identical", len(set(runs)) == 1) is True
t = time.perf_counter()
for _ in range(200):
    Rational(1, 2) + Rational(1, 3)
    solve(Eq(3 * x + 5, 20), x)
per = (time.perf_counter() - t) / 200 * 1000
show("mean ms per (fraction add + linear solve)", round(per, 3))

print("\nALL ASSERTIONS PASSED")
