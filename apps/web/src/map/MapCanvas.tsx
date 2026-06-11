import type { CustomBasemap, Viewport } from "@openfelt/shared";
import maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import { useEffect, useRef, useState } from "react";

import { BASE_URL } from "../lib/api";
import { buildStyle } from "./basemaps";
import type { DataLayer } from "./renderLayers";
import { applyLayerProps, mapLibreLayers, removeDataLayer, sourceId } from "./renderLayers";

const EMPTY_FC = { type: "FeatureCollection", features: [] } as const;

interface MapCanvasProps {
  initialViewport: Viewport;
  basemapId: string;
  labels: boolean;
  customBasemap: CustomBasemap | null;
  dataLayers: DataLayer[];
  fitBbox: [number, number, number, number] | null;
  onViewportChange: (v: Viewport) => void;
}

type SourceData = maplibregl.GeoJSONSourceSpecification["data"];
type Style = maplibregl.StyleSpecification;

function styleKey(basemapId: string, labels: boolean, custom: CustomBasemap | null): string {
  return `${basemapId}|${labels}|${custom?.url ?? ""}`;
}

/**
 * setStyle transformStyle callback: carry the uploaded data sources/layers
 * (ids prefixed `ds-`) from the old style into the new basemap style so they
 * survive a basemap swap atomically — no flash-out, no timing race.
 */
function preserveDataLayers(previous: Style | undefined, next: Style): Style {
  if (!previous) return next;
  const sources = { ...next.sources };
  for (const [id, src] of Object.entries(previous.sources)) {
    if (id.startsWith("ds-")) sources[id] = src;
  }
  const carried = previous.layers.filter(
    (l) => "source" in l && typeof l.source === "string" && l.source.startsWith("ds-"),
  );
  return { ...next, sources, layers: [...next.layers, ...carried] };
}

/**
 * MapLibre GL React wrapper (OF-S2-1 / OF-S3-3). Owns the map; renders uploaded
 * datasets as GeoJSON sources on top of the basemap and re-adds them whenever
 * the basemap style is swapped. A ResizeObserver keeps the canvas sized.
 */
export function MapCanvas({
  initialViewport,
  basemapId,
  labels,
  customBasemap,
  dataLayers,
  fitBbox,
  onViewportChange,
}: MapCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const initial = useRef(initialViewport);
  const onChange = useRef(onViewportChange);
  onChange.current = onViewportChange;
  const dataLayersRef = useRef<DataLayer[]>(dataLayers);
  dataLayersRef.current = dataLayers;
  const syncedIds = useRef<Set<string>>(new Set());
  const appliedStyle = useRef("");
  const pendingSync = useRef(false);
  // Track last GeoJSON data ref + draw order so property-only changes (opacity,
  // visibility, zoom) skip the expensive setData/moveLayer work (fixes jank).
  const lastData = useRef<Map<string, unknown>>(new Map());
  const lastOrder = useRef("");
  const [error, setError] = useState<string | null>(null);

  function syncDataLayers(map: maplibregl.Map): void {
    // After a basemap setStyle the new style loads asynchronously; if it isn't
    // ready yet, retry on 'idle' so data layers re-appear without user action.
    if (!map.isStyleLoaded()) {
      if (!pendingSync.current) {
        pendingSync.current = true;
        map.once("idle", () => {
          pendingSync.current = false;
          if (mapRef.current) syncDataLayers(mapRef.current);
        });
      }
      return;
    }
    const layers = dataLayersRef.current;
    const wanted = new Set(layers.map((d) => d.layer.id));

    for (const id of [...syncedIds.current]) {
      if (!wanted.has(id)) {
        removeDataLayer(map, id);
        syncedIds.current.delete(id);
        lastData.current.delete(id);
      }
    }

    for (const { layer, data } of layers) {
      const src = sourceId(layer.id);
      const existing = map.getSource(src);
      if (layer.tiled) {
        if (!existing) {
          map.addSource(src, {
            type: "vector",
            tiles: [`${BASE_URL}/api/tiles/${layer.dataset_id}/{z}/{x}/{y}.mvt`],
            minzoom: 0,
            maxzoom: 22,
          });
        }
      } else if (!existing) {
        map.addSource(src, { type: "geojson", data: (data ?? EMPTY_FC) as SourceData });
        lastData.current.set(layer.id, data);
      } else if (lastData.current.get(layer.id) !== data) {
        // Only re-upload when the GeoJSON actually changed (not on opacity ticks).
        (existing as maplibregl.GeoJSONSource).setData((data ?? EMPTY_FC) as SourceData);
        lastData.current.set(layer.id, data);
      }
      for (const spec of mapLibreLayers(layer)) {
        if (!map.getLayer(spec.id)) map.addLayer(spec);
      }
      applyLayerProps(map, layer); // cheap: setPaintProperty / visibility / zoom range
      syncedIds.current.add(layer.id);
    }

    // Enforce draw order only when it actually changed (array is z_index order).
    const orderKey = layers.map((d) => d.layer.id).join(",");
    if (orderKey !== lastOrder.current) {
      for (const { layer } of layers) {
        for (const spec of mapLibreLayers(layer)) {
          if (map.getLayer(spec.id)) map.moveLayer(spec.id);
        }
      }
      lastOrder.current = orderKey;
    }
  }

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    let map: maplibregl.Map;
    try {
      map = new maplibregl.Map({
        container,
        style: buildStyle(basemapId, labels, customBasemap),
        center: initial.current.center,
        zoom: initial.current.zoom,
        bearing: initial.current.bearing,
        pitch: initial.current.pitch,
        attributionControl: { compact: true, customAttribution: "GEOAI INDONESIA" },
        // Send the session cookie on MVT tile requests to our API.
        transformRequest: (url) =>
          url.startsWith(BASE_URL) ? { url, credentials: "include" } : { url },
      });
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to initialise the map (WebGL?)");
      return;
    }

    mapRef.current = map;
    appliedStyle.current = styleKey(basemapId, labels, customBasemap);

    // Zoom + compass (reset bearing to north) and a "locate me" control,
    // laid out inline next to the attribution (see index.css).
    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "bottom-right");
    map.addControl(
      new maplibregl.GeolocateControl({
        positionOptions: { enableHighAccuracy: true },
        trackUserLocation: true,
        showUserLocation: true,
      }),
      "bottom-right",
    );
    map.on("error", (e) => {
      const msg = e.error?.message ?? "tile or style error";
      console.error("[maplibre]", msg, e);
      setError(msg);
    });
    map.on("load", () => {
      setError(null);
      syncDataLayers(map);
    });
    // After a basemap setStyle, the style reloads — re-add data layers.
    map.on("styledata", () => syncDataLayers(map));
    map.on("moveend", () => {
      const c = map.getCenter();
      onChange.current({
        center: [Number(c.lng.toFixed(6)), Number(c.lat.toFixed(6))],
        zoom: Number(map.getZoom().toFixed(3)),
        bearing: Number(map.getBearing().toFixed(2)),
        pitch: Number(map.getPitch().toFixed(2)),
      });
    });

    const resizeObserver = new ResizeObserver(() => map.resize());
    resizeObserver.observe(container);

    return () => {
      resizeObserver.disconnect();
      map.remove();
      mapRef.current = null;
      appliedStyle.current = "";
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Swap basemap when it actually changes.
  useEffect(() => {
    const key = styleKey(basemapId, labels, customBasemap);
    if (!mapRef.current || appliedStyle.current === key) return;
    appliedStyle.current = key;
    // transformStyle preserves our data layers across the basemap change.
    mapRef.current.setStyle(buildStyle(basemapId, labels, customBasemap), {
      diff: false,
      transformStyle: preserveDataLayers,
    });
  }, [basemapId, labels, customBasemap]);

  // Re-sync when the set of data layers / their data changes.
  useEffect(() => {
    if (mapRef.current) syncDataLayers(mapRef.current);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dataLayers]);

  // Fly to a newly added layer's extent.
  const lastFit = useRef("");
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !fitBbox) return;
    const key = fitBbox.join(",");
    if (lastFit.current === key) return;
    lastFit.current = key;
    const [minx, miny, maxx, maxy] = fitBbox;
    map.fitBounds(
      [
        [minx, miny],
        [maxx, maxy],
      ],
      { padding: 80, duration: 900, maxZoom: 16 },
    );
  }, [fitBbox]);

  return (
    <div className="map-canvas">
      <div ref={containerRef} className="map-canvas__gl" />
      {error ? <div className="map-error">Map error: {error}</div> : null}
    </div>
  );
}
