# OpenFelt Web

React + TypeScript + Vite SPA. Consumes the design system (`@openfelt/ui`) and
shared types (`@openfelt/shared`) from the workspace.

## Layout
```
src/
  main.tsx · router.tsx      entry + routes
  lib/api.ts                 fetch wrapper (credentials + CSRF) — unit-tested
  store/auth.ts              Zustand auth store (session restore, sign in/out)
  components/                ProtectedRoute, TopBar
  pages/                     SignInPage, DashboardPage, MapPage, StyleguidePage
```

`/styleguide` renders the design-system kit. The `MapPage` editor shell persists
title + viewport with debounced autosave; the real MapLibre canvas lands in
Sprint 2.

## Develop
```bash
pnpm install            # from repo root
pnpm --filter @openfelt/web dev      # http://localhost:5173
pnpm --filter @openfelt/web test     # vitest
pnpm --filter @openfelt/web build
```
Set `VITE_API_BASE_URL` (default `http://localhost:8000`).
