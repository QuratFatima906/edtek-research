# Component: Policy engine (Cedar vs OPA/Rego)

- Status: Complete (discovery). Final choice is deferred to Stage 2 by the plan.
- Requirement reference:
  - Plan §9 "Buy / adopt" (p. 31), row "Policy engine — Cedar (leading), OPA/Rego (alternate) — Appliance — Deterministic, fast, formally analysable … verifiability beats general-purpose expressiveness. Final choice at Stage 2 (§12)".
  - Also: §6.2 step 2 "RULE ENGINE: policy config × classification × session context"; Invariant 1 (p. 5); §8.1 dials (pp. 25–26); §8.3 profiles and authority (p. 26); §9 Build item 3 "profile → runtime policy compiler"; §10 Stage 2 "Cedar integration" (p. 35).
- Decision status: Candidate. Cedar is leading and OPA/Rego is the alternate. **No selection made**; the gate is Stage 2.
- Last verified: 2026-12-08

## 1. Purpose in EdTEK
The rule engine is pipeline step 2. It sits after classification and before the solver, retrieval and generation, because "the directive determines" everything downstream (§6.2). It turns:
- the school's **profile** (dial settings, §8.1)
- the network's **outer bounds** (§8.3)
- the **session context**, e.g. attempts this session

into a **directive + constraint set** (e.g. HINT_ONLY, no calculator). That result is pinned in the audit record (Invariant 1).

| External (engine) | Internal (ours, per §9 "Build") |
|---|---|
| Evaluate policies against a request deterministically; report which policies decided it | **Profile → policy compiler** (Build item 3): dial bundles → policies |
| Policy syntax, parsing, validation (Cedar: schema type-checking) | Mapping several allow/deny answers to one directive + constraint set |
| | Policy-pack versioning, signing and hashes for audit (§6.7) |
| | Authority layering (network → branch/teacher → session override) as a policy convention |

## 2. Official sources
All accessed 2026-12-08.

| | Cedar | OPA |
|---|---|---|
| Docs | https://docs.cedarpolicy.com/ | https://www.openpolicyagent.org/docs |
| Repository | https://github.com/cedar-policy/cedar (Apache-2.0) | https://github.com/open-policy-agent/opa (Apache-2.0) |
| Version tested | `cedar-policy-cli` **4.15.0** (crates.io, released 2026-11-16) | **1.23.0** (GitHub release 2026-11-26; Homebrew bottle) |
| Distribution | Rust crate only: no Homebrew formula, no prebuilt release binaries. Built with `cargo install` | Single static binary (63 MB darwin_arm64 on GitHub), plus Homebrew |
| Licence text | https://github.com/cedar-policy/cedar/blob/main/LICENSE | https://github.com/open-policy-agent/opa/blob/main/LICENSE |
| Formal analysis | Separate `cedar-policy-symcc` (tag v0.9.1, 2026-11-25) and the `cedar-spec` repo (Apache-2.0). **Not tried.** | None comparable. `opa check --strict` and JSON-schema type checking only |
| Python binding (not used) | `cedarpy` 4.12.2 on PyPI. Third-party (k9security), three minor versions behind | n/a (OPA is used over HTTP/CLI or embedded in Go) |

## 3. Capabilities and limitations
These are findings backed by §6 below.

**Both engines**
- **Deterministic.** All 16 cases gave identical decisions across 3 repeats on each engine.
- **Report reasons.** Cedar prints the determining policy IDs (`--verbose`); our Rego returns `permits`/`forbids` sets with the same IDs. Either can populate Invariant 1's "directive + constraint set emitted" field.
- **Express the plan's authority model.** Network bounds as `forbid`s beat teacher-profile `permit`s; an expired session override no longer permits. In Cedar this is built in ("forbid overrides permit, default deny"). In Rego we had to write the convention ourselves (`count(permit) > 0; count(forbid) == 0`).

**Where they differ (confirmed)**
- **Fail-closed on bad input.** With `attempts: "3"` (string) under the `after_n` disclosure dial:
  - **OPA allowed the answer reveal.** Rego orders mixed types, so `"3" >= 3` is true.
  - **Cedar denied.** The type error skips the policy, and with no permit left the result is default deny.
  - With a schema, Cedar rejects the request before evaluation.
  - This is the flagship homework-integrity dial (§8.1), so this is the concrete form of the plan's "verifiability beats expressiveness".
- **Output shape.** Cedar answers only ALLOW/DENY (+ reasons + errors) per (principal, action, resource). A directive such as HINT_ONLY must be **derived by our code**, e.g. by asking RevealAnswer? / GiveHint? in turn. Rego can return a structured object (`{"directive": "HINT_ONLY", "constraints": …}`) in one query. With Cedar, more of the directive logic lands in our profile compiler and orchestrator.
- **Static checking.** `cedar validate` type-checks policies against a schema (it passed here; a typo in an attribute would fail). `opa check --strict` catches syntax and unused variables but did not, and cannot without a JSON schema, catch the type confusion above.

**Not established**
- Latency (in-process).
- Behaviour with hundreds of policies.
- Cedar's `decimal` extension for the reading-level "grade band ± tolerance" dial.
- Whether symcc can prove properties like "no teacher profile can exceed network bounds".

## 4. Licence and distribution
- **Cedar:** Apache-2.0 (repo LICENSE and crate metadata). Commercial use and redistribution on a customer-owned appliance are permitted. Conditions: keep the licence and NOTICE files, state any changes, and observe the patent-termination clause.
- **OPA:** Apache-2.0, same obligations.
- **Transitive crates/Go modules:** not audited. Run `cargo about` / `go-licenses` before shipping.
- **Fit with plan:** permissive, consistent with §6.5's licence preference.
- **Unresolved legal questions:** none identified.

## 5. Setup and prerequisites
- **OPA:** `brew install opa` installs 1.23.0 (bottle, about 13 MB download).
- **Cedar:**
  - `brew install rust` installs Rust 1.100.1 and pulls in LLVM 23.1.7 (1.9 GB) plus Rust itself (343 MB).
  - Then `cargo install cedar-policy-cli --version 4.15.0 --locked` builds it in about 4 min on M2 Pro: a 15.7 MB binary in `~/.cargo/bin`, plus a 166 MB crates cache.
  - On the appliance, Cedar would be linked as a Rust library (or via bindings), not built from source on site. The CLI is used here only for testing.
- **Install gotcha:** the first `brew install rust opa` exited 0 but left Rust uninstalled, which a piped `tail` hid. Re-running `brew install rust` succeeded.
- **Disk:** about 2.5 GB used in total; about 12 GB free afterwards.

## 6. Minimal experiment or verification
Evidence is in `experiments/policy-engine/`. Run instructions are in its README.

| # | Hypothesis | Result |
|---|---|---|
| P1 | The same 16 cases give the same decisions on both engines | **15/16.** One divergence (P3) |
| P2 | Decisions are reproducible | Confirmed: identical output across 3 repeats on both |
| P3 | Both fail closed on missing, ill-typed or unknown input | **Cedar yes; OPA no for the ill-typed case** (allowed). Missing attribute and unknown action: both deny |
| P4 | Network bounds cannot be exceeded by a teacher profile | Confirmed on both (calculator and disclosure cases) |
| P5 | Session override expires | Confirmed on both (epoch-second comparison) |
| P6 | Policies can be statically checked | Cedar schema validation passed; schema request validation rejected all 3 malformed requests. OPA `check --strict` passed |
| P7 | An OPA guard fixes P3 | Confirmed ad hoc (`is_number(...)` → deny). Not in the shipped Rego, so the default result stays visible |

Commands, versions and environment are recorded in `experiments/policy-engine/README.md`. Outputs:
- `results-2026-12-08.txt`
- `results-cedar-schema-2026-12-08.txt`

**Not run:**
- in-process latency
- a large policy set
- symcc formal analysis
- a real profile compiler (policies are hand-written stand-ins)
- the Cedar decimal extension

## 7. Integration boundary
- **Where it runs:** on the appliance (§9), synchronously at step 2, every request.
- **Upstream:**
  - classifier output (concept, intent, parse confidence)
  - session context, held in memory only (no learner state, §6.2)
  - the compiled policy pack for the profile ID in the request (§8.6 API contract)
- **Downstream:** the directive + constraint set goes to the solver, retrieval and prompt compiler. The decision and its reasons, plus the profile version hash and policy-pack version, go to the audit record (Invariant 1).
- **Proposed shape, not approved:**
  - The profile compiler emits a signed, versioned policy pack.
  - The orchestrator builds one request per candidate action with a **schema-validated** context and composes the answers into a directive.
  - An engine error or rejected request is treated as deny and logged.
- **Custom logic still needed:**
  - the compiler
  - the directive composer
  - the schema as a versioned artifact
  - the authority-layer conventions
  - mapping reasons into the audit record
- **Security:** never let request data reach the engine unvalidated. In Rego, every comparison needs an explicit type guard; in Cedar, use `--schema` / validated requests.

## 8. Alternatives and decision gate
- **Candidates:** Cedar (leading) and OPA/Rego (alternate), per §9.
- **Evidence so far:** the two are equivalent on well-formed requests. Cedar is safer by default on malformed input and statically checkable. OPA is more expressive (structured output) and ships as one binary.
- **Gate:** Stage 2 (§10, §12). **No selection made.**

## 9. Open questions and blockers
1. **Who composes the directive?** Is it Cedar's per-action allow/deny plus our composer, or a structured-output engine? That decides how much logic sits in Build item 3 vs the engine. → Architecture, Stage 2.
2. **Formal guarantees:** should Stage 2 require a symcc proof that no profile can exceed network bounds? Not tried. → Stage 2 spike.
3. **Embedding:** Cedar as a Rust library is the natural route. What language is the orchestrator? This also decides `cedarpy` (lagging, third-party) vs native. → Architecture.
4. **Latency and scale** with a realistic policy pack. Not measured. → Run once a compiler draft exists.

## Completion check
- [x] Requirement mapped
- [x] Official sources and version recorded
- [x] Licence reviewed or flagged
- [x] Relevant evidence recorded (or explicit blocker)
- [x] Integration boundary documented
- [x] Checklist updated
