# Technical discovery checklist

All items begin unchecked. These are proposed discovery tasks derived from the build plan, not new product requirements. Complete an item only when its evidence is recorded using COMPONENT_TEMPLATE.md. Use `Blocked: ...` where necessary.

## Setup
- [x] Add or locate original build plan and kickoff transcript. — Build plan in `references/` (hash in `references/README.md`). Transcript not needed per user, 2026-12-08.
- [x] Create research and experiments folders as needed. — `research/`, `experiments/`, `architecture/`, `decisions/`, `references/` (git-ignored).
- [x] Record local development environment and hardware. — `research/environment.md`.

## External components — §9, pp. 31–32
- [x] **Policy engine:** Cedar (leading) and OPA/Rego (alternate). Evaluate identical allow/deny cases; document policy inputs, outputs and reproducibility. Final choice at Stage 2; custom profile-to-policy compiler remains internal. — `research/policy-engine/README.md`, evidence in `experiments/policy-engine/` (cedar-policy-cli 4.15.0, OPA 1.23.0, both Apache-2.0). 15/16 identical cases agree, all reproducible ×3; with a string `attempts`, OPA fails open (reveals answer) while Cedar denies. No selection (Stage 2). Open: directive composition, symcc proofs, latency.
- [ ] **Generator:** shortlist open-weight candidates across §6.5 classes (~4B, ~8B, ~12–14B dense and ~30B MoE/~3B active), at 4-bit quantisation; record licences, weight hashes, local requirements and sample explanations. Hosted reference is a benchmark only. Selection at G0.
- [ ] **Safety floor:** Qwen3Guard family; Llama Guard 4 as lab reference. Record verdicts, streaming support and sample classification results. Recall is primary. ShieldGemma 2 is excluded.
- [ ] **Inference runtime:** MLX-class versus llama.cpp-class. Run the same compatible model where feasible; record setup, latency and memory with test conditions. Selection at G0.
- [x] **Deterministic maths:** SymPy. Test exact fractions, equations and symbolic results; document what school-specific steps require custom logic. — `research/sympy/README.md`, evidence `experiments/sympy/results-2026-12-08.txt` (SymPy 1.14.0, BSD-3). Key gap: no step-by-step output; method steps are fully custom. Open: steps ownership, 1.15 pin, breadth test vs conformance prompts.
- [x] **Maths expression input:** MathLive or equivalent. Test rendering, editing and exported expressions in a minimal client; parser and ambiguity handling remain internal. — `research/mathlive/README.md`, evidence in `experiments/mathlive/` (MathLive 0.111.4 + Compute Engine 0.214.0, MIT). Key findings: typing `1/2+1/3` yields 1/(2+1/3); `1 1/2` yields 11/2; ~6.9 MB page weight. Open: Android phone test, hand-off format, transitive/font licences.
- [ ] **Retrieval:** identify embedded vector-store candidates; test grade-tier filtering followed by semantic retrieval with synthetic or permitted content. No separate database server. Record embedding choice as unresolved unless approved.
- [ ] **Retrieval corpus:** collect Illustrative Mathematics K–5, Open Up Resources 6–8 and OpenSciEd sources; verify CC BY 4.0 applicability, attribution and actual downloadable assets. Record English-content gap; exclude restricted material.
- [ ] **Curriculum frameworks:** identify the target school's adopted framework; record scope and sequence sources. Hand-encoding the concept graph remains internal. Block if target school is unknown.
- [ ] **Reference textbooks:** identify target-school books for human reference only. Never ingest them into retrieval; record missing school information as a blocker.
- [ ] **Audit storage:** research append-only storage with hash chaining; demonstrate tamper detection with synthetic events. Root anchoring and identity mapping remain internal.
- [ ] **Artifact signing and update plumbing:** research standard signing tools; demonstrate signature verification and rejection of a modified test artifact. Staged rollout logic remains internal.
- [ ] **Relay:** research standard outbound tunnels; document encrypted traffic flow, Pakistan hosting requirement and no relay decryption keys. No production network deployment.
- [ ] **Question-bank packaging:** inspect QTI format and a minimal sample package. Packaging only, not test administration.
- [ ] **Hardware:** verify actual availability and specifications of §6.8 candidates; record memory, GPU, pricing evidence and benchmark dependencies. Mac mini M5 Pro is subject to G0; no purchases.

## Study — §9, pp. 32–33 (not integration)
- [ ] Khanmigo: answer-disclosure behaviour, teacher view and interaction/adoption patterns.
- [ ] Gemini for Education: age filters and limits of granular school controls.
- [ ] ALEKS: stateful prerequisite sequencing and why the plan rejects it.

## Consolidation
- [ ] Produce an architecture map showing external components, custom logic, data flow and deployment locations.
- [ ] Record interface contracts as proposed or unresolved; do not invent approved contracts.
- [ ] Summarize compatibility, licensing, risks and remaining gaps.
- [ ] Prepare G0 candidate matrix and benchmark prerequisites from §10; do not mark G0 passed using local experiments.
- [ ] Review research with collaborator before committing to technology selections.
