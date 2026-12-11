# Open questions

Raised during discovery. None are decisions. Owner = who must resolve it.

| # | Question | Raised from | Affects | Owner | Status |
|---|---|---|---|---|---|
| 1 | Which school system and branch is the pilot target? Its adopted framework (plan §8.5 suggests Cambridge Primary for most premium networks) and textbooks depend on it. | Plan §8.5 | Curriculum frameworks, Reference textbooks | Plan author | Open, blocks rows 9–10 |
| 2 | Market Strategy and Operating Model documents are cited by the plan but not available. Needed? | Plan §1, §9 | Hardware (reseller), Study items | Plan author | Open |
| 3 | Local machine is M2 Pro / 16 GB vs 24 GB reference. Is local indicative testing acceptable, or should model experiments wait for reference hardware or a cloud Mac? | research/environment.md | Generator, Safety floor, Runtime | User | Open |
| 4 | SymPy has no step-by-step output, yet §6.2 says the solver returns "verified steps, in the selected method". Is per-method step generation part of Build item 8 (method registry) or a separate internal component? | research/sympy §9 | Solver, method registry | Plan author | Open |
| 5 | Word problems ("Ali has 3/4 of a pizza and eats half") must become an expression before the solver runs. The plan says the classifier extracts intent/concept and the model "never calculates", but not who translates words into the expression. If a model does it, a misreading yields a confidently wrong "verified" answer. Who owns this step, and how is it checked? | research/sympy, plan §2, §6.2 | Classifier, parser, solver | Plan author | Open |
| 6 | Maths hand-off from the phone: send MathJSON (needs Compute Engine in the PWA, ~2.8 MB gz) or LaTeX parsed on the appliance (Compute Engine unsupported on Node <26, or our own parser)? | research/mathlive §7 | Client payload, parser, solver | Architecture review | Open |
| 7 | Typing `/` and space produced wrong structure (1/2+1/3 → 1/(2+1/3); 1 1/2 → 11/2). Should the Tier 2 keypad replace typed `/` and space with dedicated fraction and mixed-number keys? | research/mathlive §3 | Build item 10 keypad | Plan author | Open |
| 8 | Cedar returns only allow/deny per action; the plan's rule engine emits a directive + constraint set. Do we compose directives from per-action Cedar answers in our own code, or need an engine with structured output (OPA)? | research/policy-engine §9 | Build item 3 profile compiler, orchestrator | Architecture review | Open, Stage 2 |
| 9 | OPA allowed an answer reveal when `attempts` arrived as a string (Rego mixed-type ordering). Should schema-validated requests be mandatory for the rule engine whichever engine is chosen? | research/policy-engine §3 | Rule engine, audit | Architecture review | Open |
