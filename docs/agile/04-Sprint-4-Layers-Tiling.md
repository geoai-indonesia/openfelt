# Sprint 4 — Layers, Vector Tiling, Legend & Performance

**Epic:** EP-2 Layers & Rendering · **PRD:** §5.3, §4.4, §8 · **Lanes:** geodata, client, ux
**Sprint Goal:** A full, manageable layer stack with a real legend, backed by server-side vector tiling so even a million-feature layer pans/zooms smoothly.
**Demo script:** Upload a large (>100k feature) dataset → it renders via MVT at interactive frame rates → reorder/hide/solo/rename layers in the panel → set opacity and zoom range → legend reflects everything → reload preserves order/visibility.

---

## OF-S4-1 — Vector tile server (MVT from PostGIS) `8` `prio:P0` `lane:geodata` `type:feature`
**Story:** As a user, I want large layers to render fast so the map stays smooth regardless of data size. (PRD §4.4, §8 perf gate)

**Acceptance criteria**
- `GET /api/tiles/{dataset}/{z}/{x}/{y}.mvt` serves vector tiles from PostGIS.
- A layer above a feature-count threshold is auto-served as MVT instead of GeoJSON; pan/zoom holds ~60 fps on a 1M-feature layer.
- Tiles are cacheable (ETag/cache headers) and CDN-friendly.

**Design spec:** No direct UI; perceived as smoothness. Loading shimmer on tiles only if visibly needed.

**Technical spec**
- Use Martin/pg_tileserv/Tegola or an in-app MVT generator (`ST_AsMVT`) over the `Feature` table; spatial index (GIST) required. Threshold + dynamic-vs-prebaked decision is an open question (PRD §14) — record as ADR-003.
- Tile cache (CDN/edge or local) with invalidation on dataset edit.

**Sub-tasks:** MVT endpoint/service · threshold logic · cache headers + invalidation · perf benchmark harness · ADR-003.
**Depends on:** OF-S3-3 **DoD:** master §4.5 + perf gate (master §7).

---

## OF-S4-2 — Layer panel & stack management `5` `prio:P0` `lane:client` `type:feature`
**Story:** As a user, I want to manage my layers (order, visibility, opacity, rename, remove, solo, group) so I control how the map reads. (PRD §5.3)

**Acceptance criteria**
- Reorder by drag (changes draw order live); toggle visibility; solo (hide others); rename; remove; opacity slider; min/max zoom range.
- Grouping of layers (P1) supported; state persists and is collaborative.

**Design spec:** Left panel list of layer rows — drag handle, color/type icon, name (inline edit), visibility eye, overflow menu (solo, duplicate, remove, zoom range). Active layer highlighted. Drag reorder with clear insertion indicator. Groups are collapsible headers. Follows master §5 panel styling.

**Technical spec**
- `Layer` fields: `z_index`, `visible`, `opacity`, `min_zoom`, `max_zoom`, `name`. Writes go through the CRDT document (ADR-002). MapLibre layer order synced to `z_index`.

**Sub-tasks:** layer list UI + drag reorder · visibility/solo/opacity controls · zoom-range control · grouping · CRDT bindings.
**Depends on:** OF-S4-1, OF-S2-4 **DoD:** master §4.5.

---

## OF-S4-3 — Legend (auto-generated, viewer preview) `3` `prio:P0` `lane:ux` `type:feature`
**Story:** As a user, I want a legend that explains my map and previews the viewer experience. (PRD §5.3)

**Acceptance criteria**
- Legend auto-generates from each layer's style (single/category/graduated render correctly once S6 lands; v0 covers single + category placeholders).
- Per-layer show/hide in legend; custom labels; a "Legend" tab previews what viewers will see.

**Design spec:** Legend tab in the left panel mirroring the public viewer's legend exactly (so creators trust the preview). Swatch + label rows grouped by layer; editable labels inline; collapsible per layer. Clean typographic hierarchy.

**Technical spec:** Legend derives from `style_json`; pluggable renderers per style type so S6 styling extends it. Shared component reused by the public viewer (S8/S11).
**Sub-tasks:** legend model from style · legend tab UI · custom labels · viewer-preview parity · per-layer toggle.
**Depends on:** OF-S4-2 **DoD:** master §4.5.

---

## OF-S4-4 — Feature query API (bbox + paging) `3` `prio:P0` `lane:geodata` `type:feature`
**Story:** As the client (and later the table/API), I want to query features by bbox/filter with paging so panels and exports can read data efficiently.

**Acceptance criteria**
- `GET /api/datasets/{id}/features?bbox=&filter=&limit=&cursor=` returns GeoJSON with stable paging.
- Attribute filters use indexed JSONB queries; respects authorization.

**Technical spec:** JSONB GIN index for attribute filters; cursor-based paging; consistent geometry-as-GeoJSON output; this endpoint backs S5 table and S11 API.
**Sub-tasks:** feature query endpoint · filter parser · paging · index tuning.
**Depends on:** OF-S3-2 **DoD:** master §4.5.

---

### Sprint 4 exit criteria
Large layers render via MVT within the perf budget; the layer panel offers full stack management with collaborative, persisted state; the legend auto-generates and previews the viewer; a feature query API is ready for the table and public API. ADR-003 (tiling strategy) merged.
