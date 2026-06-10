# Sprint 11 — Public API, Tokens, Exports & Embedding

**Epics:** EP-9 API & Extensibility, EP-8 Publishing (part 2) · **PRD:** §5.9, §5.10 · **Lanes:** platform, geodata, client, ux
**Sprint Goal:** OpenFelt is programmable and publishable — a documented REST API with scoped tokens, data/image exports, and embeddable maps — enabling automated workflows and distribution.
**Demo script:** Create an API token (scoped) → `POST /api/maps` then `POST /maps/{id}/layers` with GeoJSON via curl → layer appears in the UI live → export the map as PNG and the data as GeoJSON/Shapefile/CSV → grab an embed snippet → paste into a test page → interactive map renders.

---

## OF-S11-1 — REST API + OpenAPI + tokens `8` `prio:P1` `lane:platform` `type:feature`
**Story:** As a developer, I want a documented, authenticated API so external systems can create and manage maps, data, layers, elements, and sharing. (PRD §5.10)

**Acceptance criteria**
- Endpoints per PRD §7 implemented and documented in OpenAPI: maps, datasets (upload + from-url), layers, features query, elements, comments, shares, export.
- Personal/org API tokens with scopes (read/write/admin); token without `write` is rejected on writes; rate limiting applied.
- Writes via API appear live in open editor sessions (through the realtime layer).

**Design spec:** A settings screen to create/revoke tokens (name, scopes, last-used, copy-once secret); a developer docs page rendering the OpenAPI spec (e.g., Swagger/Redoc) consistent with the design system.
**Technical spec:** Generate OpenAPI from the API tier; `ApiToken` entity per PRD §6 (hashed, scoped); auth middleware shared with sessions; API writes publish to the CRDT/realtime channel so UIs update. Consistent `{error, code, detail}` envelope.
**Sub-tasks:** finalize REST endpoints · OpenAPI generation · token model + scopes + UI · rate limiting · realtime propagation of API writes · docs page.
**Depends on:** OF-S8-4, OF-S4-4 **DoD:** master §4.5 + security gate.

---

## OF-S11-2 — Exports (data + image) `5` `prio:P1` `lane:geodata` `type:feature`
**Story:** As a user, I want to export my map as an image and my data in standard formats so I can use results elsewhere. (PRD §5.9)

**Acceptance criteria**
- Export map view as PNG (current viewport, with legend option).
- Export a layer's data as GeoJSON, Shapefile, and CSV (respecting active filters or full dataset, user's choice).
- Large exports run async with a download link on completion.

**Design spec:** Export dialog with format choices, "current view vs full extent", "filtered vs all features", and resolution for image export; progress in the async tray; clear download affordance.
**Technical spec:** Image export via server-side static map render (or client canvas capture); data export via GDAL/OGR conversion from PostGIS; async job + signed download URL.
**Sub-tasks:** PNG export (render) · GeoJSON/SHP/CSV export (ogr) · filter-aware export · async job + download · export dialog.
**Depends on:** OF-S6-2, OF-S5-2 **DoD:** master §4.5.

---

## OF-S11-3 — Embeds `3` `prio:P1` `lane:client` `type:feature`
**Story:** As a publisher, I want to embed a live map in another site so I can share interactive maps anywhere. (PRD §5.9)

**Acceptance criteria**
- An embed snippet (iframe + optional JS) renders the map interactively in a third-party page, respecting the sharing policy (public/link).
- Embed shows legend and optional comments; honors token/link scope; lightweight load.

**Design spec:** Embed tab in the share dialog with a live preview, size options, and toggles (legend on/off, comments on/off, interactive vs static); copy-to-clipboard snippet.
**Technical spec:** Dedicated embeddable viewer build (reuses the public viewer, S8); postMessage API stub for host-page control (full SDK is P2). Sandboxed iframe; CSP guidance documented.
**Sub-tasks:** embeddable viewer build · embed config UI · snippet generation · postMessage stub.
**Depends on:** OF-S8-4 **DoD:** master §4.5.

---

## OF-S11-4 — Folders/projects & map version history `3` `prio:P2` `lane:ux` `type:feature`
**Story:** As a user, I want to organize maps into projects and restore prior versions so my workspace scales and edits are safe. (PRD §5.1)

**Acceptance criteria:** Create folders/projects and move maps; map version history with view + restore (built on CRDT snapshots).
**Design spec:** Folder tree on the dashboard; version history drawer listing snapshots (time, author) with preview + restore.
**Technical spec:** Project entity + membership; history from periodic CRDT snapshots (S8) with restore-to-snapshot.
**Sub-tasks:** projects model + dashboard UI · version history drawer · restore flow.
**Depends on:** OF-S8-1 **DoD:** master §4.5.

---

### Sprint 11 exit criteria
A documented REST API with scoped tokens enables automation (and updates live UIs); users can export data and images and embed interactive maps; organization (projects) and version history round out the workspace. OpenFelt is now feature-complete for v1 functionality.
