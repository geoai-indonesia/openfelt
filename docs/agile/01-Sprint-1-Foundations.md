# Sprint 1 — Foundations I

**Epic:** EP-0 Platform Foundations · **PRD:** §4, §5.1 · **Lanes:** platform, ux, geodata
**Sprint Goal:** A developer can clone the repo, run one command to bring up the whole stack, sign in, and create/open an empty map that persists.
**Demo script:** `docker compose up` → open app → sign in with email/OAuth → click "New map" → blank map opens at a default viewport → reload → same map reopens.

---

## OF-S1-1 — One-command local dev stack `5` `prio:P0` `lane:platform` `type:chore`
**Story:** As a contributor, I want to start the full stack locally with one command so I can develop and run labs quickly (PRD success metric: < 30 min to stand up).

**Acceptance criteria**
- `docker compose up` starts: web app, API, PostgreSQL+PostGIS, Redis, MinIO (S3), and a worker container.
- Health endpoints for API and worker return ready; a `make seed` / `npm run seed` loads demo users and a sample dataset.
- README documents prerequisites, env vars, and ports; first run succeeds on macOS/Linux/WSL.

**Design spec:** N/A (infra). Provide a developer-facing console/log convention so output is readable.

**Technical spec**
- Monorepo layout: `/apps/web`, `/apps/api`, `/apps/worker`, `/packages/shared` (types), `/infra` (compose, helm later).
- PostGIS image with extensions enabled via init SQL (`postgis`, `pg_trgm`). MinIO with a pre-created bucket. Redis for queue.
- `.env.example` with all config; 12-factor config loading. Choose API language now (Node/TS or Python/FastAPI) and record as **ADR-001**.

**Sub-tasks:** compose file · service Dockerfiles · DB init/migrations runner · seed script · README quickstart · CI pipeline (lint+test+build).
**Depends on:** — **DoD:** master §4.5.

---

## OF-S1-2 — Authentication & sessions `5` `prio:P0` `lane:platform` `type:feature`
**Story:** As a user, I want to sign up / sign in (email + at least one OAuth provider) so my maps are tied to my account.

**Acceptance criteria**
- Email magic-link or password sign-in **and** one OAuth provider (e.g., Google/GitHub) work.
- Sessions persist across reloads; sign-out clears them; unauthenticated users hitting an app route are redirected to sign-in.
- A `User` and default personal `Organization` are created on first sign-in.

**Design spec:** Minimal, centered auth screen on a muted map-texture background; product wordmark; single primary button per provider; clear error and loading states; respects the grayscale-with-one-accent system (master §5).

**Technical spec**
- OIDC via Auth.js/Keycloak (per ADR-001 stack). Server sessions (httpOnly cookies) or JWT with refresh; CSRF protection.
- Tables: `User`, `Organization`, `Membership(role)` per PRD §6. Seed an org on signup.

**Sub-tasks:** auth provider integration · session middleware · user/org bootstrap · auth UI screens · route guards.
**Depends on:** OF-S1-1 **DoD:** master §4.5.

---

## OF-S1-3 — Map document CRUD + autosave skeleton `5` `prio:P0` `lane:platform` `type:feature`
**Story:** As a user, I want to create, open, rename, and delete a map so I have a persistent canvas to work in.

**Acceptance criteria**
- `POST /api/maps` creates a map with a unique URL; `GET` opens it; `PATCH` renames; `DELETE` removes (with confirm).
- A new map stores a default `viewport_json` and reopens to the exact same viewport.
- Authorization: only members of the map's org with the right role can read/modify (row-level check).

**Design spec:** "New map" primary action; rename inline (click title); destructive delete behind a confirm dialog with clear copy.

**Technical spec**
- `Map` entity per PRD §6. Establish the autosave contract now (debounced PATCH of viewport/title) even before realtime; this becomes CRDT-backed in S8.
- Consistent error envelope `{error, code, detail}`; OpenAPI stub generated.

**Sub-tasks:** map model + migration · CRUD endpoints + authz · autosave client hook · map title/rename UI · delete confirm.
**Depends on:** OF-S1-2 **DoD:** master §4.5.

---

## OF-S1-4 — Design system foundation (spike + kit) `3` `prio:P0` `lane:ux` `type:design`
**Story:** As a designer/engineer, I want shared tokens and base components so every later feature is visually consistent.

**Acceptance criteria**
- Design tokens (color, type scale, spacing, elevation, radius, motion) defined in code and Figma; AA contrast verified.
- Base components shipped: button, input, select, dialog, panel/sheet shell, toast, avatar, tooltip.
- A `/styleguide` route renders the kit for visual QA.

**Design spec:** Establish the map-forward language from master §5: translucent floating panels, single accent, neutral grayscale, humanist sans, tabular numerals. Define light theme now, dark-theme tokens reserved.

**Technical spec:** Token source of truth (CSS vars / Tailwind config / theme object) consumed by React; component library in `/packages/ui`; Storybook or `/styleguide` page.
**Sub-tasks:** token definitions · core components · styleguide page · contrast audit.
**Depends on:** OF-S1-1 **DoD:** master §4.5.

---

### Sprint 1 exit criteria
One-command stack runs in CI and locally; a signed-in user can create/open/rename/delete a persistent (empty) map; the design kit and tokens are live in `/styleguide`. ADR-001 (stack/language) merged.
