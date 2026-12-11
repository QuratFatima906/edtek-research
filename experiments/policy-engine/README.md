# Policy engine probe: Cedar vs OPA/Rego

A disposable experiment for the checklist's "Policy engine" row. It feeds identical synthetic allow/deny cases to both engines and compares the results. It is not a product dependency.

## What's here
| File | Purpose |
|---|---|
| `cases.json` | 16 cases: answer-disclosure dial, after-N attempts, calculator, scope, network bounds vs teacher profile, session override expiry, 3 fail-closed cases |
| `cedar/policies.cedar` | Hand-written stand-in for the profile compiler's output: profile `permit`s plus network-bound `forbid`s |
| `cedar/schema.cedarschema` | Context types, used by `cedar validate` and `--cedar-schema` request validation |
| `cedar/entities.json` | Empty. All inputs travel in the context so OPA receives byte-identical JSON |
| `opa/policy.rego` | The same policy in Rego v1, mirroring Cedar's semantics: allow iff at least one permit and no forbids |
| `run.py` | Stdlib runner. Calls both CLIs per case, repeats N times, prints reasons and a table |
| `results-2026-12-08.txt` | `--repeat 3` output |
| `results-cedar-schema-2026-12-08.txt` | `--repeat 3 --cedar-schema` output |

## Install (as done here)
```sh
brew install opa rust                                       # OPA 1.23.0; Rust 1.100.1 (pulls LLVM, about 2.3 GB installed)
cargo install cedar-policy-cli --version 4.15.0 --locked    # about 4 min on M2 Pro; 15.7 MB binary in ~/.cargo/bin
```

## Run
```sh
cd experiments/policy-engine
export PATH="$HOME/.cargo/bin:$PATH"
cedar validate --policies cedar/policies.cedar --schema cedar/schema.cedarschema
opa check --strict opa/policy.rego
python3 -I run.py --repeat 3
python3 -I run.py --repeat 3 --cedar-schema
```
Exit code 1 means at least one case did not match the expected result. That is currently expected; see the results below.

## Results (2026-12-08)
- **15/16 cases** agree with the expected result on both engines. All decisions were identical across 3 repeats.
- **Divergence:** with `attempts: "3"` (a string) and `after_n` disclosure, **OPA allows** the answer reveal because Rego orders mixed types, so `"3" >= 3` is true. **Cedar denies**: the type error skips that policy, and with no other permit the result is deny.
- **With `--cedar-schema`,** Cedar rejects all three malformed requests (missing attribute, wrong type, unknown action) before evaluation.
- **Rego mitigation, tested ad hoc and not in the shipped policy:** adding `is_number(input.session.attempts)` makes OPA deny that case.

## Environment
- MacBook Pro M2 Pro, 16 GB, macOS 26.5.1
- cedar-policy-cli 4.15.0 (built from crates.io); OPA 1.23.0 (Homebrew bottle); Python 3.14 (stdlib only)

## Not done
- Latency is not measured. Per-call CLI wall time includes process start, which says nothing about in-process engine cost.
- Cedar's symbolic analysis (`cedar-policy-symcc`) was not tried.
