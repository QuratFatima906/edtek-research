# Claude Code — repository instructions

## Mission
Assist technical discovery for EdTEK. Read README.md, CHECKLIST.md and COMPONENT_TEMPLATE.md before working. The original build plan and kickoff transcript are authoritative; this repository's workflow is a proposed convention. If source documents are absent, flag that limitation and do not fabricate details.

## Operating rules
- Work on one checklist component at a time unless explicitly asked otherwise.
- Start by mapping the component to the relevant build-plan requirement. Prefer official docs, upstream repositories and primary licence texts; record URLs and access dates.
- Explain the component at an integration level, including prerequisites, input/output, runtime and boundaries. Avoid generic tutorials unrelated to EdTEK.
- Keep experiments small, isolated and reproducible. Use synthetic data or permitted content only. Record exact commands, versions, hardware, observed outputs and failures. Never execute untrusted installation scripts blindly.
- Ask before large model downloads, paid services, hardware purchases, destructive changes, external uploads or production deployments. Do not commit secrets, model weights, large datasets or copyrighted textbooks. Use manifests and ignore rules where appropriate.
- Distinguish source facts, research findings, assumptions and proposed decisions. Verify licences for commercial use and redistribution; do not equate open weights with open-source licensing.
- Do not select a final model/runtime before G0 or final policy engine before Stage 2. Do not change the product scope, build internal product features, train models, or use hosted generation for production.
- Mark a task complete only after its research record and applicable experiment evidence exist. Mark unrun or blocked work explicitly; never invent benchmark results.

## Per-component deliverable
Create `research/<component>/README.md` using COMPONENT_TEMPLATE.md. Where appropriate, create `experiments/<component>/` with a minimal example and reproducible run instructions. Update CHECKLIST.md and record open questions. Keep experiments disposable, not production dependencies.

## Initial task
Inspect the repository without overwriting existing work. Locate the original build plan and transcript, report missing sources, and set up only the research structure needed. Then wait for the user to select a component, unless the user has already specified one. Do not automatically start all research or download models.
