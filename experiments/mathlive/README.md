# MathLive probe

A disposable experiment for the checklist's "Maths expression input" row. It uses synthetic inputs only and is not a product dependency.

## What's here
| File | Purpose |
|---|---|
| `package.json` | Pins `mathlive@0.111.4` and `@cortex-js/compute-engine@0.214.0` exactly |
| `probe-ce.mjs` | Node script: LaTeX → MathJSON (raw and canonical) for typical inputs. Output in `results-ce-2026-12-08.txt` |
| `index.html` | Browser page: MathLive field → LaTeX / ASCII-math / MathJSON → "Solve with SymPy" |
| `server.py` | Local-only server (127.0.0.1). Serves the page; `POST /solve` maps a **whitelisted** set of MathJSON operators to SymPy and rejects everything else |
| `browser-results-2026-12-08.md` | Keystroke-by-keystroke results from a real Chromium run |
| `evidence-arrow-escape.png` | Screenshot of the end-to-end run |

## Run the UI
```sh
cd experiments/mathlive
npm install --ignore-scripts         # pinned versions, ~37 MB node_modules (git-ignored)
../sympy/.venv/bin/python -I server.py   # needs experiments/sympy venv; prints selfcheck ok
# open http://127.0.0.1:8765
```

## Run the headless probes
```sh
node probe-ce.mjs
../sympy/.venv/bin/python -I -c "import runpy; runpy.run_path('server.py')['selfcheck'](); print('ok')"
```

## Environment for the recorded run
- MacBook Pro M2 Pro, macOS 26.5.1
- Node v22.21.1, npm 10.9.4. Compute Engine declares `node >=26.13.0`, but the Node probe still ran.
- Playwright Chromium, desktop viewport. **Not tested on an Android phone or the on-screen keyboard.**
