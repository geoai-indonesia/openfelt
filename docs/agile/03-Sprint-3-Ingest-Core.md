# Sprint 3 — Data Ingest Core ("Upload Anything")

**Epic:** EP-1 Data Ingest · **PRD:** §5.2 · **Lanes:** geodata, client, ux
**Sprint Goal:** A user drops a file (GeoJSON / Shapefile / CSV / KML) and, after async processing, a queryable, auto-styled layer appears and the map flies to its extent.
**Demo script:** Drag a zipped shapefile onto the map → progress toast → layer appears styled → map flies to extent → open the (stub) layer entry in the legend. Repeat with a CSV of lat/lng and a GeoJSON.

---

## OF-S3-1 — Resumable upload pipeline `5` `prio:P0` `lane:geodata` `type:feature`
**Story:** As a user, I want to upload files (incl. large ones) reliably so my data lands without timeouts. (PRD §5.2 — target up to 5 GB)

**Acceptance criteria**
- Drag-and-drop and file-picker upload; chunked/resumable upload to object storage; progress shown.
- A `Dataset` record is created in `processing` state and transitions to `ready` or `error`.
- Network interruption resumes rather than restarts (P1 acceptable to land basic, large-file resume tuned in S9).

**Design spec:** Full-canvas drop target with highlighted drop overlay ("Drop to add to map"); an upload tray/toast showing filename, progress bar, and per-file status (processing / done / error with reason). Non-blocking — user can keep working.

**Technical spec**
- Direct-to-storage multipart/chunked upload (presigned URLs) to S3/MinIO; metadata POST to `/api/datasets` initiates a worker job via Redis queue.
- `Dataset` entity per PRD §6 with `status`, `original_format`, `storage_uri`.

**Sub-tasks:** presigned upload endpoints · chunked upload client · drop overlay + tray UI · dataset model + status machine · queue enqueue.
**Depends on:** S2 (map shell, storage) **DoD:** master §4.5.

---

## OF-S3-2 — GDAL/OGR ingest worker (vector) `8` `prio:P0` `lane:geodata` `type:feature`
**Story:** As a user, I want my GeoJSON/Shapefile/CSV/KML parsed into a standard internal layer so I can map and query it.

**Acceptance criteria**
- Worker parses GeoJSON, zipped Shapefile, KML/KMZ, and CSV (lat/lng or WKT) via GDAL/OGR.
- Geometry reprojected to canonical EPSG:4326; original CRS recorded; features written to PostGIS with attributes in JSONB; `feature_count` and `bbox` computed.
- Invalid/corrupt input fails the job with a specific, user-readable error (no silent failure).

**Design spec:** Errors surface in the upload tray with actionable copy ("Couldn't read .prj — projection unknown"); success animates the layer into the legend.

**Technical spec**
- Sandboxed worker (untrusted input!) running GDAL/OGR (ogr2ogr / GeoPandas). Stream large files; batch insert features. Compute bbox + count. Detect geometry type per PRD §6 `Feature`/`Dataset`.
- Idempotent, retryable jobs; structured logs + metrics on parse time.

**Sub-tasks:** worker scaffold + sandbox · format detection · ogr2ogr/GeoPandas parsing · reprojection · PostGIS batch insert + GIST index · error taxonomy.
**Depends on:** OF-S3-1 **DoD:** master §4.5 + ingest security gate (master §7).

---

## OF-S3-3 — Layer creation, auto-extent & auto-style v0 `5` `prio:P0` `lane:client` `type:feature`
**Story:** As a user, when ingest finishes I want the data on the map immediately so I see results without manual setup. (PRD §5.2)

**Acceptance criteria**
- On `Dataset` → ready, a `Layer` is created on the current map and rendered.
- The map flies to the layer's bbox; the layer appears in the legend with a default (geometry-appropriate) style.
- Points/lines/polygons all render correctly.

**Design spec:** Fly-to uses smooth easing (master §5 motion); default styles follow the colorblind-safe palette baseline; legend entry shows name, color swatch, visibility toggle (full controls land in S4).

**Technical spec**
- `Layer` entity per PRD §6 linking `dataset_id`; default `style_json` chosen by geometry type; render via MapLibre source/layer. For S3, small/medium layers may render as GeoJSON source; large layers handed to S4 tiling (flag for follow-up).
- Realtime note: layer creation writes to the collaborative document (per ADR-002), referencing the dataset by ID.

**Sub-tasks:** dataset-ready event handling · layer factory + default style · fly-to-extent · legend entry component · GeoJSON source render.
**Depends on:** OF-S3-2, OF-S2-4 **DoD:** master §4.5.

---

## OF-S3-4 — Ingest validation, limits & security `3` `prio:P0` `lane:platform` `type:chore`
**Story:** As an operator, I want ingest hardened so untrusted files can't compromise the system. (PRD §8)

**Acceptance criteria**
- File-type/size validation before processing; resource limits on worker (CPU/mem/time) with graceful job failure.
- Parsing runs sandboxed; temp files cleaned up; no path traversal from archive entries (zip-slip protection).

**Technical spec:** Container resource limits; archive extraction with entry-name sanitization; AV/scan hook point; rate limiting on the upload endpoint.
**Sub-tasks:** validation middleware · sandbox limits · zip-slip guard · cleanup · rate limit.
**Depends on:** OF-S3-2 **DoD:** master §4.5 + master §7 security gate.

---

### Sprint 3 exit criteria
Users can upload the four core vector formats and large files; data is parsed safely into PostGIS, auto-styled, and shown on the map with fly-to. Ingest errors are specific and non-blocking. Tiling for very large layers is flagged into S4.
