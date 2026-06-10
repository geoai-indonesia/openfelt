# ADR-003: Vector tiling strategy & feature-count threshold

- **Status:** Accepted
- **Date:** 2026-06-10
- **Deciders:** OpenFelt founding team
- **Related:** PRD §4.4, §8 (perf), §14; CLAUDE.md §4.2; Sprint 4 (OF-S4-1); ADR-001

## Context

Large layers must render at ~60 fps and never ship full geometry to the client
(PRD §4.4, §8; the #1 risk in §13). Sprint 3 renders uploaded layers as GeoJSON,
which is fine for small datasets but collapses for hundreds of thousands of
features. We must decide: **how** to serve large layers (dynamic vs. pre-baked
tiles), **what** tile tech, and the **threshold** at which a layer switches from
GeoJSON to tiles.

Options for tiles:
1. **Dynamic MVT from PostGIS** via `ST_AsMVT`/`ST_AsMVTGeom`, generated per
   request in the API tier.
2. **A dedicated tile server** (Martin / pg_tileserv / Tegola) as a sidecar.
3. **Pre-baked tiles** (tippecanoe → mbtiles/pmtiles) generated on ingest.

## Decision

**Dynamic MVT generated in-API from PostGIS (`ST_AsMVT`).** Endpoint:
`GET /api/tiles/{dataset}/{z}/{x}/{y}.mvt`. The query reprojects 4326→3857,
clips to `ST_TileEnvelope(z,x,y)`, and uses the GIST index via the `&&` operator.

**Threshold: a layer is served as MVT when its dataset `feature_count` exceeds
`TILING_THRESHOLD = 5000`; otherwise it renders as GeoJSON** (the Sprint 3 path).
The client picks the source type from the dataset's feature count.

**Caching:** tiles return `Cache-Control: public, max-age` + are CDN-friendly;
the tile path is keyed by dataset id, so a dataset edit (Sprint 5 inline edit)
must bump a cache key / version to invalidate.

**Tile contents (v1):** geometry + feature `id` only — no attributes. This keeps
tiles small and fast for rendering. Attribute-aware tiles (flattened columns for
data-driven styling) are added with categorical/graduated styling (Sprint 6);
full per-feature properties are always available via the GeoJSON feature-query
API (popups, table).

Rationale for in-API dynamic MVT over a sidecar/pre-baking:
- **Zero extra infrastructure** for the MVP — `ST_AsMVT` ships with the PostGIS
  image we already run; no new service, no ingest-time bake step or storage.
- **Always fresh** — reflects edits immediately (no re-bake), which matters once
  inline editing (S5) and analysis outputs (S10) land.
- **Swappable** — the endpoint is a thin contract; if profiling shows the API CPU
  is a bottleneck, we drop in **Martin** as a sidecar behind the same URL shape,
  or add pre-baked PMTiles for huge static layers, without client changes.

## Consequences

**Positive**
- Meets the perf gate with minimal moving parts; large layers fetch only the
  tiles in view at the current zoom.
- One code path, cache-friendly, edit-fresh.

**Negative / trade-offs**
- MVT generation uses API CPU per tile (mitigated by HTTP caching/CDN; revisit
  with Martin if it bottlenecks — measured in S12 load tests).
- v1 tiles carry no attributes, so data-driven styling on tiled layers waits for
  S6 (attribute columns) — acceptable; single-symbol rendering covers S4.
- Tile auth: MapLibre must send the session cookie on tile requests
  (`transformRequest` → `credentials: 'include'`); same-origin in prod, CORS-cred
  in dev.

**Follow-ups**
- OF-S4-1 client: switch layers above the threshold to a `vector` tile source.
- Cache invalidation on dataset edit (S5).
- Attribute columns in tiles for data-driven styling (S6).
- Load-test API MVT throughput; consider Martin sidecar if needed (S12).
