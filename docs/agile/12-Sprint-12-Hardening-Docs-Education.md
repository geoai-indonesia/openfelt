# Sprint 12 — Hardening, Docs, Education & Release

**Epic:** EP-10 Hardening, Docs & Education · **PRD:** §8, §11 · **Lanes:** all
**Sprint Goal:** Ship v1.0 — meet the performance/security/accessibility budgets, complete the architecture and contributor docs, deliver the guided lab exercises and sample datasets, and provide a one-command production deploy.
**Demo script:** Run the perf suite (load/latency/ingest budgets green) → run the security checks → tab through the editor with a keyboard + screen reader → open the docs site (architecture, ADRs, API, OFSL grammar) → complete a lab ("add a new drawing tool") end-to-end → `helm install` (or compose) brings up a production-style deployment.

> Note: hardening, docs, and accessibility are **continuous** across all sprints (they appear in every DoD). This sprint formalizes and gap-fills them for release.

---

## OF-S12-1 — Performance & scale hardening `5` `prio:P0` `lane:platform` `type:chore`
**Story:** As an operator, I want the platform to meet its performance budgets under load so the experience holds at scale. (PRD §8)

**Acceptance criteria**
- Automated perf suite verifies: viewer load < 2 s, pan/zoom ~60 fps on tiled layers, realtime propagation < 300 ms median, async ingest of 500 MB without UI block.
- Horizontal scaling validated for API, tiler, and realtime (shard by map ID); tile CDN caching effective; load test documented.
**Technical spec:** k6/Gatling load tests; profiling + fixes for hotspots; autoscaling config; cache tuning.
**Sub-tasks:** perf test harness · load tests · profiling/fixes · scaling/cache config.
**Depends on:** S4, S8 **DoD:** master §4.5 + perf gate.

---

## OF-S12-2 — Security & privacy hardening `5` `prio:P0` `lane:platform` `type:chore`
**Story:** As an operator, I want the platform to pass a security review so user data and the system are safe. (PRD §8)

**Acceptance criteria**
- OWASP Top-10 review passed; row-level authz verified on every map/dataset path; ingest workers sandboxed; SSRF protections on all URL ingest; scoped/expiring tokens; rate limits in place.
- Privacy: user data export + delete (GDPR-style); third-party attribution preserved.
**Technical spec:** Automated security scanning (SAST/dep-audit) in CI; authz test matrix; pen-test checklist; data export/delete jobs.
**Sub-tasks:** authz test matrix · SAST/dep scanning · SSRF/sandbox audit · data export/delete · attribution audit.
**Depends on:** S8, S9, S11 **DoD:** master §4.5 + security gate.

---

## OF-S12-3 — Accessibility & i18n `3` `prio:P0` `lane:ux` `type:chore`
**Story:** As any user, I want the app to be accessible and localizable so it serves everyone (and meets the education mandate). (PRD §8)

**Acceptance criteria**
- WCAG 2.1 AA: keyboard navigation for all controls, screen-reader labels, AA contrast in chrome and default palettes; colorblind-safe data ramps.
- UTF-8 throughout; unit toggle (metric/imperial); UI strings externalized for translation.
**Technical spec:** axe/Lighthouse a11y CI; focus management for panels/dialogs/map; i18n framework + string extraction.
**Sub-tasks:** keyboard nav + focus mgmt · SR labels · contrast/colorblind audit · i18n framework + extraction · unit toggle.
**Depends on:** all UI sprints **DoD:** master §4.5 + a11y gate.

---

## OF-S12-4 — Observability & deploy `3` `prio:P0` `lane:platform` `type:chore`
**Story:** As an operator, I want logs, metrics, traces, and a one-command production deploy so I can run and debug OpenFelt. (PRD §8)

**Acceptance criteria**
- Structured logs, request tracing, job metrics, health/readiness endpoints per service; basic dashboards/alerts.
- Production deploy via Helm/Kubernetes (and the compose path for self-host) documented; one-command bring-up validated.
**Technical spec:** OpenTelemetry instrumentation; Prometheus/Grafana stubs; Helm charts; runbook.
**Sub-tasks:** logging/tracing/metrics · health endpoints · Helm charts · deploy docs/runbook.
**Depends on:** S1 **DoD:** master §4.5.

---

## OF-S12-5 — Docs, ADRs, API & OFSL reference `3` `prio:P0` `lane:ux` `type:chore`
**Story:** As a contributor/student, I want comprehensive docs so the codebase is itself a learning artifact. (PRD §11)

**Acceptance criteria**
- Docs site covers: architecture overview, all ADRs (stack, CRDT boundary, tiling), per-subsystem READMEs, OpenAPI reference, and the OFSL grammar reference.
- README brings up the full stack in < 30 min with seed data; CONTRIBUTING, CODE_OF_CONDUCT, license, and good-first-issue labels in place.
**Technical spec:** Docs site (Docusaurus/MkDocs); generated API + grammar docs; architecture diagrams.
**Sub-tasks:** docs site · architecture + ADR docs · subsystem READMEs · API/OFSL reference · contributor docs.
**Depends on:** all **DoD:** master §4.5.

---

## OF-S12-6 — Guided lab exercises & sample datasets `5` `prio:P0` `lane:ux` `type:feature`
**Story:** As an instructor, I want assignable, auto-gradable labs with sample data so students can extend a subsystem. (PRD §11)

**Acceptance criteria**
- A set of labs, each with: learning objectives, the files involved, step-by-step guidance, and acceptance tests. Minimum set: "add a new drawing tool," "implement a quantile classifier," "write a spatial filter," "add a new ingest format," "extend the style language."
- Clearly-licensed open sample datasets ship so labs are reproducible without sourcing data.
**Design spec:** Lab docs follow a consistent template; each links to the relevant subsystem README and tests.
**Technical spec:** Labs as docs + starter branches/stubs + test suites that gate completion; sample datasets in the seed/repo with license notes.
**Sub-tasks:** lab template · 5 labs authored · auto-grading tests · sample dataset pack + licensing.
**Depends on:** OF-S12-5 **DoD:** master §4.5.

---

### Sprint 12 exit criteria
v1.0 release: performance, security, and accessibility budgets met and CI-enforced; full observability and one-command production deploy; complete docs (architecture, ADRs, API, OFSL); guided labs and sample datasets delivered. OpenFelt is shippable and teachable — the open-source educational goal is achieved.
