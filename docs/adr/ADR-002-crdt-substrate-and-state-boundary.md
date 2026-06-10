# ADR-002: CRDT substrate & the collaborative state boundary

- **Status:** Accepted
- **Date:** 2026-06-08
- **Deciders:** OpenFelt founding team
- **Related:** PRD §5.7, §13; Master Plan §6; CLAUDE.md §4.1; Sprint 2 (OF-S2-4), Sprint 8 (EP-6); ADR-001

## Context

Real-time multiplayer editing (Sprint 8) is the platform's defining milestone.
Before building it we must lock two things (PRD §14, Master Plan §6 "hard rule"):

1. The **realtime substrate** — how concurrent edits converge without a central
   merge authority.
2. The **state boundary** — exactly what lives in the collaborative document vs.
   what stays in PostGIS/tiles. Getting this wrong is the project's biggest
   architectural risk (PRD §13): if bulk geometry leaks into the shared document,
   the doc explodes in size and the 60-fps / large-data budget collapses.

Forces: the client and most of the realtime ecosystem are JavaScript; the API is
Python (ADR-001), so the realtime service is a **separate Node process** rather
than embedded in the API; we want self-hostable, permissively-licensed pieces.

## Decision

**Substrate: Yjs** (CRDT) over a **`y-websocket`** provider, run as a dedicated
Node service (`apps/realtime`, added in Sprint 8). Chosen over OT (needs a central
transform server) and over Automerge (Yjs is faster, lighter on the wire, and has
the most mature web tooling). Liveblocks-style managed services are a drop-in
later but we default to self-hosted to keep the stack free.

**Document model.** One Yjs document per map, a `Y.Map` root with: `title`,
`viewport`, `basemap` (+ labels, custom), `sharingPolicy`, `layers`
(`Y.Array<Y.Map>`), `drawnElements` (`Y.Array<Y.Map>`), and `comments`. The
logical shape is defined now in `packages/shared/src/crdt.ts` (`MapDocCRDT`).

**The boundary (authoritative):**

| Lives in the CRDT document | Lives in PostGIS / tiles / storage |
|---|---|
| title, viewport defaults | dataset **feature geometry + attributes** |
| basemap (+ labels, custom), legend | vector tiles (MVT) served from PostGIS |
| layer list + per-layer style / filter / order / visibility / opacity / zoom-range | raster COGs in object storage |
| drawn elements (small editorial geometry) | periodic CRDT document **snapshots** |
| comments | — |

A layer references its data by `datasetId` **only**. Drawn-element geometry is
small/editorial and *does* live in the doc (it is created by users, not ingested).

**Presence** uses the Yjs **awareness** protocol (cursors, selection, identity) —
ephemeral, broadcast, never persisted.

**Persistence & snapshots.** The realtime service persists the Y.Doc to Postgres
periodically and on idle: a `map_snapshots(map_id, state bytea, version, created_at)`
row (full encoded state + update log). On open, the doc hydrates from the latest
snapshot; map version history (S11) is built from these snapshots.

**Authorization.** The websocket connection is authorized like every REST route
(ADR-001 sessions): scoped to one map room, gated by the user's role (Viewer =
read-only awareness, Editor+ = writes). Same authz module as REST (CLAUDE.md §4.6).

## Consequences

**Positive**
- No server-side merge logic; concurrent edits converge deterministically (PRD §5.7).
- The boundary keeps the doc small and protects the perf budget (PRD §8, §13).
- Schema defined in `packages/shared` now, so S3–S7 already write layers/styles/
  drawings against the agreed shape and S8 "just" swaps local state for the Y.Doc.

**Negative / trade-offs**
- A **third runtime** (Node realtime service) beside the Python API and web — an
  extra container in compose/helm. Acceptable: PRD §8 wants it independently
  scalable (shardable by map id) anyway.
- Two representations of document state during S2–S7 (local store now, Y.Doc in
  S8); mitigated by the shared schema being the single contract.
- Snapshot cadence is a tuning knob (durability vs. write load) — revisit under
  the S12 perf work.

**Follow-ups**
- Sprint 8: build `apps/realtime` (y-websocket + auth + snapshotting), bind the
  web store to the Y.Doc, presence cursors, latency benchmark (< 300 ms median).
- A throwaway 2-browser sync prototype (OF-S2-4 acceptance) is folded into the S8
  build rather than shipped as a separate artifact — flagged in `docs/PROGRESS.md`.
- ADR-003 — tiling strategy & feature-count threshold (Sprint 4).
