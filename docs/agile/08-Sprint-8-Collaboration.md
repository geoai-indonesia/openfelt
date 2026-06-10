# Sprint 8 — Real-time Collaboration, Comments & Sharing

**Epics:** EP-6 Collaboration, EP-7 Comments, EP-8 Sharing (part 1) · **PRD:** §5.7–§5.9 · **Lanes:** collab, client, ux, platform
**Sprint Goal:** OpenFelt becomes multiplayer — two+ people co-edit a map in real time with presence; anyone can comment; and a map can be shared by link to a read-only viewer. This is the platform's defining milestone.
**Demo script:** Two browsers open the same map → see each other's named cursors + avatars → user A restyles a layer while user B draws a polygon, both persist with no conflict → drop a comment pinned to a feature, @mention, resolve → copy a "Viewer" link → open in a logged-out browser → map renders read-only with legend + comments, no edit access.

---

## OF-S8-1 — Realtime sync of the map document (CRDT) `8` `prio:P0` `lane:collab` `type:feature`
**Story:** As a collaborator, I want my edits to layers/styles/drawings/viewport to merge with others' in real time without overwrites. (PRD §5.7)

**Acceptance criteria**
- The map document (layers, styles, filters, drawn elements, basemap, legend, viewport defaults) syncs over WebSocket via the CRDT chosen in ADR-002.
- Concurrent edits to different objects both persist; concurrent edits to the same field converge deterministically; no lost updates.
- Edits propagate < 300 ms median (perf gate); document snapshots persist to Postgres; offline edits reconcile on reconnect (P1).

**Design spec:** Edits feel instantaneous/optimistic; a subtle "saved/synced" indicator; conflict resolution is invisible to users. Connection-lost banner with auto-reconnect.

**Technical spec**
- Yjs document bound to the app store; y-websocket (or chosen) provider; server persists periodic snapshots + awareness. Enforce the **boundary rule**: bulk dataset geometry stays in PostGIS/tiles, referenced by ID — only editorial/document state is in the CRDT. Authz at the socket: connection scoped to map + role.
**Sub-tasks:** CRDT doc binding for layers/styles/drawings/viewport · websocket provider + auth · snapshot persistence · reconnect/reconcile · latency benchmark.
**Depends on:** OF-S2-4, OF-S4-2, OF-S7-1 **DoD:** master §4.5 + perf gate.

---

## OF-S8-2 — Presence (cursors, avatars, selection awareness) `5` `prio:P0` `lane:collab` `type:feature`
**Story:** As a collaborator, I want to see who's here and what they're doing so we don't collide. (PRD §5.7)

**Acceptance criteria**
- Live named cursors with per-user color; avatar stack of active participants; selection halos show what others have selected; presence visible in the table too (P1).

**Design spec:** Cursor with name flag in the user's assigned color; avatar stack in the top toolbar with overflow count and hover names; selection halos use the collaborator's color; presence in table as colored row markers. Calm, non-distracting.
**Technical spec:** CRDT awareness protocol for cursor position, selection, and identity; throttle cursor broadcasts; color assignment per session.
**Sub-tasks:** cursor broadcast + render · avatar stack · selection awareness · table presence · color assignment.
**Depends on:** OF-S8-1 **DoD:** master §4.5.

---

## OF-S8-3 — Comments (anchored, threaded, mentions, resolve) `5` `prio:P1` `lane:client` `type:feature`
**Story:** As a reviewer, I want to leave threaded comments pinned to a place or feature so feedback has context. (PRD §5.8)

**Acceptance criteria**
- Place a comment pinned to a coordinate or a specific feature/element; reply in a thread; @mention members (notification sent); resolve/reopen.
- Comment pins persist across reloads at their location; resolved comments hide from default view; guests/anonymous can comment per sharing policy.

**Design spec:** Comment pins on the map; clicking opens a thread popover (master §5 panel styling); a comments panel/tab lists all threads with filters (open/resolved, mine/@me); composer with @mention autocomplete; clear resolved state.
**Technical spec:** `Comment` entity per PRD §6 (`anchor_json`, `parent_id`, `resolved`); comments synced via CRDT or a comments service + realtime channel; notification hook (in-app + email stub).
**Sub-tasks:** comment model + endpoints · pin placement + thread UI · @mention + notifications · resolve/reopen · comments panel/filters.
**Depends on:** OF-S8-1 **DoD:** master §4.5.

---

## OF-S8-4 — Sharing v1: roles, link share & read-only viewer `5` `prio:P0` `lane:platform` `type:feature`
**Story:** As an owner, I want to share a map by link with a role, and viewers to see a fast read-only map. (PRD §5.9)

**Acceptance criteria**
- Roles: Owner, Editor, Commenter, Viewer enforced on API + socket.
- Share-by-link with a default role and granular per-user invites; sharing policy: private / org / link / public.
- Public/link "Viewer" route renders read-only (legend, layers, comments per policy) without login; revoking the link blocks access.

**Design spec:** Share dialog from the top toolbar: policy selector, role default, per-person invite list, copyable link, and a clear "anyone with the link can view/comment/edit" summary line. Viewer mode hides editing chrome, keeps legend + (optional) comments; "Made with OpenFelt" attribution.
**Technical spec:** `Share` entity per PRD §6 (`kind`, `role`, `token`, `expires_at`); signed, scoped, expiring tokens; authorization middleware shared by REST + socket; the public viewer reuses the legend/render components (read-only build).
**Sub-tasks:** roles + authz middleware · share dialog UI · link/token issuance + revoke · public viewer route (read-only) · policy enforcement on socket.
**Depends on:** OF-S8-1, OF-S4-3 **DoD:** master §4.5 + security gate (master §7).

---

### Sprint 8 exit criteria
Real-time multiplayer editing with presence works within the latency budget and the CRDT boundary rule; comments are anchored, threaded, and resolvable; maps can be shared by link with enforced roles and viewed read-only without login. This is the v1 "defining feature" milestone — protect its scope.
