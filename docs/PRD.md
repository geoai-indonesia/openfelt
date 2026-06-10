# Product Requirements Document — **OpenFelt**

### An Open-Source, Collaborative, Cloud-Native Web Mapping Platform (a Felt replication for education)

**Document version:** 1.0
**Status:** Draft for engineering
**Audience:** IT developer teams building the platform
**License intent:** Open source (e.g., Apache-2.0 or AGPL-3.0) for educational use
**Last updated:** 7 June 2026

---

## 0. How to read this document

This PRD describes a full-platform replication of [Felt](https://felt.com/) — a browser-based, multiplayer GIS and map-making tool — rebuilt from scratch as an open-source project for teaching. It is written for the engineering team that will scope, architect, and ship the product. It is deliberately implementation-oriented: every functional area includes data models, API surface, and acceptance criteria so the work can be broken into issues and milestones.

Where this document references "Felt," it describes the reference product's observable behavior, not its proprietary code. OpenFelt must be a clean-room reimplementation built only on public documentation, open standards (GeoJSON, OGC, GDAL, MVT), and open-source libraries.

---

## 1. Vision & goals

### 1.1 Problem statement

Working with geographic data has historically required heavyweight desktop GIS (e.g., ArcGIS, QGIS) with steep learning curves, or custom web-mapping code. Felt proved that mapping can be as collaborative and approachable as Google Docs or Figma: upload data, style it in seconds, draw on it, and share a live link. There is no comprehensive open-source equivalent that students can read, run, fork, and extend end-to-end.

### 1.2 Product vision

> **OpenFelt is a free, open-source, cloud-native web map editor where anyone can upload geographic data, style and analyze it, draw and annotate, and collaborate with others in real time — all from a browser, with no GIS expertise required.**

### 1.3 Goals

The platform should let a non-expert produce a publishable, styled, interactive map within five minutes of first use. It should support multiplayer editing with sub-second cursor and edit propagation. It should ingest the common GIS, raster, GPS, and image formats teams actually use. And as an educational artifact, the codebase itself is a deliverable: it must be readable, well-documented, modular, and accompanied by architecture notes that explain *why* each subsystem is built the way it is.

### 1.4 Non-goals (v1)

OpenFelt v1 is **not** trying to replace full desktop GIS for heavy geoprocessing, nor to match Felt's proprietary AI features, mobile field app, or enterprise SSO/billing on day one. It is not a basemap *tile producer* — it consumes third-party tiles. Native mobile apps, offline field collection, and a marketplace of extensions are explicitly deferred to later phases (see §12).

### 1.5 Success metrics

Adoption is measured by self-hosted deployments and forks; pedagogical success by the number of courses/labs that use it. Product health targets: time-to-first-published-map under 5 minutes; real-time edit latency under 300 ms median on a regional deployment; successful ingest of a 500 MB GeoJSON without client crash; and a contributor being able to stand up the full stack locally in under 30 minutes from the README.

---

## 2. Personas & primary use cases

**Maya — the analyst (primary).** Comfortable with spreadsheets, not with GIS. Uploads a CSV of facilities and a shapefile of districts, styles by category, filters, and shares a link with her team. Needs: drag-and-drop upload, sensible auto-styling, table view, link sharing.

**Diego — the GIS professional.** Knows projections and cartography. Wants precise control via a style language, Esri/WMS connections, and an API to push data from automated pipelines. Needs: advanced styling, format breadth, API/tokens.

**Professor Lin — the educator.** Runs a "geospatial web systems" course. Self-hosts OpenFelt, assigns students to extend a subsystem (e.g., add a new drawing tool or a spatial filter). Needs: clean architecture, docs, local dev setup, seed data.

**Sam — the stakeholder/reviewer.** Receives a link, views the map on any device, leaves comments, toggles layers in the legend. Needs: fast read-only viewer, commenting, no account required for public maps.

**Priya — the contributor/developer.** Forks the repo. Needs: typed APIs, tests, module boundaries, contribution guide.

Representative end-to-end flows: *create map → upload data → style → draw annotations → invite collaborator → comment → publish/embed.*

---

## 3. Scope overview (feature pillars)

The product comprises eight pillars, each detailed in §5:

1. **Workspace, maps & projects** — accounts, organizations, the map as the core document.
2. **Data ingest ("upload anything")** — files, URLs, and live services across vector/raster/GPS/image formats.
3. **Layers & rendering** — the layer model, vector tiling, raster handling, basemaps, legend.
4. **Styling** — preset style editor and an advanced text-based style language.
5. **Drawing & annotation** — points, lines, polygons, circles, routes, markers, highlighter, text, images.
6. **Data table & spatial analysis** — attribute table, filtering, geoprocessing.
7. **Real-time collaboration** — multiplayer presence, concurrent editing, comments, sharing & permissions.
8. **Sharing, embedding & API** — public links, embeds, REST/realtime API, tokens, webhooks.

---

## 4. Architecture & technology

### 4.1 Architectural principles

The system is a single-page web app talking to a stateless API tier, a realtime collaboration service, a geospatial data service, and asynchronous workers for heavy ingest/tiling. Geographic standards are first-class: store geometry in PostGIS, serve vector data as Mapbox Vector Tiles (MVT), and render on the client with WebGL. Every recommended component below has a credible open-source option so the whole stack can be self-hosted for free.

### 4.2 Recommended stack (reference implementation)

| Layer | Recommendation | Open-source alternatives / notes |
|---|---|---|
| Client rendering | **MapLibre GL JS** (WebGL vector/raster maps) | Open fork of Mapbox GL; renders MVT + style spec |
| Frontend framework | **React + TypeScript**, Zustand/Redux for state | Vue/Svelte acceptable; TS required for teaching clarity |
| API tier | **Node.js (NestJS/Fastify)** or **Python (FastAPI)** | Pick one language org-wide; expose OpenAPI |
| Realtime/CRDT | **Yjs** + WebSocket provider, or Liveblocks-style service | CRDT avoids server merge conflicts; see §5.7 |
| Database | **PostgreSQL + PostGIS** | Core geospatial store; spatial indexes |
| Object storage | **S3-compatible** (MinIO for self-host) | Raw uploads, raster COGs, exports |
| Tiling | **Tegola / Martin / pg_tileserv** (MVT from PostGIS); **GDAL** for raster→COG | Dynamic vector tiles; static for large sets |
| Ingest/geoprocessing | **GDAL/OGR**, **GeoPandas/Shapely**, **GPSBabel** | Format conversion + spatial ops |
| Async jobs | **Redis + BullMQ / Celery** | Upload parsing, tiling, exports |
| Search/geocoding | **Nominatim** (OSM) | Optional, for place search |
| Auth | **OIDC / Auth.js / Keycloak** | Email + OAuth; org/SSO later |
| Deploy | **Docker Compose** (dev) → **Kubernetes/Helm** (prod) | One-command local bring-up is a requirement |

### 4.3 High-level component diagram (textual)

```
 Browser SPA (React + MapLibre)
   │  REST/GraphQL (HTTPS)          WebSocket (CRDT + presence)
   ▼                                      ▼
 API Gateway / BFF ───────────────► Realtime Collab Service (Yjs)
   │                                      │ persists doc snapshots
   ├── Maps/Layers/Style service          ▼
   ├── Auth & Permissions          PostgreSQL + PostGIS
   ├── Comments service                   ▲
   ▼                                      │
 Ingest API ──► Job Queue (Redis) ──► Workers (GDAL/OGR, tiler)
   │                                      │
   ▼                                      ▼
 Object Storage (S3/MinIO) ◄───── Tile Server (MVT / COG)
```

### 4.4 Rendering & tiling strategy

Small/medium vector layers (up to ~tens of thousands of features) can be sent as GeoJSON or dynamically tiled. Large layers must be converted to vector tiles on ingest and served as MVT so the client only fetches what's in view at the current zoom. Rasters are converted to Cloud-Optimized GeoTIFF (COG) and served via range requests or pre-tiled. All client rendering uses the MapLibre style spec; OpenFelt's own style language (§5.4) compiles down to this spec.

### 4.5 Coordinate systems

Storage canonical CRS is **EPSG:4326 (WGS84)**; display uses **EPSG:3857 (Web Mercator)** to match basemap tiles. Ingest must reproject from any GDAL-supported CRS to the canonical store and record the original CRS as metadata.

---

## 5. Functional requirements (by pillar)

> Each requirement is tagged `[Pn]` for priority: **P0** = MVP must-have, **P1** = important, **P2** = later phase. Acceptance criteria are written as testable statements.

### 5.1 Workspace, maps & projects

A **Map** is the core document: a named, persistent canvas with a viewport (center, zoom, bearing, pitch), an ordered stack of layers, drawn elements, comments, and a sharing policy. Users belong to **Organizations** (workspaces) and have a personal dashboard listing their maps with thumbnails, last-edited time, and owner.

Requirements: users can create, rename, duplicate, and delete maps `[P0]`; maps autosave continuously `[P0]`; a dashboard lists and searches maps `[P0]`; maps can be organized into folders/projects `[P1]`; version history with restore `[P2]`.

**Acceptance:** Creating a map yields a unique URL; reloading restores exact viewport, layers, and drawings; duplicating produces an independent copy.

### 5.2 Data ingest — "upload anything"

This is the platform's signature capability. Users add data by drag-and-drop, file picker, or by pasting a URL.

**Vector formats `[P0]`:** GeoJSON, ESRI Shapefile (.shp, zipped), KML/KMZ, GPX, CSV/Excel with lat-lng or WKT, GeoPackage (.gpkg). **Extended `[P1]`:** GeoParquet, File Geodatabase (.gdb zipped), TopoJSON, and anything GDAL/OGR supports.

**Raster formats `[P1]`:** GeoTIFF/COG, and imagery (aerial/satellite), DEMs — converted to COG on ingest.

**GPS formats `[P1]`:** .gpx, .tcx, .fit via GPSBabel.

**Image overlays `[P1]`:** .jpg, .png, .webp, .svg, .pdf, .heic placed/warped onto the map.

**URLs & live services `[P1]`:** Esri FeatureServer/MapServer/ImageServer, OGC WMS/WMTS/WFS, XYZ raster tiles, external vector tiles, Google Sheets, Google My Maps.

Constraints: support large files (target up to **5 GB**, chunked/resumable upload) `[P1]`; parsing happens asynchronously with a visible progress/status; on success the layer auto-adds, auto-styles, and the viewport flies to its extent.

**Acceptance:** Dropping a valid shapefile zip produces a styled, queryable layer within the progress UI; an invalid file yields a clear, specific error; a pasted WMS URL renders as a layer with correct attribution.

### 5.3 Layers & rendering

Each map holds an ordered, toggleable stack of layers. A **Layer** references a data source (uploaded dataset, drawn dataset, or external service), a geometry type, a style, a filter, a visibility/zoom range, and an opacity. Layers can be reordered, renamed, grouped, hidden, soloed, and removed `[P0]`.

A **Basemap** sits beneath layers. Provide a set of built-in basemap styles (light, dark, satellite, terrain, streets) sourced from open XYZ/MVT providers, with a toggle for label visibility and the ability to add a **custom basemap** by XYZ/MVT URL (OpenStreetMap, MapTiler, Mapbox Studio, ArcGIS) `[P0/P1]`.

A **Legend** auto-generates from layer styles, shows/hides per layer, supports custom labels, and previews the viewer experience `[P0]`.

**Acceptance:** Toggling a layer updates map and legend instantly; reordering changes draw order; a 1M-feature layer renders smoothly via tiling at interactive frame rates.

### 5.4 Styling

Two tiers, matching the reference product.

**Preset/basic editor `[P0]`:** one-click visualizations chosen for the geometry and attribute types — single color, categorical (style by attribute), graduated/choropleth (numeric bins/quantiles), heatmap, and clustering for dense points. Controls for fill, stroke, color ramp, opacity, size, and labels. Auto-styling on upload picks a sensible default.

**Advanced style language `[P1]`:** a readable, text-based styling grammar (the OpenFelt Style Language, "OFSL") that compiles to the MapLibre style spec. It must express data-driven styling (expressions over attributes), zoom-dependent values, and label placement. Document the grammar formally — it is a teaching asset.

**Acceptance:** Choosing "style by category" on a column with N distinct values produces N legend entries with distinct colors and updates the map; an OFSL snippet that sets `fill = ramp(population, viridis)` renders a correct choropleth.

### 5.5 Drawing & annotation

Felt-style creation tools that produce editable geometry as a special "drawn" layer:

Point/Place markers `[P0]`; Line/Route (polyline) with length measurement `[P0]`; Polygon with area measurement and editable vertices `[P0]`; Circle/Radius by specifying a radius in chosen units `[P0]`; freeform **Marker/arrow** for highlighting `[P1]`; **Highlighter** (semi-transparent strokes that let the basemap through) `[P1]`; **Text** labels with size/color/rotation `[P0]`; image placement `[P1]`. All drawn elements carry editable properties (color, size, label, notes), can be selected, multi-selected, moved, duplicated, and deleted, and snap/measure where relevant.

**Acceptance:** A drawn polygon reports its area in selected units; vertices are draggable; undo/redo reverts the last drawing action; drawn elements appear in their own layer and table.

### 5.6 Data table & spatial analysis

Every vector layer has a **Table view**: a spreadsheet-like panel of its attributes with sort, search, multi-column filter, column rename/reorder, and inline edit `[P0]`. Selecting a row highlights the feature and vice-versa. Right-click a column to add a filter; filters update the map live `[P0]`.

**Spatial analysis / geoprocessing `[P1]`:** common operations exposed through an approachable UI — buffer, spatial join, filter-by-area (within a drawn shape or another layer), measure, centroid, dissolve/aggregate, and summary statistics. Heavy operations run as async jobs producing new layers.

**Acceptance:** Adding a filter `population > 10000` hides non-matching features on map and table; a buffer of 500 m on a points layer produces a new polygon layer; a spatial join attaches district names to points within them.

### 5.7 Real-time collaboration

Multiplayer editing comparable to Google Docs/Figma. The map document is a shared, conflict-free structure (CRDT via Yjs) replicated over WebSockets. Requirements: live presence (avatars + named cursors) `[P0]`; concurrent editing of layers, styles, and drawings without overwrite `[P0]`; selection awareness `[P1]`; presence in table view `[P1]`; graceful offline reconnection with state reconciliation `[P1]`.

Design note for the team: the **map document** (layers, styles, drawings, viewport defaults, comments) is collaborative state and belongs in the CRDT; **bulk feature geometry** of uploaded datasets is immutable source data and stays in PostGIS/tiles, referenced by ID rather than embedded in the CRDT. This boundary is the single most important architectural decision in the project and should be documented prominently.

**Acceptance:** Two browsers editing the same map see each other's cursors and edits within ~300 ms; simultaneous style changes to two different layers both persist; killing one client's network and restoring it reconciles without data loss.

### 5.8 Comments

Threaded comments anchored to a map location or a specific feature/element, with @mentions, resolve/reopen, and notifications `[P1]`. Guests and (for public maps) anonymous viewers can comment per the sharing policy `[P1]`.

**Acceptance:** A comment pin persists at its coordinates across reloads; resolving hides it from the default view; an @mention notifies the mentioned user.

### 5.9 Sharing, permissions & publishing

Maps have a sharing policy: **private**, **org-visible**, **link-shared** (with role), or **public** `[P0]`. Roles: Owner, Editor, Commenter, Viewer `[P0]`. Sharing by link with easy defaults and granular overrides `[P0]`. Public maps render in a fast, read-only **viewer** with the legend and optional comments `[P0]`. **Embed** via iframe/embed snippet `[P1]`. **Export** the map as image (PNG) and data as GeoJSON/Shapefile/CSV `[P1]`.

**Acceptance:** A link-shared "Viewer" URL opens without login and cannot edit; revoking the link blocks further access; an embedded map renders interactively in a third-party page.

### 5.10 Public API & extensibility

A documented REST API (OpenAPI) plus the realtime channel so external systems can create maps, upload data, add/update layers and elements, read features, and manage sharing `[P1]`. Personal/organization **API tokens** with scopes `[P1]`. Webhooks on map/layer/comment events `[P2]`. A client SDK (TypeScript) wrapping the API and an embeddable JS controller for the rendered map `[P2]`.

**Acceptance:** `POST /maps` then `POST /maps/{id}/layers` with a GeoJSON body yields a styled layer visible in the UI; an API token without `write` scope is rejected on writes.

---

## 6. Data model (core entities)

```
Organization(id, name, created_at)
User(id, email, name, avatar_url, created_at)
Membership(user_id, org_id, role)                 # role: owner|admin|member

Map(id, org_id, owner_id, title, description,
    viewport_json{center,zoom,bearing,pitch},
    basemap_id, sharing_policy, created_at, updated_at)

Dataset(id, org_id, name, source_type,            # upload|drawn|service
        original_format, original_crs, storage_uri,
        feature_count, bbox, status, created_at)   # status: processing|ready|error

Layer(id, map_id, dataset_id, name, geometry_type,
      style_json, filter_json, opacity,
      min_zoom, max_zoom, z_index, visible)

Feature(id, dataset_id, geometry GEOMETRY(4326),  # PostGIS; indexed (GIST)
        properties JSONB)                          # for queryable/editable data

DrawnElement(id, map_id, kind, geometry, style_json, # kind: point|line|polygon|
             label, notes, z_index)                  # circle|marker|highlight|text|image

Comment(id, map_id, author_id, parent_id, body,
        anchor_json{lng,lat|feature_ref}, resolved, created_at)

Share(id, map_id, kind, role, token, expires_at)  # kind: link|user|org|public
ApiToken(id, org_id, name, hashed_token, scopes, created_at, last_used_at)
```

Key indexes: GIST on `Feature.geometry`; btree on `Layer.map_id`, `Feature.dataset_id`; JSONB GIN on `Feature.properties` for attribute filters.

---

## 7. API surface (representative)

```
# Maps
POST   /api/maps                      create
GET    /api/maps/{id}                 read (respects sharing)
PATCH  /api/maps/{id}                 update title/viewport/basemap
DELETE /api/maps/{id}
POST   /api/maps/{id}/duplicate

# Data & layers
POST   /api/datasets                  initiate upload (chunked/resumable)
POST   /api/datasets/from-url         ingest from URL/service
GET    /api/datasets/{id}             status + metadata
POST   /api/maps/{id}/layers          add layer (dataset_id or inline GeoJSON)
PATCH  /api/maps/{id}/layers/{lid}    style/filter/order/visibility
DELETE /api/maps/{id}/layers/{lid}
GET    /api/datasets/{id}/features    query (bbox, filter, paging)
GET    /api/tiles/{dataset}/{z}/{x}/{y}.mvt   vector tiles

# Drawing, comments, sharing
POST   /api/maps/{id}/elements        create drawn element
POST   /api/maps/{id}/comments
POST   /api/maps/{id}/shares          create link/user share
GET    /api/maps/{id}/export?format=geojson|shp|csv|png

# Realtime
WS     /realtime/maps/{id}            CRDT sync + presence + comments
```

All endpoints authenticated by session or API token; reads honor sharing policy; writes require Editor+ role. Responses are JSON; geometry as GeoJSON; errors follow a consistent `{error, code, detail}` shape.

---

## 8. Non-functional requirements

**Performance:** initial map load (viewer) under 2 s on broadband; pan/zoom at ~60 fps for tiled layers; realtime edit propagation under 300 ms median regionally; ingest of a 500 MB vector file completes async without blocking the UI.

**Scalability:** stateless API and tiler scale horizontally; realtime service shardable by map ID; tiles cached at CDN edge; workers scale by queue depth.

**Reliability:** autosave with no data loss on disconnect; CRDT snapshots persisted periodically; idempotent ingest jobs with retry.

**Security:** OWASP Top-10 hardening; row-level authorization on every map/dataset; signed, scoped, expiring share tokens; uploaded files scanned and parsed in sandboxed workers (untrusted GDAL input); no SSRF on URL ingest (allowlist/deny internal ranges); rate limiting on ingest and API.

**Privacy & compliance:** clear data ownership; export and delete (GDPR-style) for user data; attribution preserved for third-party basemaps/services.

**Accessibility:** keyboard navigation, screen-reader labels for controls, WCAG 2.1 AA color-contrast in UI chrome and default palettes; color ramps offer colorblind-safe options.

**Internationalization:** UTF-8 throughout; unit toggles (metric/imperial); UI string externalization.

**Observability:** structured logs, request tracing, job metrics, and a health/readiness endpoint per service.

**Browser support:** latest two versions of evergreen desktop browsers; responsive viewer on mobile web (full editor mobile is P2).

---

## 9. UX & interface requirements

The editor is a full-bleed map with a left panel (legend/layers), a top toolbar (upload, draw tools, basemap, share), a right contextual panel (style editor / table / comments), and floating presence avatars. The reference layout — legend tab previewing the viewer, table view sliding up from the bottom, style editor on selection — should be mirrored so the learning materials map cleanly onto the UI. The first-run experience must guide a new user from empty map to a styled, shared map quickly, reflecting the under-5-minutes goal. Provide an empty-state with "drop a file or paste a URL," and inline error/progress states for ingest.

A clickable reference walkthrough of the target interface and behaviors is available in Felt's help center ([tour the interface](https://help.felt.com/getting-started/tour-the-interface), [table view](https://help.felt.com/layers/table-view), [basemaps](https://help.felt.com/layers/basemaps)) and should be used by the team as the UX behavioral spec, not as code to copy.

---

## 10. Milestones / delivery roadmap

**M0 — Foundations (weeks 1–3).** Repo, CI, Docker Compose dev stack (Postgres/PostGIS, MinIO, Redis), auth, empty map CRUD, MapLibre canvas with basemaps and viewport persistence. *Exit:* create/open/save a blank map with a basemap.

**M1 — Data in, layers, table (weeks 4–8).** GeoJSON/Shapefile/CSV/KML ingest (async worker, GDAL), Feature store + MVT tiles, layer stack, legend, table view with sort/filter. *Exit:* upload a shapefile and see a filterable, tabular, mapped layer.

**M2 — Styling & drawing (weeks 9–12).** Preset styling (single/categorical/graduated/heatmap), auto-style on upload, drawing tools (point/line/polygon/circle/text) with measurements, undo/redo. *Exit:* a non-expert produces a styled, annotated map.

**M3 — Collaboration & sharing (weeks 13–17).** Yjs realtime presence + concurrent edit, comments, sharing policies/roles, read-only viewer, public links. *Exit:* two users co-edit; a viewer link works without login.

**M4 — Breadth & API (weeks 18–22).** URL/service ingest (WMS/WFS/Esri/XYZ), raster→COG, advanced style language (OFSL), spatial analysis (buffer/join/filter-by-shape), REST API + tokens, exports, embeds. *Exit:* feature-complete v1.

**M5 — Hardening & docs (weeks 23–26).** Performance, security, accessibility, observability, full architecture docs, course materials, sample datasets, one-command deploy. *Exit:* v1.0 release.

(Weeks are indicative for a small team; the milestone *ordering and exit criteria* are the contract, not the calendar.)

---

## 11. Open-source & educational requirements

Because the codebase is itself the deliverable, the project must ship with: a clear **license** and CLA/DCO policy; a **monorepo** (or clearly separated repos) with documented module boundaries; an **architecture decision record (ADR)** log explaining key choices (CRDT boundary, tiling strategy, CRS handling); a **README** that brings up the full stack locally in one command with seed data; per-subsystem **READMEs** and inline docs; a **test suite** (unit + integration + a few end-to-end) with coverage gates; and **CONTRIBUTING**, **CODE_OF_CONDUCT**, and good-first-issue labels.

For teaching specifically, provide a set of **guided lab exercises** that each touch one subsystem — e.g., "add a new drawing tool," "implement a quantile classifier," "write a spatial filter," "add a new ingest format," "extend the style language." Each lab states learning objectives, the files involved, and acceptance tests, so an instructor can assign and auto-grade them. Ship **sample datasets** (open data, clearly licensed) so labs are reproducible without hunting for data.

---

## 12. Future / deferred (post-v1)

Native mobile and offline field collection; AI-assisted styling, querying, and data cleanup; version history and branching of maps; a templates gallery; advanced geoprocessing (network analysis, raster algebra); an extensions/plugin marketplace; enterprise SSO, audit logs, and billing; collaborative table editing with cell-level presence; and a hosted multi-tenant SaaS offering.

---

## 13. Risks & mitigations

The hardest engineering risks are (1) **large-data performance** — mitigated by mandatory server-side tiling and never shipping full geometry into the collaborative document; (2) **real-time conflict correctness** — mitigated by a CRDT and a strict state-boundary rule (§5.7); (3) **format breadth** — mitigated by leaning entirely on GDAL/OGR rather than hand-rolling parsers; (4) **ingest security** (untrusted files, SSRF on URL ingest) — mitigated by sandboxed workers and network allowlists; and (5) **scope creep** against an ambitious reference product — mitigated by the P0/P1/P2 tagging and milestone exit criteria in this document. The team should treat anything beyond P0 as cuttable to protect the M3 collaboration milestone, which is the platform's defining feature.

---

## 14. Open questions for the team

Choose one API language (Node vs Python) and commit org-wide. Decide REST-only vs REST+GraphQL for v1. Decide dynamic vs pre-rendered tiling default and the feature-count threshold for switching. Confirm the open-source license (permissive Apache-2.0 vs copyleft AGPL-3.0 given the SaaS-style nature). Confirm the realtime substrate (self-hosted Yjs provider vs managed). Decide the minimum viable set of ingest formats for M1 to keep the milestone tight.

---

### Appendix A — Glossary

**MVT** Mapbox Vector Tile, the standard for serving vector data in tiles. **COG** Cloud-Optimized GeoTIFF, a raster format enabling range-request streaming. **CRDT** Conflict-free Replicated Data Type, enabling concurrent edits without server merges. **CRS** Coordinate Reference System (e.g., WGS84 / EPSG:4326). **PostGIS** spatial extension to PostgreSQL. **OFSL** OpenFelt Style Language (this project's styling grammar). **WMS/WFS/WMTS** OGC web services for map images, features, and tiles.

### Appendix B — Reference sources

This PRD's description of the target product's behavior was grounded in public Felt documentation and product pages, listed in the delivery message. OpenFelt must be implemented clean-room from open standards and open-source libraries only.
