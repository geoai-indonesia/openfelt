# Sprint 10 — Spatial Analysis & Geoprocessing

**Epic:** EP-5 Data Table & Spatial Analysis (part 2) · **PRD:** §5.6 · **Lanes:** geodata, client, ux
**Sprint Goal:** Make common geoprocessing approachable — buffer, spatial join, filter-by-shape, dissolve/aggregate, centroid, measure, and summary statistics — with heavy operations running async and producing new layers.
**Demo script:** Select a points layer → Buffer 500 m → new polygon layer appears → Spatial join points into district polygons → district names attached → draw a polygon → "filter features within this shape" → table + map filter to those inside → view summary stats for a column.

---

## OF-S10-1 — Analysis framework & job runner `5` `prio:P1` `lane:geodata` `type:feature`
**Story:** As a user, I want analysis operations to run reliably (including on big data) and produce new layers so my workflow is non-destructive. (PRD §5.6)

**Acceptance criteria**
- An analysis panel lists available operations with parameter forms; running an op creates an async job with progress and produces a new `Dataset`/`Layer` (source unchanged).
- Failures report clear errors; results are styled and added to the map on completion.

**Design spec:** "Analyze" entry opens a panel of operation cards grouped by category (Proximity, Overlay, Aggregate, Measure); each card opens a parameter form (inputs, distance/unit, output name) with a run button; progress shown in the same async tray as ingest; result layer flies into view.
**Technical spec:** Reuse the S3 job queue/worker; operations implemented via PostGIS (ST_Buffer, ST_Intersection, ST_Union/dissolve, ST_Centroid, ST_Within) and/or GeoPandas/Shapely for complex cases; outputs persisted as new datasets.
**Sub-tasks:** analysis panel UI · operation registry + param forms · job runner integration · result-layer creation · error handling.
**Depends on:** OF-S5-2, OF-S4-1 **DoD:** master §4.5 + perf gate.

---

## OF-S10-2 — Core operations: buffer, spatial join, dissolve, centroid `8` `prio:P1` `lane:geodata` `type:feature`
**Story:** As an analyst, I want the most common geoprocessing operations so I can derive insight without desktop GIS. (PRD §5.6)

**Acceptance criteria**
- Buffer (distance + unit, optionally per-feature by attribute); Spatial join (attach attributes by spatial relationship: within/intersects/nearest); Dissolve/aggregate (merge by attribute with summary aggregations); Centroid.
- Results are correct against known fixtures; large inputs complete async within the perf budget.

**Design spec:** Each op's form previews expected output type; spatial join lets the user pick the relationship and which attributes to carry; dissolve lets the user choose the group-by field and aggregations (sum/avg/count/min/max).
**Technical spec:** PostGIS-backed implementations with spatial indexes; validate CRS; chunk very large jobs. Unit-tested against fixture datasets (becomes a lab).
**Sub-tasks:** buffer op · spatial join op · dissolve/aggregate op · centroid op · fixtures + tests.
**Depends on:** OF-S10-1 **DoD:** master §4.5.

---

## OF-S10-3 — Filter-by-shape & measure `3` `prio:P1` `lane:client` `type:feature`
**Story:** As a user, I want to filter features by a drawn shape or another layer, and measure distances/areas ad hoc, so spatial questions are quick. (PRD §5.6)

**Acceptance criteria**
- Select/draw a shape (or pick a polygon layer) → filter another layer to features within/intersecting it → map + table update live.
- A measure tool reports distance along a path and area of a region without creating permanent geometry.

**Design spec:** "Filter within shape" available from a drawn polygon's context menu and the filter builder; measure tool shows a running readout; both respect the unit toggle.
**Technical spec:** Spatial predicate filter integrated with the S5 filter model (extends `filter_json` with a spatial clause); measure uses turf/PostGIS.
**Sub-tasks:** spatial filter clause · filter-by-shape UI · measure tool · live update wiring.
**Depends on:** OF-S5-2, OF-S7-2 **DoD:** master §4.5.

---

## OF-S10-4 — Summary statistics `2` `prio:P2` `lane:client` `type:feature`
**Story:** As a user, I want quick summary stats for a column (count, min/max, mean, median, distribution) so I understand my data. (PRD §5.6)

**Acceptance criteria:** Selecting a numeric column shows summary stats + a small histogram; categorical columns show value counts.
**Technical spec:** Server-side aggregation over the dataset; reuse the histogram component from S6 graduated styling.
**Sub-tasks:** stats endpoint · stats/histogram UI.
**Depends on:** OF-S5-1 **DoD:** master §4.5.

---

### Sprint 10 exit criteria
Users can run the common geoprocessing operations through an approachable UI, with heavy jobs async and non-destructive (new layers); filter-by-shape and measure make spatial questions quick; summary stats aid exploration. Operations are fixture-tested (and double as lab exercises).
