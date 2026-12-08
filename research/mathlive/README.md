# Component: MathLive (maths expression input)

- Status: Complete (discovery). Phone testing is still open; see §9.
- Requirement reference: Plan §9 (pp. 31–32), row "Maths expression input — MathLive or equivalent — Client — Rendering and editing. The parser and ambiguity handling on top are ours." Also §6.1 (pp. 13–14), §6.2 step 0, §6.6 (PWA client), Build item 10, §10 Stage 3.
- Decision status: Candidate ("MathLive **or equivalent**"). No gate is named; the plan treats the keypad, parser and confirmation loop as Stage 3 client work.
- Last verified: 2026-12-08

## 1. Purpose in EdTEK
The client is an Android-first PWA on a shared phone over mobile data, used by Tiers 2–3 (grades 3–8) for typed maths (§6.1). MathLive provides the **rendering and editing** of a maths field. Everything that decides *what the child meant* is internal.

| External (MathLive / Compute Engine) | Internal (Build item 10) |
|---|---|
| `<math-field>` editor and rendering, virtual keyboard engine, configurable keyboard layouts, LaTeX / ASCII-math output, LaTeX → MathJSON (Compute Engine) | Maths keypad per tier (built on the layout API), expression parser with ambiguity handling, confirm-don't-guess loop, work-entry surface |

## 2. Official sources
All accessed 2026-12-08.

| Source | Detail |
|---|---|
| Docs | https://mathlive.io/mathfield/ (guides: interacting, virtual-keyboard, API) |
| Repository | https://github.com/arnog/mathlive |
| Latest release | **mathlive 0.111.4** (npm, 2026-10-31). Note the pre-1.0 version |
| Companion | **@cortex-js/compute-engine 0.214.0** (npm, 2026-12-08). Releases on 5, 7 and 8 Dec, so it is very fast-moving. Repo: https://github.com/cortex-js/compute-engine |
| Licence | Both MIT (npm metadata). MathLive `LICENSE.txt`: "Copyright (c) 2017 - present Arno Gourdol" |

## 3. Capabilities and limitations
These are findings, backed by the evidence in §6 below.

**Capabilities**
- **Rendering.** Renders and edits fractions as real 2-D structure. Fonts are bundled locally (20 woff2 files, 254 KB), so no CDN is needed. That suits the appliance having no internet dependency.
- **Output formats.** `getValue()` exports LaTeX (default) and ASCII-math. With Compute Engine loaded, LaTeX parses to **MathJSON**, a structured tree such as `["Add",["Divide",1,2],["Divide",1,3]]`. That structured form is the safe hand-off to the solver (see SymPy record, H6).
- **Raw form available.** `ce.parse(latex, {form:'raw'})` keeps the child's form: `\frac{2}{4}` stays `["Divide",2,4]`, whereas canonical gives `["Rational",1,2]`.
- **Correct structure for common inputs.** Equations (`3x+5=20`) and ratios (`12:18` → `["Colon",12,18]`) come through structurally intact.
- **Custom keyboards.** Virtual keyboard layouts are fully configurable via `mathVirtualKeyboard.layouts` (rows of keycaps, custom LaTeX insertions). `math-virtual-keyboard-policy="auto"` shows the keyboard on touch devices. This is the hook for the plan's per-tier keypad.

**Limitations that matter for children (confirmed)**
- **Typing `1/2+1/3` key by key gives 1 ÷ (2 + 1/3) = 3/7.** After `/` the cursor stays in the denominator until the child presses → (or taps out). It *is* visible on screen as a nested fraction, but a grade-4 child is unlikely to notice. This is the plan's own example (§6.1), now confirmed in the real component.
- **`1 1/2` becomes `\frac{11}{2}`.** The space is dropped, so a mixed number silently becomes eleven halves. A pasted LaTeX string does the same: `ce.parse("1 1/2")` gives 11/2. Entering `1\frac{1}{2}` gives `InvisibleOperator(1, 1/2)`, which our parser must still decide is a mixed number.
- **Stray empty subscript in LaTeX (observed 2026-12-08, manual run).** Entering `1/2+1/3` (with → to leave the fraction) produced LaTeX `\frac{1}{2_{}}+\frac13`. MathJSON ignored the empty `_{}` and SymPy still returned 5/6. The exact keystroke that caused it is unknown, and the result has not been reproduced. Don't use the raw LaTeX as the source of truth; read the MathJSON.
- **Ratio and percent semantics are ours.** `12:18` arrives as `Colon`, which we must interpret. `25\%` is parsed straight to `0.25`, so the "%" form is lost unless raw handling changes.
- **Page weight.** Compute Engine loads 26 files, 5.9 MB uncompressed (about 2.8 MB gzipped). MathLive is 827 KB (about 223 KB gzipped). That's heavy for a shared phone on mobile data. Not yet measured whether a smaller Compute Engine entry point (`./latex-syntax`, `./math-json` exports exist) suffices.
- **Server-side use.** Compute Engine declares `node >=26.13.0`. It ran under Node 22 here, but it is unsupported there. This matters only if parsing moves to the appliance.
- **Pre-1.0 and fast-moving.** Pin exact versions. The `math-json` output format was removed from `getValue()` in favour of the `expression` property, so the API has changed recently.

## 4. Licence and distribution
- **Licence:** both MathLive and Compute Engine are MIT. Commercial use, modification and redistribution in the PWA are permitted.
- **Condition:** include the copyright and licence notice.
- **Transitive dependencies of Compute Engine:** `complex.js` and `@arnog/colors`. Their licences have not been individually verified; flagged for the third-party notices file.
- **Fonts:** bundled KaTeX fonts. Their licence is not separately checked (KaTeX fonts are generally SIL OFL). **Flagged, not verified.**

## 5. Setup and prerequisites
- Install with `npm install --ignore-scripts` (exact pins). `node_modules` is about 37 MB on disk.
- The browser loads ES modules directly; no bundler is needed for the experiment.
- MathLive finds Compute Engine through a global registered when Compute Engine is imported, so the import order in the page matters (Compute Engine first).
- Exact commands are in `experiments/mathlive/README.md`.

## 6. Minimal experiment or verification
Evidence files:
- `experiments/mathlive/results-ce-2026-12-08.txt` (Node, LaTeX → MathJSON)
- `experiments/mathlive/browser-results-2026-12-08.md` (real keystrokes in Chromium)
- `experiments/mathlive/evidence-arrow-escape.png` (end-to-end screenshot)

| # | Hypothesis | Result |
|---|---|---|
| M1 | MathLive output can be turned into structured MathJSON | Confirmed (Compute Engine) |
| M2 | MathJSON can reach SymPy without string `eval` | Confirmed. A whitelist mapper (`server.py`) gave `\frac{5}{6}` end to end, rejected `Power`, `Colon`, unknown symbols and booleans, and converted decimals to exact rationals (0.1+0.2 → 3/10) |
| M3 | Child-style typing yields the intended structure | **Rejected for fractions.** `1/2+1/3` → 3/7; `1 1/2` → 11/2. Equations and ratios were fine |
| M4 | Works offline / without CDN | Confirmed for fonts and JS served locally. Sounds disabled |
| M5 | Payload is reasonable for mobile data | **Concern.** About 6.9 MB uncompressed with full Compute Engine |

Not run:
- a real Android phone
- the on-screen virtual keyboard
- a custom keypad layout
- a lighter Compute Engine import
- accessibility (screen reader)
- comparison with "equivalent" alternatives

## 7. Integration boundary
- **Where it runs:** in the child's browser (PWA), §6.6.
- **Upstream:** the child's keystrokes or taps on our tier keypad. On-device PII redaction runs on text input (§6.2), which is not relevant to pure maths fields.
- **Downstream:** step 0, input interpretation, with a parse confidence attached. Then the solver (SymPy) on the appliance.
- **Proposed hand-off:** unresolved, nothing approved. Options observed:
  - (a) the client sends raw MathJSON (needs Compute Engine on the phone, with its weight)
  - (b) the client sends LaTeX and the appliance parses it (Compute Engine on Node is unsupported below 26, or we write our own LaTeX parsing)
- **Custom logic still needed:**
  - tier keypads, ideally with a dedicated fraction key and a mixed-number key so children never type `/`
  - the ambiguity rules and confirmation loop
  - a mixed-number decision for `InvisibleOperator(int, fraction)`
  - ratio and percent semantics
  - a whitelist mapper to the solver
- **Security:** treat everything from the client as untrusted. Map MathJSON through a whitelist and never `eval`.
  - Lesson from this experiment: even `sympy.Rational("…")` goes through `sympify` (and therefore `eval`) for string arguments. The first version of `server.py` passed MathJSON `{"num": …}` strings straight in; an automated review caught it.
  - The fix: number strings must match a strict digits-only regex before reaching SymPy, and the server checks Host and Content-Type to block cross-site requests.
  - The self-check now includes injection cases.

## 8. Alternatives and decision gate
The plan says "MathLive or equivalent". No alternative was researched in this pass. If one is wanted, candidates would be compared on the same five checks (M1–M5) plus phone testing. There is no named gate; this falls naturally into Stage 3 client work. **No selection made.**

## 9. Open questions and blockers
1. **Hand-off format and where parsing runs** (client vs appliance). This drives phone payload. → Architecture discussion, Stage 1/3.
2. **Keypad design** should remove `/` and space as fraction and mixed-number entry for Tier 2. That's a product decision for Build item 10. → Plan author.
3. **Phone test** on a mid-range Android device over mobile data, with the virtual keyboard. → Needs a device; not run.
4. **Transitive and font licences** (complex.js, @arnog/colors, KaTeX fonts). → Verify before shipping.

## Completion check
- [x] Requirement mapped
- [x] Official sources and version recorded
- [x] Licence reviewed or flagged
- [x] Relevant evidence recorded (or explicit blocker)
- [x] Integration boundary documented
- [x] Checklist updated
