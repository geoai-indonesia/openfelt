# Sprint 5 — Data Table View & Filtering

**Epic:** EP-5 Data Table & Spatial Analysis (part 1) · **PRD:** §5.6 · **Lanes:** client, geodata, ux
**Sprint Goal:** Every vector layer has a spreadsheet-like table that the user can sort, search, filter, and edit — and filters drive the map live (and vice-versa, selection syncs both ways).
**Demo script:** Open a layer's table from the bottom sheet → sort a column → search → add a filter (`population > 10000`) → map updates instantly to matching features → click a map feature → its row highlights → edit a cell → map label updates.

---

## OF-S5-1 — Table view (bottom sheet, virtualized) `5` `prio:P0` `lane:client` `type:feature`
**Story:** As a user, I want to see my layer's attributes in a table so I can explore and validate data without leaving the map. (PRD §5.6)

**Acceptance criteria**
- Opening a layer's table slides up a bottom sheet showing all attribute columns and rows.
- Handles large datasets via virtualization/paging without freezing; scroll, resize the sheet.
- Sort by column; full-text search across columns; rename and reorder columns.

**Design spec:** Bottom sheet (master §5) with a drag handle to resize/maximize; spreadsheet aesthetic — tabular numerals, sticky header row, zebra-free clean rows, column dividers; per-column header menu (sort asc/desc, rename, filter, hide); a tab strip if multiple layers' tables are open. Row hover and selected-row states echo the map selection color.

**Technical spec**
- Backed by `GET /api/datasets/{id}/features` (S4) with server-side sort/search/paging; virtualized rendering (e.g., react-virtual). Column metadata (order, rename) stored on the layer (collaborative).
**Sub-tasks:** bottom-sheet shell · virtualized grid · column header menu · server sort/search wiring · column rename/reorder persistence.
**Depends on:** OF-S4-4 **DoD:** master §4.5.

---

## OF-S5-2 — Filtering (UI + live map sync) `5` `prio:P0` `lane:client` `type:feature`
**Story:** As a user, I want to filter features by attribute conditions so the map and table show only what matters. (PRD §5.6)

**Acceptance criteria**
- Add filters via right-click on a column header **and** via a Filter tab in the style editor.
- Conditions support numeric (>, <, between), string (equals, contains, in), and null checks; multiple conditions combine (AND/OR).
- Map and table update immediately; filter state persists and is collaborative; active filters are clearly indicated.

**Design spec:** Filter builder as stacked condition rows (field · operator · value) with add/remove and an AND/OR toggle; a filter chip/badge on filtered layers in the legend and on the table tab; "clear filters" affordance. Live preview — no apply button.

**Technical spec**
- Filter model `filter_json` on `Layer`; compiles to (a) the feature-query filter for the table and (b) a MapLibre filter expression / tile-query predicate for the map so both stay consistent. Indexed JSONB for performance.
**Sub-tasks:** filter model + parser · filter builder UI · right-click entry · MapLibre filter compilation · legend/table filter indicators · persistence.
**Depends on:** OF-S5-1 **DoD:** master §4.5.

---

## OF-S5-3 — Selection sync & inline edit `3` `prio:P1` `lane:client` `type:feature`
**Story:** As a user, I want clicking a feature to highlight its row (and vice-versa) and to edit attribute values inline so I can correct and enrich data. (PRD §5.6)

**Acceptance criteria**
- Selecting a feature on the map highlights its table row and scrolls to it; selecting a row highlights the feature.
- Inline cell edit writes back to the feature's properties; map labels/styling react to the change.
- Edits are permission-gated (Editor+) and audit-logged.

**Design spec:** Shared selection color across map (feature halo) and table (row highlight); double-click cell to edit with type-aware input; save on blur/enter, cancel on escape; subtle saved confirmation.

**Technical spec:** Feature update endpoint `PATCH /api/datasets/{id}/features/{fid}`; updates PostGIS `properties` JSONB and invalidates affected tiles; selection state in client store mapped between map and table.
**Sub-tasks:** map↔table selection bus · inline edit cell · feature PATCH endpoint · tile invalidation on edit · authz check.
**Depends on:** OF-S5-1 **DoD:** master §4.5.

---

### Sprint 5 exit criteria
Each vector layer has a performant, editable table; filtering works from both the column menu and the style editor and drives map + table live; selection is synchronized both directions. The data exploration loop is complete and feeds styling (S6) and analysis (S10).
