"""Local-only demo server: serves index.html and answers POST /solve with SymPy.

Input is MathJSON (structured), never a string handed to sympify/parse_expr.
Only a small whitelist of K-8 operators is accepted; anything else is rejected
(fail closed). This mapper is a disposable illustration, not the product parser.

Run with the SymPy experiment's venv:
  ../sympy/.venv/bin/python -I server.py   ->  http://127.0.0.1:8765
"""
import json
import re
from functools import reduce
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from operator import add, mul
from pathlib import Path

from sympy import Eq, Integer, Rational, Symbol, latex, solveset, S

HERE = Path(__file__).parent
ALLOWED_SYMBOLS = {"x", "y", "n"}
NUM_RE = re.compile(r"-?\d{1,30}(\.\d{1,30})?")
ALLOWED_HOSTS = {"127.0.0.1:8765", "localhost:8765"}


class Unsupported(ValueError):
    pass


def to_sympy(node, notes):
    if isinstance(node, bool):
        raise Unsupported("boolean")
    if isinstance(node, int):
        return Integer(node)
    if isinstance(node, float):
        return Rational(repr(node))  # 0.1 -> 1/10 exactly, never a binary float
    if isinstance(node, dict) and "num" in node:
        num = node["num"]
        # Rational(str) goes through sympify (eval): only plain decimal digits may reach it.
        if not (isinstance(num, str) and NUM_RE.fullmatch(num)):
            raise Unsupported("num")
        return Rational(num)
    if isinstance(node, str):
        if node in ALLOWED_SYMBOLS:
            return Symbol(node)
        raise Unsupported(f"symbol {node!r}")
    if not (isinstance(node, list) and node and isinstance(node[0], str)):
        raise Unsupported(f"shape {node!r}")
    op, args = node[0], [to_sympy(a, notes) for a in node[1:]]
    if op in ("Divide", "Rational") and len(args) == 2:
        return args[0] / args[1]
    if op == "Add":
        return reduce(add, args)
    if op == "Subtract" and len(args) == 2:
        return args[0] - args[1]
    if op == "Negate" and len(args) == 1:
        return -args[0]
    if op == "Multiply":
        return reduce(mul, args)
    if op == "Delimiter" and len(args) == 1:
        return args[0]
    if op == "InvisibleOperator" and len(args) == 2:
        a, b = args
        if a.is_Integer and b.is_Rational and not b.is_Integer and node[2][0] == "Divide":
            notes.append(f"ASSUMED mixed number {a} {b} (a real parser must confirm with the child)")
            return a + b
        notes.append("ASSUMED implicit multiplication")
        return a * b
    if op == "Equal" and len(args) == 2:
        return Eq(args[0], args[1])
    raise Unsupported(f"operator {op!r}")


def solve(mathjson):
    notes = []
    expr = to_sympy(mathjson, notes)
    if isinstance(expr, Eq):
        free = sorted(expr.free_symbols, key=str)
        if len(free) != 1:
            raise Unsupported("equation must have exactly one unknown")
        result = solveset(expr, free[0], domain=S.Reals)
        return {"input": latex(expr), "result": latex(result), "kind": "equation", "notes": notes}
    if expr.free_symbols:
        return {"input": latex(expr), "result": latex(expr), "kind": "expression", "notes": notes}
    out = {"input": latex(expr), "result": latex(expr), "kind": "number", "notes": notes}
    if expr.is_Rational and not expr.is_Integer and abs(expr) > 1:
        q, r = divmod(abs(expr.p), expr.q)
        out["mixed"] = f"{'-' if expr < 0 else ''}{q} {r}/{expr.q}"
    return out


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(HERE), **kw)

    def do_POST(self):
        if self.path != "/solve":
            return self.send_error(404)
        # Block cross-site / DNS-rebinding requests from other pages in the browser.
        if self.headers.get("Host") not in ALLOWED_HOSTS or not (
            self.headers.get("Content-Type", "").startswith("application/json")
        ):
            return self.send_error(403)
        size = int(self.headers.get("Content-Length", 0))
        if size > 10_000:
            return self.send_error(413)
        try:
            body = solve(json.loads(self.rfile.read(size))["mathjson"])
            status = 200
        except (Unsupported, KeyError, json.JSONDecodeError, TypeError) as e:
            body, status = {"error": f"rejected: {e}"}, 422
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def selfcheck():
    assert solve(["Add", ["Divide", 1, 2], ["Divide", 1, 3]])["result"] == "\\frac{5}{6}"
    assert solve(["Add", 0.1, 0.2])["result"] == "\\frac{3}{10}"
    r = solve(["InvisibleOperator", 1, ["Divide", 1, 2]])
    assert r["result"] == "\\frac{3}{2}" and r["notes"] and r["mixed"] == "1 1/2"
    assert solve(["Equal", ["Add", ["Multiply", 3, "x"], 5], 20])["result"] == "\\left\\{5\\right\\}"
    assert solve({"num": "0.25"})["result"] == "\\frac{1}{4}"
    for bad in (["Power", 2, 3], "os", ["Colon", 12, 18], True,
                {"num": "__import__('os').getpid()"}, {"num": 5}, {"num": "1e999999"}):
        try:
            solve(bad)
            raise AssertionError(f"accepted {bad}")
        except Unsupported:
            pass


if __name__ == "__main__":
    selfcheck()
    print("selfcheck ok; serving http://127.0.0.1:8765")
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
