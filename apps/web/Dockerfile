# OpenFelt web (dev server). Build context is the repo root so workspace
# packages (@openfelt/ui, @openfelt/shared) are available to pnpm.
FROM node:24-slim

RUN corepack enable

WORKDIR /app

COPY pnpm-workspace.yaml package.json tsconfig.base.json ./
COPY packages ./packages
COPY apps/web ./apps/web

RUN pnpm install

EXPOSE 5173
CMD ["pnpm", "--filter", "@openfelt/web", "dev", "--host", "0.0.0.0"]
