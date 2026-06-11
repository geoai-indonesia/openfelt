import { useState } from "react";

import type { LayerPatch } from "../lib/ingest";
import type { DataLayer } from "../map/renderLayers";
import { ZoomToIcon } from "./icons";

interface LayerPanelProps {
  layers: DataLayer[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  onUpdate: (layerId: string, patch: LayerPatch) => void;
  onZoomTo: (layerId: string) => void;
  onReorder: (orderedIds: string[]) => void;
}

/**
 * Compact layer list (Felt/Carto pattern): grip · type swatch · name · zoom-to ·
 * visibility. Selecting a row opens its editor in the right panel. Drag to reorder.
 */
export function LayerPanel({
  layers,
  selectedId,
  onSelect,
  onUpdate,
  onZoomTo,
  onReorder,
}: LayerPanelProps) {
  const [dragId, setDragId] = useState<string | null>(null);

  function drop(targetId: string) {
    if (!dragId || dragId === targetId) return;
    const ids = layers.map((l) => l.layer.id);
    const [moved] = ids.splice(ids.indexOf(dragId), 1);
    ids.splice(ids.indexOf(targetId), 0, moved);
    onReorder(ids);
    setDragId(null);
  }

  return (
    <ul className="layer-list">
      {layers.map(({ layer }) => (
        <li
          key={layer.id}
          className={[
            "layer-row",
            layer.id === selectedId ? "layer-row--selected" : "",
            layer.visible ? "" : "layer-row--hidden",
            dragId === layer.id ? "layer-row--drag" : "",
          ]
            .filter(Boolean)
            .join(" ")}
          draggable={true}
          onDragStart={() => setDragId(layer.id)}
          onDragEnd={() => setDragId(null)}
          onDragOver={(e) => e.preventDefault()}
          onDrop={() => drop(layer.id)}
          onClick={() => onSelect(layer.id)}
        >
          <span className="layer-grip" title="Drag to reorder">
            ⠿
          </span>
          <span
            className={`layer-swatch layer-swatch--${layer.style.type}`}
            style={{ background: layer.style.color }}
          />
          <span className="layer-name" title={layer.name}>
            {layer.name}
          </span>
          {layer.tiled ? (
            <span className="layer-badge" title="Served as vector tiles">
              tiles
            </span>
          ) : null}
          <button
            type="button"
            className="layer-icon-btn layer-icon-btn--hover"
            aria-label="Zoom to layer"
            title="Zoom to layer"
            onClick={(e) => {
              e.stopPropagation();
              onZoomTo(layer.id);
            }}
          >
            <ZoomToIcon />
          </button>
          <button
            type="button"
            className="layer-icon-btn"
            aria-label={layer.visible ? "Hide layer" : "Show layer"}
            title={layer.visible ? "Hide" : "Show"}
            onClick={(e) => {
              e.stopPropagation();
              onUpdate(layer.id, { visible: !layer.visible });
            }}
          >
            {layer.visible ? "◉" : "○"}
          </button>
        </li>
      ))}
    </ul>
  );
}
