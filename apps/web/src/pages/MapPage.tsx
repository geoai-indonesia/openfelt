import type { CustomBasemap, MapDoc, Viewport } from "@openfelt/shared";
import { Avatar, Button, Panel, Spinner } from "@openfelt/ui";
import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { BasemapPicker } from "../components/BasemapPicker";
import { TableIcon } from "../components/icons";
import { LayerInspector } from "../components/LayerInspector";
import { LayerPanel } from "../components/LayerPanel";
import { Legend } from "../components/Legend";
import { ProjectLogo } from "../components/ProjectLogo";
import { api, ApiError } from "../lib/api";
import type { LayerPatch } from "../lib/ingest";
import {
  fetchFeatures,
  fetchLayers,
  pollDataset,
  reorderLayers,
  updateLayer,
  uploadDataset,
} from "../lib/ingest";
import { MapCanvas } from "../map/MapCanvas";
import type { DataLayer } from "../map/renderLayers";
import { useAuth } from "../store/auth";

type SaveState = "idle" | "saving" | "saved";

type Patch = Partial<{
  title: string;
  viewport: Viewport;
  basemap_id: string;
  basemap_labels: boolean;
  custom_basemap: CustomBasemap;
  logo_url: string | null;
}>;

interface UploadItem {
  key: string;
  name: string;
  status: "processing" | "ready" | "error";
  error?: string;
}

/**
 * Map editor (Sprints 2–3): MapLibre canvas + basemaps + drag-and-drop ingest.
 * Drop a file → it ingests to PostGIS → the styled layer appears and the map
 * flies to its extent.
 */
export function MapPage() {
  const { mapId } = useParams();
  const nav = useNavigate();
  const user = useAuth((s) => s.user);

  const [map, setMap] = useState<MapDoc | null>(null);
  const [title, setTitle] = useState("");
  const [basemapId, setBasemapId] = useState("light");
  const [labels, setLabels] = useState(true);
  const [custom, setCustom] = useState<CustomBasemap | null>(null);
  const [logoUrl, setLogoUrl] = useState<string | null>(null);
  const [save, setSave] = useState<SaveState>("idle");

  const [dataLayers, setDataLayers] = useState<DataLayer[]>([]);
  const [uploads, setUploads] = useState<UploadItem[]>([]);
  const [fitBbox, setFitBbox] = useState<[number, number, number, number] | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [panelTab, setPanelTab] = useState<"layers" | "legend">("layers");
  const [selectedLayerId, setSelectedLayerId] = useState<string | null>(null);

  const pending = useRef<Patch>({});
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);
  const layerPending = useRef<Record<string, LayerPatch>>({});
  const layerTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    if (!mapId) return;
    api
      .get<MapDoc>(`/api/maps/${mapId}`)
      .then((m) => {
        setMap(m);
        setTitle(m.title);
        setBasemapId(m.basemap_id);
        setLabels(m.basemap_labels);
        setCustom(m.custom_basemap);
        setLogoUrl(m.logo_url);
      })
      .catch(() => nav("/dashboard", { replace: true }));
  }, [mapId, nav]);

  const reloadLayers = useCallback(async () => {
    if (!mapId) return;
    const layers = await fetchLayers(mapId);
    const withData = await Promise.all(
      layers
        .filter((l) => l.dataset_id)
        .map(async (layer) => ({
          layer,
          // Tiled layers render from MVT — don't ship their full GeoJSON.
          data: layer.tiled ? null : await fetchFeatures(layer.dataset_id as string),
        })),
    );
    setDataLayers(withData);
  }, [mapId]);

  useEffect(() => {
    if (map) void reloadLayers();
  }, [map, reloadLayers]);

  const queueSave = useCallback(
    (patch: Patch) => {
      if (!mapId) return;
      pending.current = { ...pending.current, ...patch };
      setSave("saving");
      if (timer.current) clearTimeout(timer.current);
      timer.current = setTimeout(async () => {
        const body = pending.current;
        pending.current = {};
        try {
          await api.patch(`/api/maps/${mapId}`, body);
          setSave("saved");
        } catch {
          setSave("idle");
        }
      }, 600);
    },
    [mapId],
  );

  const handleFiles = useCallback(
    async (files: FileList | File[]) => {
      if (!mapId) return;
      for (const file of Array.from(files)) {
        const key = crypto.randomUUID();
        setUploads((u) => [...u, { key, name: file.name, status: "processing" }]);
        try {
          const dataset = await uploadDataset(mapId, file);
          const final = await pollDataset(dataset.id);
          if (final.status === "ready") {
            setUploads((u) => u.map((x) => (x.key === key ? { ...x, status: "ready" } : x)));
            await reloadLayers();
            if (final.bbox) setFitBbox(final.bbox);
            setTimeout(() => setUploads((u) => u.filter((x) => x.key !== key)), 4000);
          } else {
            setUploads((u) =>
              u.map((x) =>
                x.key === key
                  ? { ...x, status: "error", error: final.error_message ?? "Ingest failed" }
                  : x,
              ),
            );
          }
        } catch (err) {
          const msg = err instanceof ApiError ? err.message : "Upload failed";
          setUploads((u) =>
            u.map((x) => (x.key === key ? { ...x, status: "error", error: msg } : x)),
          );
        }
      }
    },
    [mapId, reloadLayers],
  );

  const persistLayer = useCallback(
    (layerId: string, patch: LayerPatch) => {
      if (!mapId) return;
      layerPending.current[layerId] = { ...layerPending.current[layerId], ...patch };
      if (layerTimer.current) clearTimeout(layerTimer.current);
      layerTimer.current = setTimeout(async () => {
        const byLayer = layerPending.current;
        layerPending.current = {};
        for (const [lid, p] of Object.entries(byLayer)) {
          try {
            await updateLayer(mapId, lid, p);
          } catch {
            /* best-effort; local state already reflects the change */
          }
        }
      }, 500);
    },
    [mapId],
  );

  const onLayerUpdate = useCallback(
    (layerId: string, patch: LayerPatch) => {
      setDataLayers((dls) =>
        dls.map((dl) =>
          dl.layer.id === layerId ? { ...dl, layer: { ...dl.layer, ...patch } } : dl,
        ),
      );
      persistLayer(layerId, patch);
    },
    [persistLayer],
  );

  const onReorder = useCallback(
    (orderedIds: string[]) => {
      setDataLayers((dls) => {
        const byId = new Map(dls.map((dl) => [dl.layer.id, dl]));
        return orderedIds.map((id) => byId.get(id)).filter((d): d is DataLayer => Boolean(d));
      });
      if (mapId) void reorderLayers(mapId, orderedIds).catch(() => undefined);
    },
    [mapId],
  );

  const onSolo = useCallback(
    (layerId: string) => {
      setDataLayers((dls) =>
        dls.map((dl) => ({ ...dl, layer: { ...dl.layer, visible: dl.layer.id === layerId } })),
      );
      for (const dl of dataLayers) {
        persistLayer(dl.layer.id, { visible: dl.layer.id === layerId });
      }
    },
    [dataLayers, persistLayer],
  );

  function zoomToLayer(layerId: string) {
    const dl = dataLayers.find((d) => d.layer.id === layerId);
    if (dl?.layer.bbox) setFitBbox(dl.layer.bbox);
  }

  async function removeLayer(layerId: string) {
    if (!mapId) return;
    setSelectedLayerId((cur) => (cur === layerId ? null : cur));
    await api.del(`/api/maps/${mapId}/layers/${layerId}`);
    await reloadLayers();
  }

  if (!map) {
    return (
      <div className="center-screen">
        <Spinner label="Opening map" />
      </div>
    );
  }

  const selectedLayer = dataLayers.find((d) => d.layer.id === selectedLayerId)?.layer ?? null;

  return (
    <div
      className="map-shell"
      onDragOver={(e) => {
        // Only react to files dragged from the OS — not internal layer-reorder drags.
        if (!e.dataTransfer.types.includes("Files")) return;
        e.preventDefault();
        setDragOver(true);
      }}
      onDragLeave={(e) => {
        if (e.target === e.currentTarget) setDragOver(false);
      }}
      onDrop={(e) => {
        if (!e.dataTransfer.types.includes("Files")) return;
        e.preventDefault();
        setDragOver(false);
        if (e.dataTransfer.files.length) void handleFiles(e.dataTransfer.files);
      }}
    >
      <MapCanvas
        initialViewport={map.viewport}
        basemapId={basemapId}
        labels={labels}
        customBasemap={custom}
        dataLayers={dataLayers}
        fitBbox={fitBbox}
        onViewportChange={(v) => queueSave({ viewport: v })}
      />

      {dragOver ? <div className="drop-overlay">Drop to add to map</div> : null}

      <Panel className="editor-toolbar">
        <ProjectLogo
          logoUrl={logoUrl}
          onChange={(url) => {
            setLogoUrl(url);
            queueSave({ logo_url: url });
          }}
        />
        <input
          className="title-input"
          value={title}
          aria-label="Map title"
          onChange={(e) => {
            setTitle(e.target.value);
            queueSave({ title: e.target.value });
          }}
        />
        <span className="save-pill">
          {save === "saving" ? "Saving…" : save === "saved" ? "All changes saved" : ""}
        </span>
        <BasemapPicker
          basemapId={basemapId}
          labels={labels}
          customBasemap={custom}
          onSelect={(id) => {
            setBasemapId(id);
            queueSave({ basemap_id: id });
          }}
          onToggleLabels={(l) => {
            setLabels(l);
            queueSave({ basemap_labels: l });
          }}
          onSetCustom={(c) => {
            setCustom(c);
            setBasemapId("custom");
            queueSave({ basemap_id: "custom", custom_basemap: c });
          }}
        />
        <Button
          variant="secondary"
          className="icon-btn"
          disabled
          aria-label="Table view"
          title="Table view — coming in Sprint 5"
        >
          <TableIcon />
        </Button>
        <Button variant="secondary" disabled title="Sharing arrives in Sprint 8">
          Share
        </Button>
        {user ? <Avatar name={user.name} src={user.avatar_url} size={28} /> : null}
      </Panel>

      <Panel className="map-floating map-floating--left stack">
        <div className="panel-tabs">
          <button
            type="button"
            className={panelTab === "layers" ? "is-active" : ""}
            onClick={() => setPanelTab("layers")}
          >
            Layers
          </button>
          <button
            type="button"
            className={panelTab === "legend" ? "is-active" : ""}
            onClick={() => setPanelTab("legend")}
          >
            Legend
          </button>
          <div className="spacer" />
          <Button onClick={() => fileInput.current?.click()}>Add data</Button>
        </div>
        <input
          ref={fileInput}
          type="file"
          accept=".geojson,.json,.zip,.kml,.kmz,.csv,.gpx,.gpkg"
          multiple
          hidden
          onChange={(e) => {
            if (e.target.files?.length) void handleFiles(e.target.files);
            e.target.value = "";
          }}
        />
        {dataLayers.length === 0 ? (
          <p className="subtle" style={{ margin: 0 }}>
            No layers yet — drop a file or click “Add data”. (GeoJSON, Shapefile .zip, CSV, KML…)
          </p>
        ) : panelTab === "layers" ? (
          <LayerPanel
            layers={dataLayers}
            selectedId={selectedLayerId}
            onSelect={setSelectedLayerId}
            onUpdate={onLayerUpdate}
            onZoomTo={zoomToLayer}
            onReorder={onReorder}
          />
        ) : (
          <Legend layers={dataLayers} />
        )}
        <Button variant="ghost" onClick={() => nav("/dashboard")}>
          ← Dashboard
        </Button>
      </Panel>

      {uploads.length > 0 ? (
        <Panel className="uploads-tray stack">
          {uploads.map((u) => (
            <div key={u.key} className="upload-row">
              {u.status === "processing" ? <Spinner /> : null}
              <span className="upload-name" title={u.name}>
                {u.name}
              </span>
              <span className={`upload-status upload-status--${u.status}`}>
                {u.status === "processing"
                  ? "Processing…"
                  : u.status === "ready"
                    ? "Done"
                    : (u.error ?? "Error")}
              </span>
            </div>
          ))}
        </Panel>
      ) : null}

      {selectedLayer ? (
        <LayerInspector
          layer={selectedLayer}
          onUpdate={(patch) => onLayerUpdate(selectedLayer.id, patch)}
          onZoomTo={() => zoomToLayer(selectedLayer.id)}
          onShowOnly={() => onSolo(selectedLayer.id)}
          onRemove={() => void removeLayer(selectedLayer.id)}
          onClose={() => setSelectedLayerId(null)}
        />
      ) : null}
    </div>
  );
}
