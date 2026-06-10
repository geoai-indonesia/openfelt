# OpenFelt — Master Agile Plan & Sprint Backlog

**Companion to:** [`../PRD.md`](../PRD.md)
**Purpose:** Translate the PRD into an agile delivery plan — epics, stories, design specs, and technical specs — ready to import into Jira or Linear.
**Audience:** Engineers, designers, QA, and the PM/EM running the board.
**Version:** 1.0 · **Last updated:** 7 June 2026

> Read this file first. It defines the conventions every per-sprint file (`01-*.md` … `12-*.md`) follows, plus the epic map, dependency graph, and the field schema for porting to Jira/Linear. Sprints are a **logical sequence**, not a fixed calendar — team size and duration are intentionally uncapped, so treat sprint boundaries as dependency-ordered batches you can parallelize or resize.

---

## 1. Agile operating model

We run **Scrum-flavored iterative delivery** with a continuously refined backlog. Each sprint has a single, demoable **Sprint Goal**; everything in the sprint exists to serve that goal. Work flows Epic → Story → Task. Stories are vertical slices (UI + API + data) that deliver observable value and can be demoed; tasks are the engineering/design subdivisions of a story.

**Ceremonies.** Backlog refinement (continuous), sprint planning (commit to goal + stories), daily sync, sprint review/demo (against the Sprint Goal's demo script), retrospective. Designers work **one step ahead** of engineering: the design spec for a story is `Ready` before the story enters a sprint (see Definition of Ready).

**Workstreams.** To parallelize without a fixed headcount, organize around five swimlanes that map to labels: **Platform/Infra**, **Geo-Data** (ingest, tiling, PostGIS), **Map Client** (MapLibre, rendering, drawing), **Collab** (CRDT, presence, comments), and **Product UX** (design system, panels, flows). Most sprints touch several lanes; the dependency graph (§6) shows what must land before what.

---

## 2. Epic map

| Epic ID | Epic | PRD ref | Primary sprints |
|---|---|---|---|
| **EP-0** | Platform Foundations | §4, §5.1 | S1, S2 |
| **EP-1** | Data Ingest ("Upload Anything") | §5.2 | S3, S9 |
| **EP-2** | Layers & Rendering | §5.3 | S4 |
| **EP-3** | Styling | §5.4 | S6, S9 |
| **EP-4** | Drawing & Annotation | §5.5 | S7 |
| **EP-5** | Data Table & Spatial Analysis | §5.6 | S5, S10 |
| **EP-6** | Real-time Collaboration | §5.7 | S8 |
| **EP-7** | Comments | §5.8 | S8 |
| **EP-8** | Sharing, Permissions & Publishing | §5.9 | S8, S11 |
| **EP-9** | Public API & Extensibility | §5.10 | S11 |
| **EP-10** | Hardening, Docs & Education | §8, §11 | S12 (continuous) |

---

## 3. Sprint sequence at a glance

| Sprint | Theme | Goal (demoable outcome) | Epics |
|---|---|---|---|
| **S1** | Foundations I | Stand up the stack; sign in; create/open a blank map | EP-0 |
| **S2** | Foundations II | Map shell with basemaps, persistent viewport, dashboard | EP-0 |
| **S3** | Ingest core | Drop a Shapefile/GeoJSON/CSV/KML → styled layer appears | EP-1 |
| **S4** | Layers & tiles | Layer stack, MVT tiling, legend, large-layer performance | EP-2 |
| **S5** | Table & filters | Attribute table with sort/search/filter driving the map | EP-5 |
| **S6** | Styling | Preset styling (categorical/graduated/heatmap) + auto-style | EP-3 |
| **S7** | Drawing | Point/line/polygon/circle/text tools with measurement + undo | EP-4 |
| **S8** | Collaboration | Multiplayer presence + concurrent edit; comments; viewer link | EP-6, EP-7, EP-8 |
| **S9** | Breadth | URL/Esri/WMS/WFS ingest, raster→COG, advanced style language | EP-1, EP-3 |
| **S10** | Analysis | Buffer, spatial join, filter-by-shape, summary stats | EP-5 |
| **S11** | API & publish | REST API + tokens, exports, embeds, sharing roles complete | EP-9, EP-8 |
| **S12** | Hardening | Perf, security, a11y, observability, docs, labs, 1-cmd deploy | EP-10 |

---

## 4. Backlog conventions (read before porting to Jira/Linear)

### 4.1 Issue hierarchy
**Epic → Story → Sub-task.** Each per-sprint file lists Stories with a stable ID (`OF-S{sprint}-{n}`) you can keep as the external reference when importing. Stories carry: user story, acceptance criteria, design spec, technical spec, sub-tasks, story points, dependencies, and Definition of Done checklist.

### 4.2 Story-point scale
Modified Fibonacci, **relative effort + uncertainty** (not time): `1` trivial, `2` small, `3` standard, `5` substantial, `8` large/uncertain (consider splitting), `13` epic-sized (must be split before commit). Spikes are time-boxed and pointed separately.

### 4.3 Labels (apply on import)
Swimlane: `lane:platform`, `lane:geodata`, `lane:client`, `lane:collab`, `lane:ux`. Type: `type:feature`, `type:spike`, `type:chore`, `type:bug`, `type:design`. Priority mirrors the PRD: `prio:P0`, `prio:P1`, `prio:P2`. Plus `needs-design`, `needs-api-contract`, `good-first-issue` (for the education goal).

### 4.4 Definition of Ready (DoR) — a story may enter a sprint only when:
It has a clear user story and testable acceptance criteria; the design spec is attached and reviewed (or it's explicitly back-end-only); the API contract is drafted for any new endpoint; dependencies are resolved or scheduled earlier; and it's estimated and small enough to finish in one sprint.

### 4.5 Definition of Done (DoD) — applies to every story:
Code reviewed and merged behind a feature flag if risky; unit + integration tests passing with coverage gate held; design QA signed off against the spec (states, responsive, a11y contrast); API documented in OpenAPI; telemetry/logs added; docs/ADR updated if architecture changed; demoable on a shared environment; no new P0/P1 bugs.

### 4.6 Jira/Linear field mapping (for CSV/API import)
| Doc field | Jira | Linear |
|---|---|---|
| Story ID | External ID / Summary prefix | Identifier / Title prefix |
| Epic | Epic Link | Project or Parent issue |
| Story points | Story Points | Estimate |
| Priority `Pn` | Priority | Priority |
| Labels | Labels | Labels |
| Acceptance criteria | Description (AC section) | Description (AC section) |
| Sub-tasks | Sub-tasks | Sub-issues |
| Dependencies | "is blocked by" link | "blocked by" relation |

> Tip: keep the `OF-S{n}-{m}` IDs in the issue title or an external-ID field so these markdown files remain the human-readable source of truth after import.

---

## 5. Design system & visual direction (applies across all sprints)

The product's visual language is **calm, content-first, and map-forward** — the map is the hero; chrome recedes. Designers should establish these foundations in S1–S2 and every later story inherits them.

**Layout grammar.** A full-bleed map canvas with floating, translucent panels rather than heavy docked frames: a **left panel** (Legend / Layers), a **top toolbar** (logo, upload, draw tools, basemap, share, presence avatars), a **right contextual panel** (Style editor / Comments) that opens on selection, and a **bottom sheet** (Table view) that slides up. Panels use subtle elevation/blur over the map, generous padding, and a single accent color for interactive affordances.

**Tone & type.** Neutral grayscale UI so data colors pop; one humanist sans for UI; tabular numerals in the table; clear empty states ("Drop a file or paste a URL to begin"). Motion is quick and functional (panel slide, fly-to easing on the map), never decorative-heavy.

**Color & data viz.** UI palette must hit WCAG 2.1 AA contrast; default data ramps must be **colorblind-safe** (e.g., viridis/cividis families) and categorical palettes capped at a perceptually distinct set with an "other" bucket. Every styling control previews live on the map.

**Interaction principles.** Direct manipulation (drag vertices, drag legend to reorder), optimistic UI with autosave, non-blocking async (progress for ingest/analysis), and multiplayer awareness everywhere (cursors, selection halos, presence). Each per-sprint story's **Design spec** section refines these principles for that feature; this section is the shared baseline so we don't repeat it.

---

## 6. Dependency graph (build order)

```
S1 Foundations ─► S2 Map shell ─► S3 Ingest ─► S4 Layers/Tiles ─┬─► S5 Table/Filter
                                                                 ├─► S6 Styling
                                                                 └─► S7 Drawing
S2 + S4 ───────────────────────────────────────────────────────► S8 Collaboration
S3 ───────────────────────────────────────────────────────────► S9 Breadth ingest
S5 ───────────────────────────────────────────────────────────► S10 Analysis
S4 + S8 ───────────────────────────────────────────────────────► S11 API & publish
all ───────────────────────────────────────────────────────────► S12 Hardening (runs continuously, formalized at end)
```

Hard rule from the PRD (§5.7): the **CRDT boundary** must be decided in an S2/S8 spike before collaboration work — collaborative document state (layers, styles, drawings, viewport, comments) lives in the CRDT; bulk feature geometry stays in PostGIS/tiles, referenced by ID. Do not let geometry leak into the CRDT.

---

## 7. Cross-cutting "Definition of Done" gates per epic

Performance budgets (PRD §8) are acceptance gates, not afterthoughts: viewer load < 2 s, pan/zoom ~60 fps on tiled layers, realtime propagation < 300 ms median, async ingest of 500 MB without UI block. Security gates: row-level authz on every map/dataset, sandboxed ingest workers, SSRF protection on URL ingest, scoped/expiring share tokens. Accessibility gates: keyboard paths and AA contrast on all new UI. These appear in each relevant sprint's DoD and should be encoded as automated checks where possible.

---

## 8. Risk register (carried from PRD §13, tracked on the board)

Large-data performance (mitigate with mandatory tiling — S4 gate). Real-time conflict correctness (CRDT + boundary rule — S8 spike). Format breadth (lean on GDAL/OGR — S3/S9). Ingest security/SSRF (sandboxed workers + allowlist — S3/S9, S12). Scope creep vs an ambitious reference product (P0/P1/P2 tags; protect the S8 collaboration milestone — anything beyond P0 is cuttable).

---

## 9. How to use the per-sprint files

Each file (`01-Sprint-1-Foundations.md` … `12-Sprint-12-Hardening.md`) is self-contained and contains: the Sprint Goal, a demo script, the story list (with the full spec for each), and the sprint's exit criteria. Engineers read the Technical spec + Sub-tasks; designers read the Design spec + Acceptance criteria; QA reads Acceptance criteria + DoD. Import each story as an issue, link by the dependency notes, and keep the markdown as the canonical spec.
