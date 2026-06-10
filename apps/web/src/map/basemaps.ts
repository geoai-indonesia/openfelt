import type { CustomBasemap } from "@openfelt/shared";
import type { StyleSpecification } from "maplibre-gl";

/**
 * Basemap registry (OF-S2-2). Built-ins are open XYZ raster sources with correct
 * attribution. Label toggle is supported on the CARTO basemaps (swap the
 * `_all`/`_nolabels` variants); for sources with baked-in labels the toggle is
 * disabled. MVT/style-URL basemaps can be added here later without touching the UI.
 */

export interface BasemapDef {
  id: string;
  label: string;
  /** Whether the label-visibility toggle has any effect for this basemap. */
  supportsLabels: boolean;
}

export const BASEMAPS: BasemapDef[] = [
  { id: "light", label: "Light", supportsLabels: true },
  { id: "dark", label: "Dark", supportsLabels: true },
  { id: "streets", label: "Streets", supportsLabels: false },
  { id: "google", label: "Google", supportsLabels: false },
  { id: "satellite", label: "Satellite", supportsLabels: false },
  { id: "terrain", label: "Terrain", supportsLabels: false },
];

const OSM_ATTR = "© OpenStreetMap contributors";
const CARTO_ATTR = "© OpenStreetMap contributors, © CARTO";
const ESRI_ATTR = "Imagery © Esri, Maxar, Earthstar Geographics";
const OTM_ATTR = "© OpenTopoMap (CC-BY-SA), © OpenStreetMap contributors";
const GOOGLE_ATTR = "© Google";

function rasterStyle(tiles: string[], attribution: string, maxzoom = 19): StyleSpecification {
  return {
    version: 8,
    sources: {
      base: { type: "raster", tiles, tileSize: 256, attribution, maxzoom },
    },
    layers: [{ id: "base", type: "raster", source: "base" }],
  };
}

function cartoTiles(variant: string): string[] {
  return ["a", "b", "c", "d"].map(
    (s) => `https://${s}.basemaps.cartocdn.com/${variant}/{z}/{x}/{y}.png`,
  );
}

export function supportsLabels(basemapId: string): boolean {
  return BASEMAPS.find((b) => b.id === basemapId)?.supportsLabels ?? false;
}

export function buildStyle(
  basemapId: string,
  labels: boolean,
  custom: CustomBasemap | null,
): StyleSpecification {
  if (basemapId === "custom") {
    return custom
      ? rasterStyle([custom.url], custom.attribution || "Custom source")
      : rasterStyle(cartoTiles("light_all"), CARTO_ATTR);
  }
  switch (basemapId) {
    case "dark":
      return rasterStyle(cartoTiles(labels ? "dark_all" : "dark_nolabels"), CARTO_ATTR);
    case "streets":
      return rasterStyle(["https://tile.openstreetmap.org/{z}/{x}/{y}.png"], OSM_ATTR);
    case "google":
      // Google "vt" roadmap tiles (lyrs=m). The endpoint returns
      // access-control-allow-origin:*, so MapLibre can texture them directly.
      return rasterStyle(
        ["0", "1", "2", "3"].map(
          (s) => `https://mt${s}.google.com/vt/lyrs=m&x={x}&y={y}&z={z}`,
        ),
        GOOGLE_ATTR,
        20,
      );
    case "satellite":
      return rasterStyle(
        [
          "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        ],
        ESRI_ATTR,
      );
    case "terrain":
      return rasterStyle(
        ["a", "b", "c"].map((s) => `https://${s}.tile.opentopomap.org/{z}/{x}/{y}.png`),
        OTM_ATTR,
        17,
      );
    case "light":
    default:
      return rasterStyle(cartoTiles(labels ? "light_all" : "light_nolabels"), CARTO_ATTR);
  }
}

const PRIVATE_HOST = [
  /^localhost$/i,
  /^127\./,
  /^10\./,
  /^192\.168\./,
  /^172\.(1[6-9]|2\d|3[01])\./,
  /^169\.254\./,
  /^0\.0\.0\.0$/,
  /^::1$/,
  /^\[?::1\]?$/,
];

/** Client-side SSRF/format guard for custom tile URLs. Returns an error string
 * or null if valid. (Server-side validation also applies when we proxy tiles.) */
export function validateTileUrl(url: string): string | null {
  let parsed: URL;
  try {
    parsed = new URL(url);
  } catch {
    return "Enter a valid URL";
  }
  if (parsed.protocol !== "https:") return "URL must use https://";
  if (!/\{z\}/.test(url) || !/\{x\}/.test(url) || !/\{y\}/.test(url)) {
    return "URL must contain {z}, {x} and {y} placeholders";
  }
  if (PRIVATE_HOST.some((re) => re.test(parsed.hostname))) {
    return "Internal/private hosts are not allowed";
  }
  return null;
}
