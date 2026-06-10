# Sprint 6 — Styling (Preset Editor & Auto-Style)

**Epic:** EP-3 Styling (part 1) · **PRD:** §5.4 · **Lanes:** ux, client, geodata
**Sprint Goal:** A non-expert can produce a publishable, well-styled map in seconds — single, categorical, graduated (choropleth), heatmap, and clustering presets — with smart auto-styling on upload.
**Demo script:** Upload a points dataset → auto-styled sensibly → switch to "style by category" on a column → distinct colorblind-safe colors + legend entries → switch to graduated on a numeric column → choose bins → heatmap toggle for dense points → clustering for many points → every change previews live.

---

## OF-S6-1 — Style editor framework & single style `5` `prio:P0` `lane:client` `type:feature`
**Story:** As a user, I want a style panel to control fill, stroke, color, opacity, size, and labels so my layer looks the way I want. (PRD §5.4)

**Acceptance criteria**
- Selecting a layer opens the style editor (right panel) with controls appropriate to geometry type.
- Single-style controls: fill color, stroke color/width, opacity, point size/shape, label field + text style.
- Every change previews live on the map and updates the legend.

**Design spec:** Right contextual panel (master §5) with a style-type selector at top (Single · Categories · Graduated · Heatmap · Clusters), then context-specific controls grouped under clear sections; color pickers default to the colorblind-safe palette; live preview, no apply. Compact, scannable controls with sensible defaults.

**Technical spec**
- `style_json` schema on `Layer` (an OpenFelt style IR) that compiles to MapLibre paint/layout properties; pluggable style-type modules. Legend renderer (S4) reads the same IR.
**Sub-tasks:** style IR schema · editor panel framework · single-style controls · label controls · MapLibre compiler · live preview wiring.
**Depends on:** OF-S4-3 **DoD:** master §4.5.

---

## OF-S6-2 — Categorical & graduated (choropleth) styling `5` `prio:P0` `lane:client` `type:feature`
**Story:** As an analyst, I want to color features by a category or by numeric bins so the map communicates patterns. (PRD §5.4)

**Acceptance criteria**
- "Style by category": pick a column → N distinct colors + N legend entries, with an "other"/overflow bucket beyond a cap.
- "Graduated/choropleth": pick a numeric column → choose classification (quantile, equal interval, natural breaks) and bin count → color ramp applied; legend shows ranges.
- Ramp library includes colorblind-safe options; counts/ranges computed server-side for accuracy.

**Design spec:** Category list with editable color per value and drag-to-reorder; graduated control with method dropdown, bin-count stepper, ramp picker (gradient swatches), and a small histogram of the data distribution to guide bin choice. Legend mirrors exactly.

**Technical spec**
- Classification computed via PostGIS/SQL (quantile/jenks) on the dataset; ramp interpolation in the style IR; data-driven MapLibre expressions for fill. Cache class breaks per (layer, column, method, bins).
**Sub-tasks:** classification service (quantile/equal/jenks) · category builder UI · graduated UI + histogram · ramp library (colorblind-safe) · expression compiler · legend ranges.
**Depends on:** OF-S6-1, OF-S5-1 **DoD:** master §4.5.

---

## OF-S6-3 — Heatmap & clustering `3` `prio:P1` `lane:client` `type:feature`
**Story:** As a user with dense points, I want heatmap and clustering styles so the map stays readable. (PRD §5.4)

**Acceptance criteria**
- Heatmap style with adjustable radius/intensity/ramp; clustering with adjustable radius and cluster count labels; both toggle cleanly back to point styles.

**Design spec:** Heatmap controls: radius, intensity, ramp; cluster controls: cluster radius, color/size by count, show counts. Clusters expand on zoom; clicking a cluster zooms to its bounds.
**Technical spec:** MapLibre heatmap layer and cluster source options; cluster interactions wired to map zoom.
**Sub-tasks:** heatmap controls + render · cluster source config · cluster interactions · toggle logic.
**Depends on:** OF-S6-1 **DoD:** master §4.5.

---

## OF-S6-4 — Auto-style on upload `3` `prio:P0` `lane:geodata` `type:feature`
**Story:** As a user, I want sensible default styling chosen for me on upload so my data looks good with zero effort. (PRD §5.2/§5.4)

**Acceptance criteria**
- On ingest, the system picks a style based on geometry type and attribute characteristics (e.g., few distinct values → category; numeric → graduated; many points → cluster/heatmap suggestion).
- Defaults use colorblind-safe palettes; the user can override in one click.

**Technical spec:** Heuristic in the ingest/ layer-creation step using column stats (cardinality, type) computed during S3/S4; emits a starting `style_json`.
**Sub-tasks:** column-stat profiling · auto-style heuristic · default palette assignment · integration with layer creation.
**Depends on:** OF-S6-2, OF-S3-3 **DoD:** master §4.5.

---

### Sprint 6 exit criteria
Users can apply single, categorical, graduated, heatmap, and cluster styles with live preview and accurate legends; uploads arrive pre-styled sensibly; all palettes are colorblind-safe and contrast-checked. The "publishable in seconds" goal is met for styling.
