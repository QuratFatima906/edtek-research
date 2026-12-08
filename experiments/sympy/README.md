# SymPy probe

A disposable experiment for the checklist's "Deterministic maths" row. It uses synthetic inputs only.

## Run
```sh
cd experiments/sympy
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -I probe.py
```
The script exits 0 only if every assertion holds. The output from 2026-12-08 is in `results-2026-12-08.txt`.

## Environment for recorded run
- MacBook Pro M2 Pro, 16 GB, macOS 26.5.1 (see `research/environment.md`)
- Python 3.12.11 (arm64), via uv 0.7.19
- sympy 1.14.0, mpmath 1.3.0 (pinned in `requirements.txt`)
- `.venv` is about 47 MB and is git-ignored
