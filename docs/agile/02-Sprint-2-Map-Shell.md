# Sprint 2 — Foundations II: Map Shell, Basemaps & Dashboard

**Epic:** EP-0 Platform Foundations · **PRD:** §4.4, §5.1, §5.3 (basemaps) · **Lanes:** client, ux, platform
**Sprint Goal:** The map editor shell is real — a WebGL map with switchable basemaps and a persistent viewport — and users manage their maps from a dashboard.
**Demo script:** Dashboard lists my maps with thumbnails → open one → MapLibre map renders → switch basemap (light/dark/satellite) → toggle labels → pan/zoom → reload restores exact view.

---

## OF-S2-1 — MapLibre canvas & editor layout shell `5` `prio:P0` `lane:client` `type:feature`
**Story:** As a user, I want an interactive map canvas with the core editor chrome so I have the workspace all features plug into.

**Acceptance criteria**
- MapLibre GL renders full-bleed; pan/zoom/rotate/pitch smooth at ~60 fps.
- The shell renders the four regions from master §5: left panel (empty Legend/Layers), top toolbar, right contextual panel (collapsed), bottom sheet (collapsed).
- Viewport changes debounce-save and restore on reload.

**Design spec:** Implement the master §5 layout grammar precisely — translucent floating panels with blur/elevation over the map, top toolbar with logo + action slots (placeholders for upload/draw/basemap/share/presence), right panel slides in on selection, bottom sheet handle visible. Empty state in left panel: "No layers yet — add data to begin."

**Technical spec**
- MapLibre instance lifecycle managed in a React wrapper; map state (center/zoom/bearing/pitch) in app store (Zustand/Redux); two-way sync with `Map.viewport_json` via the S1 autosave hook.
- Canonical CRS handling per PRD §4.5 (display EPSG:3857); coordinate readout helper for later tools.

**Sub-tasks:** MapLibre React wrapper · layout shell components · viewport store + persistence · resize/responsive handling.
**Depends on:** OF-S1-3, OF-S1-4 **DoD:** master §4.5.

---

## OF-S2-2 — Basemaps (built-in + label toggle + custom) `5` `prio:P0` `lane:client` `type:feature`
**Story:** As a user, I want to choose a basemap and toggle labels so my data sits on the right backdrop. (PRD §5.3)

**Acceptance criteria**
- Built-in basemaps available: light, dark, satellite, terrain, streets (sourced from open XYZ/MVT providers with correct attribution shown).
- Label visibility toggle works where the style supports it.
- "Add custom basemap" accepts an XYZ/MVT URL (OSM/MapTiler/Mapbox/ArcGIS) and renders it; attribution persisted.

**Design spec:** Basemap picker as a popover from the top toolbar showing labeled thumbnail swatches in a grid; selected state highlighted; a "Custom…" entry opens a small form (URL + attribution). Attribution control anchored bottom-right of the map, always legible over imagery.

**Technical spec**
- Basemap definitions as MapLibre style JSON or style URLs stored on `Map.basemap_id`; custom basemap stored per-map; SSRF-safe URL validation for custom tile URLs (deny internal ranges).
- Attribution component reads source metadata.

**Sub-tasks:** basemap registry · picker UI · label toggle · custom basemap form + validation · attribution component.
**Depends on:** OF-S2-1 **DoD:** master §4.5.

---

## OF-S2-3 — Dashboard (map list, search, thumbnails, duplicate) `3` `prio:P0` `lane:ux` `type:feature`
**Story:** As a user, I want a dashboard of my maps so I can find, open, duplicate, and organize them. (PRD §5.1)

**Acceptance criteria**
- Lists maps with title, thumbnail, last-edited, owner; search by title; sort by recent.
- Create, open, duplicate (independent copy), and delete from the dashboard.
- Folders/projects grouping stubbed as `P1` (entity ready, UI minimal).

**Design spec:** Card grid with map thumbnails on the muted brand background; hover reveals actions (open, duplicate, rename, delete); top bar with search and "New map"; empty state for first-time users with a friendly prompt. Thumbnails generated from a static map render.

**Technical spec**
- `GET /api/maps` with paging/search; `POST /api/maps/{id}/duplicate` deep-copies map + layers + drawings (not underlying datasets — reference them).
- Thumbnail generation job (static map image) on save; stored in object storage.

**Sub-tasks:** maps list endpoint + search · dashboard UI · duplicate endpoint · thumbnail worker · empty state.
**Depends on:** OF-S1-3, OF-S2-1 **DoD:** master §4.5.

---

## OF-S2-4 — Spike: CRDT collaboration architecture `3` `prio:P0` `lane:collab` `type:spike`
**Story:** As the team, we need to decide the realtime substrate and the state boundary before building collaboration (PRD §5.7), to de-risk S8.

**Acceptance criteria**
- ADR-002 produced: chosen CRDT (Yjs) + transport (WebSocket provider), snapshot/persistence strategy, and the **explicit list** of what lives in the CRDT vs PostGIS/tiles.
- A throwaway prototype proves two browsers syncing a shared JSON doc (e.g., viewport + a fake layer list) with presence cursors.

**Technical spec:** Evaluate Yjs + y-websocket (or hosted) ; define document schema (layers, styles, drawings, viewport defaults, comments) and the rule that bulk feature geometry is referenced by ID only. Define snapshot cadence to Postgres.
**Sub-tasks:** prototype sync · presence prototype · write ADR-002 · define doc schema in `/packages/shared`.
**Depends on:** OF-S2-1 **DoD:** ADR merged + prototype demoed.

---

### Sprint 2 exit criteria
Editor shell with MapLibre, switchable + custom basemaps, persistent viewport; dashboard with search/duplicate/thumbnails; ADR-002 (CRDT boundary) merged with a working sync prototype. The platform is now ready to receive data.
