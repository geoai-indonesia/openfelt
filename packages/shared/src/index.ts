/**
 * Cross-cutting types shared between the web client and (later) generated API
 * types. Mirrors the API's Pydantic schemas. The CRDT map-document schema and
 * style IR will also live here from Sprint 2/6 (CLAUDE.md §6).
 */

export type SharingPolicy = "private" | "org" | "link" | "public";

export interface Viewport {
  /** [lng, lat] */
  center: [number, number];
  zoom: number;
  bearing: number;
  pitch: number;
}

export const DEFAULT_VIEWPORT: Viewport = {
  center: [0, 20],
  zoom: 1.5,
  bearing: 0,
  pitch: 0,
};

export interface User {
  id: string;
  email: string;
  name: string;
  avatar_url: string | null;
}

export interface AuthResponse {
  user: User;
  csrf_token: string;
}

export interface CustomBasemap {
  url: string;
  attribution: string;
}

export interface MapSummary {
  id: string;
  title: string;
  basemap_id: string;
  sharing_policy: SharingPolicy;
  owner_id: string;
  updated_at: string;
}

export interface MapDoc {
  id: string;
  org_id: string;
  owner_id: string;
  title: string;
  description: string | null;
  viewport: Viewport;
  basemap_id: string;
  basemap_labels: boolean;
  custom_basemap: CustomBasemap | null;
  logo_url: string | null;
  sharing_policy: SharingPolicy;
  created_at: string;
  updated_at: string;
}

export type DatasetStatus = "processing" | "ready" | "error";

export interface Dataset {
  id: string;
  name: string;
  status: DatasetStatus;
  original_format: string | null;
  original_crs: string | null;
  feature_count: number | null;
  geometry_type: string | null;
  bbox: [number, number, number, number] | null;
  error_message: string | null;
}

export interface LayerStyle {
  type: "circle" | "line" | "fill";
  color: string;
  opacity?: number;
  radius?: number;
  width?: number;
  strokeColor?: string;
  strokeWidth?: number;
}

export interface Layer {
  id: string;
  map_id: string;
  dataset_id: string | null;
  name: string;
  geometry_type: string | null;
  style: LayerStyle;
  opacity: number;
  min_zoom: number | null;
  max_zoom: number | null;
  z_index: number;
  visible: boolean;
  feature_count: number | null;
  /** Dataset extent [minx,miny,maxx,maxy] (EPSG:4326) for "zoom to layer". */
  bbox: [number, number, number, number] | null;
  /** True when this layer should render as MVT tiles instead of GeoJSON (ADR-003). */
  tiled: boolean;
}

export interface GeoJSONFeature {
  type: "Feature";
  id?: string;
  geometry: unknown;
  properties: Record<string, unknown> | null;
}

export interface GeoJSONFeatureCollection {
  type: "FeatureCollection";
  features: GeoJSONFeature[];
}

/** The canonical error envelope returned by the API (CLAUDE.md §8). */
export interface ApiErrorBody {
  error: string;
  code: string;
  detail?: unknown;
}

// Collaborative map-document schema (CRDT) — see crdt.ts (ADR-002).
export * from "./crdt";
