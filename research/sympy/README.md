# Component: SymPy (deterministic maths)

- Status: Complete (discovery). It still needs review with a collaborator.
- Requirement reference: Plan §9 (p. 31), row "Deterministic maths — SymPy — Appliance". Also §2 (p. 3), §6.1 (p. 14), §6.2 step 3 "Solver" (pp. 14–15) and §6.6 (appliance box).
- Decision status: Specified. The plan names SymPy, and §9 lists no alternative.
- Last verified: 2026-12-08

## 1. Purpose in EdTEK
The plan puts it this way: "In maths the solver computes and the model only narrates, so the numbers are right by construction" (§2). The solver runs at pipeline step 3, after the rule engine and before retrieval and generation. It returns the "answer and verified steps, in the selected method" (§6.2). Solver output drives two things:
- the deterministic blocks, which are emitted immediately without validation (step 6a)
- the parameterised SVG diagrams (Build item 11)

The solver also feeds the prompt compiler (step 5), so the generator narrates numbers it did not compute.

| External (SymPy) | Internal (ours, per §9 "Build") |
|---|---|
| Exact rational arithmetic, equation solving, equivalence checking, LaTeX/string output | Expression parser with ambiguity handling (§6.1, Build 10) |
| | Method-specific step generation ("verified steps, in the selected method") |
| | School forms: mixed numbers, ratio notation, remainders, the method registry (§4) |
| | Mapping solver output to diagram parameters (Build 11) |

## 2. Official sources
All accessed 2026-12-08.

| Source | Detail |
|---|---|
| Docs | https://docs.sympy.org/latest/ |
| Repository | https://github.com/sympy/sympy |
| Latest stable | **1.14.0**, PyPI upload 2025-04-27 (`sympy-1.14.0-py3-none-any.whl`, 6.3 MB) |
| Pre-release | **1.15.0rc3**, GitHub 2026-11-17. It is not final, so not used here. Re-check before pinning. |
| Python requirement | `>=3.9` (PyPI metadata) |
| Runtime dependency | `mpmath >=1.1.0, <1.4`. mpmath 1.4.1 exists but is excluded by SymPy 1.14's pin, so 1.3.0 resolves. |
| Licence text | https://github.com/sympy/sympy/blob/master/LICENSE (BSD 3-clause) |

## 3. Capabilities and limitations
These are findings, backed by the evidence in §6 below.

**Capabilities that fit the plan**
- **Exact rational arithmetic.** `Rational` results are exact (1/2 + 1/3 = 5/6). Python floats are not (0.1 + 0.2 = 0.30000000000000004).
- **Linear equations at K–8 level** are solved exactly, including fractional answers (x/4 = 3/8 gives x = 3/2).
- **Equivalence checking.** `.equals()` confirms that a child's 2/4 equals 1/2 in value, while structural comparison still tells them apart. This lets us distinguish "correct but unsimplified" from "wrong".
- **Output.** `latex()` produces `\frac{5}{6}`, which the client renderer (MathLive row) can display.
- **Deterministic and fast.** 50 repeated solves gave identical output. A fraction addition plus a linear solve takes about 0.25 ms on M2 Pro (warm, with SymPy's cache). Import takes about 1.8 s, which is a one-off cost at service start.

**Limitations: gaps the plan assigns to us, now confirmed**
- **No step-by-step output.** SymPy has no public API for arithmetic or linear-equation steps; `solve()` returns only the answer. The plan's "verified steps, in the selected method" is therefore **entirely custom logic**. This is the largest gap.
- **Auto-simplification.** `Rational(2, 4)` is stored as `1/2` immediately. To keep the child's own form, use `evaluate=False` or `UnevaluatedExpr`.
- **Floats.** `sympify("0.1+0.2")` gives a Float unless `rational=True` is passed. Our parser must build `Rational`s directly.
- **Ambiguous empty results.** `solve()` returns `[]` both for no solution (0x = 5) and for every x being a solution (x = x). `solveset` tells them apart (`EmptySet` vs `Reals`).
- **No school forms.** Mixed numbers, ratio notation "a : b" and "quotient remainder r" have no SymPy representation. They need a few lines of stdlib (`divmod`, `gcd`) plus our own presentation.
- **Not a child-input parser.** With implicit multiplication, `parse_expr("1 1/2")` reads as 1 × 1/2 = 1/2, not the mixed number 3/2. This is exactly the ambiguity §6.1 assigns to our own parser.

## 4. Licence and distribution
- **SymPy:** BSD 3-clause. Commercial use and redistribution are permitted, including bundling on a customer-owned appliance.
  - Conditions: keep the copyright notice and licence text in distributions (source and binary), and don't use the SymPy name to endorse the product.
- **mpmath:** BSD (from package metadata). Same obligations.
- **Fit with the plan:** this meets §6.5's preference for permissive licences.
- **Action:** add both notices to the appliance's third-party notices file when one exists.
- **Unresolved legal questions:** none identified.

## 5. Setup and prerequisites
- Pure Python, with no native extensions and no GPU.
- Wheel is 6.3 MB; the venv with mpmath is about 47 MB.
- Install and run commands are in `experiments/sympy/README.md`.
- Pinned versions: `sympy==1.14.0`, `mpmath==1.3.0`, Python 3.12.11 (arm64).
- Python 3.14 is the system default here, but the experiment pins 3.12 for wheel stability. Not tested on 3.14.

## 6. Minimal experiment or verification
- **Files:** `experiments/sympy/probe.py`; output in `experiments/sympy/results-2026-12-08.txt`.
- **Result:** all assertions passed (exit 0).
- **Environment:** see `research/environment.md`. This is not the reference appliance hardware.

| # | Hypothesis | Result |
|---|---|---|
| H1 | Fractions are exact | Confirmed. Floats creep in only via decimal strings without `rational=True` |
| H2 | The child's unsimplified form can be kept | Confirmed, but only with `evaluate=False` / `UnevaluatedExpr`. The default simplifies it away |
| H3 | K–8 linear equations solve exactly | Confirmed. Caveat: `solve` returns `[]` for both "no solution" and "all x" |
| H4 | SymPy produces school forms and steps | **Rejected.** No steps API; mixed numbers, ratios and remainders are custom |
| H5 | Output is usable by the client | Confirmed for LaTeX and string output. Rendering in MathLive is not tested (that's the MathLive row) |
| H6 | `parse_expr` can serve as the child-input parser | **Rejected.** It is ambiguity-blind, and it **executes input as Python via `eval`**: the probe ran `os.getpid()` through `parse_expr` |
| H7 | Results are deterministic and latency is negligible | Confirmed on M2 Pro (~0.25 ms warm). Not measured on reference hardware |

Not run:
- a breadth test across the curriculum (e.g. the 200 Tier 2 conformance prompts, §8.7)
- timing on the reference appliance
- SymPy 1.15 behaviour

## 7. Integration boundary
- **Where it runs:** appliance, inside the orchestrator process or a sidecar (§6.6 lists "solver" on the appliance). There is no network dependency.
- **Upstream:** step 0, input interpretation. Our parser must hand the solver a structured expression built from its own AST, **never a raw string to `sympify`/`parse_expr`** (code-execution risk, H6). Also step 2, the rule engine's method selection.
- **Downstream:** step 5 prompt compiler (answer plus steps), step 6a deterministic blocks, and the SVG diagram library (Build 11).
- **Proposed interface:** unresolved. A solver contract would carry problem, method ID, exact answer, ordered steps, and a LaTeX form per step. This is not an approved contract; the plan's three contracts (§8.6) are written in Stage 0A.
- **Custom logic still needed:**
  - per-method step generators (keyed to method IDs such as `fractions.unlike-denominators.area-model`)
  - school-form formatters
  - mapping from parser AST to SymPy objects
  - distinguishing "unsimplified but correct" from "wrong"
- **Data and security:** no student data is involved, since inputs are maths expressions after PII redaction. The trust boundary is the parser-to-solver hand-off (H6).

## 8. Alternatives and decision gate
The plan names SymPy with no alternative and no gate. No other candidates were researched, because the evidence gave no reason to.
- `fractions.Fraction` from the stdlib covers exact arithmetic only, with no equation solving. It is a possible lighter path for pure arithmetic, recorded as an observation, not a proposal.

## 9. Open questions and blockers
1. **Steps ownership.** The plan says the solver returns "verified steps, in the selected method", but SymPy supplies none. Is step generation part of Build item 8 (method registry) or its own internal component? → Plan author.
2. **Version pin.** Pin 1.14.0 or wait for 1.15.0 final? Re-check at Stage 1. → Decide at Stage 1.
3. **Breadth.** Run the probe against the first 200 Tier 2 maths conformance prompts once they exist (§10, Stage 0A). → Blocked until the prompts are written.

## Completion check
- [x] Requirement mapped
- [x] Official sources and version recorded
- [x] Licence reviewed or flagged
- [x] Relevant evidence recorded (or explicit blocker)
- [x] Integration boundary documented
- [x] Checklist updated
