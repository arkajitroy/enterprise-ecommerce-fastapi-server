# Agent Workflow

How to drive an AI coding agent through this blueprint without drift.

## 1. Principles
1. **One phase at a time, one work package at a time.**
2. The agent reads docs; the docs are the contract. If the doc and the agent's instinct disagree, the doc wins (or ask).
3. Shared foundations (core, shared, database config, container) are changed only in Phase 01 or when a phase says so.
4. Never run two agents on overlapping files. Safe parallelism: different **modules** after Phase 01 — but only where the dependency graph allows (e.g., Phase 12–15 in R2).

## 2. Session kickoff prompt (copy/paste)

```
You are implementing Phase {NN} of the e-commerce backend.

Read, in order:
1. AGENTS.md
2. docs/blueprint/01-architecture/03-dependency-and-module-rules.md
3. docs/blueprint/02-standards/coding-standards.md
4. docs/blueprint/02-standards/api-conventions.md
5. docs/blueprint/03-release-1-mvp/phase-{NN}-{slug}.md   (and every file it links to)

Then:
- Verify the phase prerequisites are satisfied in the codebase.
- Implement work packages in order. After each: run `make check`, tick the checkbox in the phase file, commit as `feat(<module>): ... [P{NN}-WP{n}]`.
- Do not implement anything listed under "Out of scope".
- If anything is ambiguous, stop and ask me. Do not invent architecture.
- At the end, output: what was built, what tests were added, any deviations (with ADR entries), and open questions.
```

## 3. Per-work-package loop
1. Read the WP; list files to create/modify; confirm they're inside the module(s) the phase allows.
2. Write **tests first** for domain rules/use cases where practical.
3. Implement. Keep routers thin.
4. Migration (if schema) → review autogenerate → test upgrade/downgrade.
5. `make check` must be green. Fix, don't skip/ignore.
6. Tick the WP box, update `route-inventory.md` if routes changed.

## 4. Review checklist (use for every PR, human or agent)
- [ ] No business logic in routers
- [ ] Authorization in use case + ownership checks
- [ ] No cross-module imports except `contracts`
- [ ] Domain free of framework imports
- [ ] Money/time rules followed
- [ ] Migration present, named, reversible
- [ ] Idempotency / concurrency recipe used where required
- [ ] Error codes added to the phase's catalog and handled
- [ ] Tests: unit + integration + API; critical scenarios from the phase covered
- [ ] No secrets/PII in logs; timeouts on external calls
- [ ] OpenAPI summary/tags/response models present

## 5. When the agent is blocked
Write a short entry under **Open questions** at the bottom of the phase file: what, why it blocks, options, recommended option. Then stop and ask the human.

## 6. Prompts for common follow-ups
- **Review pass:** "Review Phase {NN} against its Definition of Done and the review checklist in agent-workflow.md. List gaps only; do not change code yet."
- **Fix pass:** "Fix gaps 1–N from your review, one commit each."
- **Phase wrap-up:** "Update the tracker in 00-MASTER-PLAN.md, append any new ADRs, and summarize new endpoints."
- **Boundary audit:** "Run `uv run lint-imports` and explain any cross-module dependency not in 05-domain-map.md."

## 7. Context hygiene
Start a **fresh agent session per phase** (or per large WP). Re-reading the docs is cheaper than debugging drift from a long, stale session.
