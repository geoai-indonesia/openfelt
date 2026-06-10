-- OpenFelt — Postgres init (runs once on first container start).
-- Enables the spatial + text-search extensions the platform relies on.
-- Geometry columns (PostGIS) come online in Sprint 3 (Feature store);
-- they are enabled here so migrations can use them from the start.

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
