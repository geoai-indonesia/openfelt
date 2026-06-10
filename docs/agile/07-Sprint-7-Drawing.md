# Sprint 7 — Drawing & Annotation

**Epic:** EP-4 Drawing & Annotation · **PRD:** §5.5 · **Lanes:** client, ux
**Sprint Goal:** Users can draw and annotate directly on the map — points, lines, polygons, circles, text (plus marker/highlighter) — with measurements, editable geometry, properties, and full undo/redo.
**Demo script:** Pick the polygon tool → draw → see area + draggable vertices → switch to line → see length → drop a circle with a 500 m radius → add a text label → recolor a shape → undo/redo a few steps → all drawn items appear in their own layer + table.

---

## OF-S7-1 — Drawing engine & tool framework `5` `prio:P0` `lane:client` `type:feature`
**Story:** As a user, I want a reliable drawing system so creation tools feel direct and editable. (PRD §5.5)

**Acceptance criteria**
- A drawing controller manages tool modes, vertex editing, selection, multi-select, move, duplicate, delete, and snapping.
- Drawn elements live in a dedicated, collaborative "drawn" layer per map; selectable and editable after creation.
- Undo/redo covers all drawing actions.

**Design spec:** Draw tools in the top toolbar as a grouped control (point, line, polygon, circle, marker, highlighter, text, image) with clear active state and cursor changes; vertices render as draggable handles; selection shows a bounding affordance with rotate/resize where relevant; contextual mini-toolbar near a selected element for quick color/delete. Snapping shows guide hints.

**Technical spec**
- Drawing layer on top of MapLibre (custom GL layer or a draw library adapted to MapLibre); `DrawnElement` entity per PRD §6 (`kind`, `geometry`, `style_json`, `label`, `notes`, `z_index`). All mutations flow through the CRDT document (ADR-002) — geometry here is small/editorial, so it lives in the doc (unlike bulk dataset geometry).
- Undo/redo via the CRDT's history or a command stack.

**Sub-tasks:** draw controller + modes · vertex editing · select/move/duplicate/delete · snapping · undo/redo · CRDT bindings for elements.
**Depends on:** OF-S2-4, OF-S4-2 **DoD:** master §4.5.

---

## OF-S7-2 — Geometry tools with measurement `5` `prio:P0` `lane:client` `type:feature`
**Story:** As a user, I want point, line, polygon, and circle tools that report measurements so my annotations are quantitative. (PRD §5.5)

**Acceptance criteria**
- Point/place marker; polyline with live length; polygon with live area and editable vertices; circle defined by a radius in a chosen unit (m/km/mi/ft).
- Measurements display during drawing and on selection; unit toggle respected (i18n, PRD §8).

**Design spec:** Live measurement tooltip follows the cursor while drawing; on selection, measurements appear in the contextual panel; circle tool shows a radius input field and a draggable radius handle.

**Technical spec:** Geodesic length/area computation (turf.js or server PostGIS for accuracy at scale); unit conversion utilities; circle stored as center+radius, rendered as a geodesic polygon.
**Sub-tasks:** point/line/polygon tools · circle tool + radius input · measurement compute + display · unit toggle.
**Depends on:** OF-S7-1 **DoD:** master §4.5.

---

## OF-S7-3 — Editorial tools: text, marker, highlighter, image `3` `prio:P1` `lane:ux` `type:feature`
**Story:** As a user, I want text labels, freeform markers/arrows, a highlighter, and image placement so I can annotate expressively. (PRD §5.5)

**Acceptance criteria**
- Text tool: place text anywhere with adjustable size, color, rotation.
- Marker/arrow: freeform highlight strokes/arrows, duplicable and repositionable.
- Highlighter: semi-transparent strokes that let the basemap show through.
- Image: place an image overlay on the map (basic; warping refined in S9).

**Design spec:** Each tool exposes only its relevant controls in the contextual mini-toolbar; text is directly editable on canvas; highlighter uses a multiply/transparent blend so the basemap reads through (master §5 tone).
**Technical spec:** Element `kind` variants with per-kind style schema and renderers; image overlay as a raster element referencing object storage.
**Sub-tasks:** text element + on-canvas edit · marker/arrow tool · highlighter blend · image placement · per-kind controls.
**Depends on:** OF-S7-1 **DoD:** master §4.5.

---

## OF-S7-4 — Drawn elements in legend & table `2` `prio:P1` `lane:client` `type:feature`
**Story:** As a user, I want my drawings to behave like a layer (legend entry + table) so they're managed consistently. (PRD §5.5/§5.6)

**Acceptance criteria**
- Drawn elements appear as a layer in the legend (toggle, reorder) and have a table view of their properties (label, notes, measurements).
**Technical spec:** Adapt the legend/table components to read `DrawnElement` collection as a pseudo-layer.
**Sub-tasks:** drawn-layer legend entry · drawn-elements table adapter.
**Depends on:** OF-S7-1, OF-S5-1 **DoD:** master §4.5.

---

### Sprint 7 exit criteria
All core drawing tools work with measurements, editable geometry, properties, and undo/redo; editorial tools (text/marker/highlighter/image) are available; drawn content participates in the legend and table. Drawing mutations are collaborative-ready for S8.
