# Using Opus 4.8 in your terminal against this repo

This repo is set up so a CLI coding agent (Claude Code, running Opus 4.8) has full, persistent project context. Here's how to get the most out of it.

## 1. One-time setup
1. Put this `openfelt/` folder under version control: `git init && git add . && git commit -m "docs: project context"`.
2. Open a terminal **in the repo root** (the folder containing `CLAUDE.md`).
3. Start the CLI agent from that directory. It automatically loads `CLAUDE.md` as context every session — that's why the file lives at the root.

## 2. How context flows
- **`CLAUDE.md`** (root) is loaded automatically on every run. It's intentionally lean: overview, the architecture rules the agent must not break, conventions, the task loop, and guardrails.
- The **big specs** (`docs/PRD.md`, `docs/agile/*`) are **not** auto-loaded — that would waste the context window. Instead `CLAUDE.md` tells the agent to open the relevant sprint file on demand. Ask it to: _"Read docs/agile/03-Sprint-3-Ingest-Core.md and implement OF-S3-2."_
- **`docs/PROGRESS.md`** is the memory between sessions. The agent reads it at the start and updates it at the end, so the next session knows what's done and what's next.

## 3. Optional: force-import key docs
Claude Code supports importing files into context with `@path` inside `CLAUDE.md`. If you want a doc always in context, add a line such as:

```
@docs/agile/00-Master-Agile-Plan.md
```

Use sparingly — only for docs you want loaded every single session. The master plan is the best candidate if you find the agent forgetting conventions; otherwise leave on-demand reading as the default.

## 4. A good working rhythm
1. Start a session: _"Read docs/PROGRESS.md and tell me the next task."_
2. Scope it: _"Read the sprint file for that story and propose a plan."_ (Use the agent's plan/permission mode if available.)
3. Build: let it implement the vertical slice, run tests, and meet the DoD in the master plan §4.5.
4. Close the loop: _"Update docs/PROGRESS.md and add an ADR if we made an architectural decision."_
5. Commit with the story ID: `feat(scope): OF-S{n}-{m} ...`.

## 5. Keep context healthy
- After scaffolding in Sprint 1, fill in the **Commands** section of `CLAUDE.md` (install/lint/test/migrate/seed) so the agent uses the real commands.
- When an architectural decision is made, add an **ADR** in `docs/adr/` and a one-liner in `PROGRESS.md`. The agent reads these.
- If you change a spec, say so explicitly — the agent treats `docs/` as canonical and will follow it.
- Consider nested `CLAUDE.md` files inside `apps/web`, `apps/api`, `apps/worker` later, with module-specific notes; Claude Code merges nested context with the root file.

## 6. Guardrails the agent already knows (from CLAUDE.md §10)
Clean-room only (no copying Felt); never put dataset geometry in the CRDT; tile large layers; SSRF-protect URL ingest; sandbox file parsing; authz on every route/socket; no done-with-failing-tests. You don't need to repeat these each session — they're in `CLAUDE.md`.
