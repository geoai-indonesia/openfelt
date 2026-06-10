/**
 * Logical schema of the collaborative **map document** (the Yjs doc), defined in
 * the Sprint 2 CRDT spike (OF-S2-4, ADR-002) ahead of the Sprint 8 build.
 *
 * THE BOUNDARY RULE (CLAUDE.md §4.1): bulk dataset feature geometry is NEVER in
 * this document — layers reference a dataset by `datasetId`; geometry lives in
 * PostGIS and is served as MVT tiles. Only editorial/document state is here.
 *
 * These interfaces describe the plain-object projection; the live document is a
 * `Y.Map` tree synced over a y-websocket provider.
 */

import type { CustomBasemap, SharingPolicy, Viewport } from "./index";

export type GeometryType = "point" | "line" | "polygon" | "raster" | "unknown";

export interface LayerNode {
  id: string;
  /** Reference to the PostGIS dataset; its geometry stays server-side. */
  datasetId: string;
  name: string;
  geometryType: GeometryType;
  /** OpenFelt style IR (Sprint 6) that compiles to the MapLibre style spec. */
  styleJson: unknown;
  filterJson: unknown | null;
  opacity: number;
  minZoom: number | null;
  maxZoom: number | null;
  zIndex: number;
  visible: boolean;
}

export type DrawnKind =
  | "point"
  | "line"
  | "polygon"
  | "circle"
  | "marker"
  | "highlight"
  | "text"
  | "image";

export interface DrawnElementNode {
  id: string;
  kind: DrawnKind;
  /** Small editorial geometry — lives in the doc (unlike bulk dataset geometry). */
  geometry: unknown;
  styleJson: unknown;
  label: string | null;
  notes: string | null;
  zIndex: number;
}

export interface CommentNode {
  id: string;
  authorId: string;
  parentId: string | null;
  body: string;
  anchor: { lng: number; lat: number } | { featureRef: string };
  resolved: boolean;
  createdAt: string;
}

/** The root collaborative document (one per map). */
export interface MapDocCRDT {
  title: string;
  viewport: Viewport;
  basemapId: string;
  basemapLabels: boolean;
  customBasemap: CustomBasemap | null;
  sharingPolicy: SharingPolicy;
  layers: LayerNode[];
  drawnElements: DrawnElementNode[];
  comments: CommentNode[];
}

/** Ephemeral presence (awareness protocol) — broadcast, never persisted. */
export interface PresenceState {
  userId: string;
  name: string;
  color: string;
  cursor: { lng: number; lat: number } | null;
  selection: string[]; // ids of selected layers/elements
}

/** Authoritative state-boundary lists (ADR-002). */
export const IN_CRDT = [
  "title",
  "viewport defaults",
  "basemap (+ labels, custom)",
  "legend",
  "layer list + per-layer style/filter/order/visibility/opacity/zoom-range",
  "drawn elements",
  "comments",
] as const;

export const IN_POSTGIS_OR_TILES = [
  "dataset feature geometry + attributes (referenced by datasetId)",
  "vector tiles (MVT)",
  "raster COGs",
  "periodic CRDT document snapshots",
] as const;
