# EdTEK — Technical Discovery Workspace

## Purpose
Collect, understand and evaluate externally sourced components identified in the EdTEK build plan before assembling the product. Maintain reproducible experiments and evidence of how each component fits into the proposed architecture. This is a research repository, not the production application.

## Source of truth
- EdTEK build plan, dated November 18, 2026: §9 (pages 31–33), §6.5 (models), §6.8 (hardware), §8.5 (content), §10 (roadmap).
- Kickoff transcript: collect components we do not need to build, then determine how they fit together and prepare an overall architecture diagram.
- Add the original documents to `references/` if available and authorized. Do not reconstruct missing requirements from assumptions.

## Scope
Research the 15 Buy / Adopt rows in §9, including software, models, content, standards and hardware. Study the three competitor products separately. For each component, collect official sources, version, licence and redistribution conditions, interfaces, limitations, integration boundaries and reproducible evidence where applicable. Record alternatives only as candidates, not approved decisions.

## Non-goals
No production frontend/backend, custom model training, hardware purchasing, deployment to schools, or implementation of the 13 internal product components in §9. No real student data. Stage 0A specifies no product code; Stage 0B permits a disposable benchmark harness. Discovery experiments do not constitute formal G0 approval.

## Proposed layout
```text
README.md
CLAUDE.md
CHECKLIST.md
COMPONENT_TEMPLATE.md
references/                 # Original documents, if authorized
research/<component>/README.md
experiments/<component>/     # Isolated, disposable examples
architecture/               # Component map and interfaces
decisions/                  # Open questions and decision records
```

## Workflow
Read the relevant requirement; locate official documentation and upstream repository; record exact version and licence; learn the minimum needed to integrate; run a small experiment if applicable; document actual results and gaps; update the checklist. For content and hardware, use source/licence/specification verification rather than forcing a code experiment. Mark blocked work explicitly. Do not claim that unrun tests passed.

## Completion
Each adopt row has a research record, evidence or an explicit blocker, and an integration boundary. The architecture map distinguishes external components from custom product logic. Unresolved selections are recorded with the relevant decision gate. Formal G0 testing remains separate and requires agreed thresholds and target hardware.
