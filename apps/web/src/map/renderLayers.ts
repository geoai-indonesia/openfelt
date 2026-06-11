import type { GeoJSONFeatureCollection, Layer } from "@openfelt/shared";
import type { LayerSpecification, Map as MlMap } from "maplibre-gl";

/** A data layer to render. `data` is the GeoJSON for small layers; for tiled
 * layers (layer.tiled) it is null and an MVT vector source is used instead. */
export interface DataLayer {
  layer: Layer;
  data: GeoJSONFeatureCollection | null;
}

export function sourceId(layerId: string): string {
  return `ds-${layerId}`;
}

const SUFFIXES = ["circle", "line", "fill", "outline"];

/** Compile our style IR to one or more MapLibre layer specs. Tiled layers add
 * the MVT `source-layer` ("features"). */
export function mapLibreLayers(layer: Layer): LayerSpecification[] {
  const src = sourceId(layer.id);
  const s = layer.style;
  const k = layer.opacity ?? 1;
  const sl = layer.tiled ? { "source-layer": "features" } : {};
  if (s.type === "circle") {
    return [
      {
        id: `${layer.id}-circle`,
        type: "circle",
        source: src,
        ...sl,
        paint: {
          "circle-color": s.color,
          "circle-radius": s.radius ?? 5,
          "circle-opacity": (s.opacity ?? 0.9) * k,
          "circle-stroke-color": s.strokeColor ?? "#ffffff",
          "circle-stroke-width": s.strokeWidth ?? 1,
        },
      } as LayerSpecification,
    ];
  }
  if (s.type === "line") {
    return [
      {
        id: `${layer.id}-line`,
        type: "line",
        source: src,
        ...sl,
        paint: {
          "line-color": s.color,
          "line-width": s.width ?? 2,
          "line-opacity": (s.opacity ?? 0.95) * k,
        },
      } as LayerSpecification,
    ];
  }
  return [
    {
      id: `${layer.id}-fill`,
      type: "fill",
      source: src,
      ...sl,
      paint: { "fill-color": s.color, "fill-opacity": (s.opacity ?? 0.35) * k },
    } as LayerSpecification,
    {
      id: `${layer.id}-outline`,
      type: "line",
      source: src,
      ...sl,
      paint: { "line-color": s.strokeColor ?? s.color, "line-width": s.strokeWidth ?? 1 },
    } as LayerSpecification,
  ];
}

export function removeDataLayer(map: MlMap, layerId: string): void {
  for (const suffix of SUFFIXES) {
    const id = `${layerId}-${suffix}`;
    if (map.getLayer(id)) map.removeLayer(id);
  }
  const src = sourceId(layerId);
  if (map.getSource(src)) map.removeSource(src);
}

/** Apply live, mutable layer state (visibility, opacity, zoom range) to the
 * existing MapLibre layers without recreating them (OF-S4-2). */
export function applyLayerProps(map: MlMap, layer: Layer): void {
  const visibility = layer.visible ? "visible" : "none";
  const minzoom = layer.min_zoom ?? 0;
  const maxzoom = layer.max_zoom ?? 24;
  const s = layer.style;
  const k = layer.opacity ?? 1;
  const id = layer.id;

  for (const suffix of SUFFIXES) {
    const lid = `${id}-${suffix}`;
    if (!map.getLayer(lid)) continue;
    map.setLayoutProperty(lid, "visibility", visibility);
    map.setLayerZoomRange(lid, minzoom, maxzoom);
  }
  if (s.type === "circle" && map.getLayer(`${id}-circle`)) {
    map.setPaintProperty(`${id}-circle`, "circle-opacity", (s.opacity ?? 0.9) * k);
    map.setPaintProperty(`${id}-circle`, "circle-stroke-opacity", k);
  } else if (s.type === "line" && map.getLayer(`${id}-line`)) {
    map.setPaintProperty(`${id}-line`, "line-opacity", (s.opacity ?? 0.95) * k);
  } else {
    if (map.getLayer(`${id}-fill`))
      map.setPaintProperty(`${id}-fill`, "fill-opacity", (s.opacity ?? 0.35) * k);
    if (map.getLayer(`${id}-outline`)) map.setPaintProperty(`${id}-outline`, "line-opacity", k);
  }
}
