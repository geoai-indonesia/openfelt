# Sprint 9 — Breadth: URL/Service Ingest, Raster & Advanced Style Language

**Epics:** EP-1 Data Ingest (ext), EP-3 Styling (ext) · **PRD:** §5.2, §5.4 · **Lanes:** geodata, client, ux
**Sprint Goal:** Expand what OpenFelt can ingest (live services, more formats, raster) and give power users a text-based style language (OFSL) — serving the GIS-professional persona.
**Demo script:** Paste an Esri FeatureServer URL → renders as a live layer with attribution → add a WMS basemap/overlay → upload a GeoTIFF → it converts to COG and renders → open the advanced style editor → write `fill = ramp(population, viridis)` in OFSL → choropleth updates.

---

## OF-S9-1 — URL & live-service ingest `8` `prio:P1` `lane:geodata` `type:feature`
**Story:** As a GIS user, I want to add data from URLs and live services so I can use authoritative sources without downloading. (PRD §5.2)

**Acceptance criteria**
- Ingest from: Esri FeatureServer/MapServer/ImageServer, OGC WMS/WMTS/WFS, XYZ raster tiles, external vector tiles, Google Sheets, Google My Maps.
- Live services render as live layers (not snapshots) where appropriate; attribution captured and shown; auth/headers supported where needed.
- SSRF-safe: URL allowlist/denylist for internal ranges; clear errors for unreachable/invalid services.

**Design spec:** "Add data" supports a URL tab alongside file upload; on paste, the system detects the service type and shows a preview + the layers/fields available to add; attribution surfaces automatically. Errors are specific ("WFS responded 401 — credentials required").
**Technical spec:** Service-type detection + adapters (Esri REST, OGC, XYZ/MVT, Sheets); proxy/caching layer for tiles; SSRF protection (PRD §8); `Dataset.source_type = service` with refresh semantics.
**Sub-tasks:** service detectors + adapters · URL ingest UI + preview · tile/proxy cache · SSRF guard · attribution capture.
**Depends on:** OF-S3-1 **DoD:** master §4.5 + security gate.

---

## OF-S9-2 — Extended file formats & raster→COG `5` `prio:P1` `lane:geodata` `type:feature`
**Story:** As a user, I want more formats (GeoPackage, GeoParquet, FileGDB, TopoJSON, GPX/TCX/FIT, GeoTIFF/imagery/DEM, image overlays) so I'm not blocked by my source format. (PRD §5.2)

**Acceptance criteria**
- Vector: GeoPackage, GeoParquet, FileGDB (zipped), TopoJSON via GDAL/OGR.
- GPS: .gpx/.tcx/.fit via GPSBabel.
- Raster: GeoTIFF, aerial/satellite imagery, DEM → converted to Cloud-Optimized GeoTIFF and served via range requests/tiles; image overlays (jpg/png/webp/svg/pdf/heic) placeable and warpable.

**Design spec:** Raster layers get raster-appropriate controls (opacity, band/color for DEM hillshade later); image overlay placement with corner handles for warping.
**Technical spec:** Extend the GDAL worker; raster pipeline produces COG in object storage; a raster tile/range endpoint; DEM handling basics. Reuse the S3 ingest job framework.
**Sub-tasks:** extra vector format handling · GPSBabel integration · raster→COG pipeline · raster serving endpoint · image-overlay placement/warp.
**Depends on:** OF-S3-2 **DoD:** master §4.5.

---

## OF-S9-3 — OpenFelt Style Language (OFSL) advanced editor `8` `prio:P1` `lane:client` `type:feature`
**Story:** As a cartographer, I want a readable text-based styling grammar so I have precise, data-driven, zoom-aware control. (PRD §5.4)

**Acceptance criteria**
- A documented grammar expressing: data-driven expressions over attributes, zoom-dependent values, color ramps, and label placement.
- An advanced editor with syntax highlighting + validation; OFSL compiles to the MapLibre style spec and round-trips with the preset editor where possible.
- The grammar spec is published as a teaching asset (docs).

**Design spec:** Split view — code editor on one side, live map preview on the other; inline error squiggles + hints; a "switch to basic" affordance (with a warning if advanced edits can't be represented in presets). Monospace, comfortable theme matching the design system.
**Technical spec:** Define OFSL grammar (BNF/EBNF) + parser → IR → MapLibre compiler (reuse S6 IR). Editor via CodeMirror/Monaco with a language mode. Document grammar formally in `/docs`.
**Sub-tasks:** grammar + parser · IR mapping · MapLibre compiler · code editor integration · validation/errors · grammar docs.
**Depends on:** OF-S6-1 **DoD:** master §4.5.

---

### Sprint 9 exit criteria
OpenFelt ingests live services and the extended format set incl. raster (COG); power users have a documented, validated style language with live preview. Format breadth now matches the reference product's "upload anything" promise; all new ingest paths pass the SSRF/security gate.
