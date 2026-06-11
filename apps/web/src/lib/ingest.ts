import type { Dataset, GeoJSONFeatureCollection, Layer } from "@openfelt/shared";

import { api } from "./api";

export async function uploadDataset(mapId: string, file: File): Promise<Dataset> {
  const form = new FormData();
  form.append("file", file);
  return api.upload<Dataset>(`/api/maps/${mapId}/datasets`, form);
}

/** Poll a dataset until it reaches a terminal state (ready/error). */
export async function pollDataset(datasetId: string): Promise<Dataset> {
  for (let i = 0; i < 80; i++) {
    const ds = await api.get<Dataset>(`/api/datasets/${datasetId}`);
    if (ds.status === "ready" || ds.status === "error") return ds;
    await new Promise((resolve) => setTimeout(resolve, 1500));
  }
  throw new Error("Ingest timed out");
}

export function fetchLayers(mapId: string): Promise<Layer[]> {
  return api.get<Layer[]>(`/api/maps/${mapId}/layers`);
}

export type LayerPatch = Partial<{
  name: string;
  visible: boolean;
  opacity: number;
  min_zoom: number | null;
  max_zoom: number | null;
  style: Layer["style"];
}>;

export function updateLayer(mapId: string, layerId: string, patch: LayerPatch): Promise<Layer> {
  return api.patch<Layer>(`/api/maps/${mapId}/layers/${layerId}`, patch);
}

export function reorderLayers(mapId: string, order: string[]): Promise<Layer[]> {
  return api.put<Layer[]>(`/api/maps/${mapId}/layers/order`, { order });
}

export function fetchFeatures(datasetId: string): Promise<GeoJSONFeatureCollection> {
  return api.get<GeoJSONFeatureCollection>(`/api/datasets/${datasetId}/features`);
}
