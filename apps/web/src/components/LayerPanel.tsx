import { Button } from "@openfelt/ui";
import { useState } from "react";

import type { LayerPatch } from "../lib/ingest";
import type { DataLayer } from "../map/renderLayers";

interface LayerPanelProps {
  layers: DataLayer[];
  onUpdate: (layerId: string, patch: LayerPatch) => void;
  onReorder: (orderedIds: string[]) => void;
  onRemove: (layerId: string) => void;
  onSolo: (layerId: string) => void;
}

export function LayerPanel({ layers, onUpdate, onReorder, onRemove, onSolo }: LayerPanelProps) {
  const [expanded, setExpanded] = useState<string | null>(null);
  const [editing, setEditing] = useState<string | null>(null);
  const [dragId, setDragId] = useState<string | null>(null);

  function drop(targetId: string) {
    if (!dragId || dragId === targetId) return;
    const ids = layers.map((l) => l.layer.id);
    const from = ids.indexOf(dragId);
    const [moved] = ids.splice(from, 1);
    ids.splice(ids.indexOf(targetId), 0, moved);
    onReorder(ids);
    setDragId(null);
  }

  return (
    <ul className="layer-list">
      {layers.map(({ layer }) => {
        const isOpen = expanded === layer.id;
        return (
          <li
            key={layer.id}
            className={[
              "layer-row",
              layer.visible ? "" : "layer-row--hidden",
              dragId === layer.id ? "layer-row--drag" : "",
            ]
              .filter(Boolean)
              .join(" ")}
            draggable={editing !== layer.id}
            onDragStart={() => setDragId(layer.id)}
            onDragOver={(e) => e.preventDefault()}
            onDrop={() => drop(layer.id)}
          >
            <div className="layer-row__main">
              <span className="layer-grip" title="Drag to reorder">
                ⠿
              </span>
              <span
                className={`layer-swatch layer-swatch--${layer.style.type}`}
                style={{ background: layer.style.color }}
              />
              {editing === layer.id ? (
                <input
                  className="layer-name-input"
                  autoFocus
                  defaultValue={layer.name}
                  onBlur={(e) => {
                    const v = e.target.value.trim();
                    if (v && v !== layer.name) onUpdate(layer.id, { name: v });
                    setEditing(null);
                  }}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") e.currentTarget.blur();
                    if (e.key === "Escape") setEditing(null);
                  }}
                />
              ) : (
                <span
                  className="layer-name"
                  title={`${layer.name}${layer.tiled ? " · tiled (MVT)" : ""}`}
                  onDoubleClick={() => setEditing(layer.id)}
                >
                  {layer.name}
                </span>
              )}
              <button
                type="button"
                className="layer-icon-btn"
                aria-label={layer.visible ? "Hide layer" : "Show layer"}
                title={layer.visible ? "Hide" : "Show"}
                onClick={() => onUpdate(layer.id, { visible: !layer.visible })}
              >
                {layer.visible ? "◉" : "○"}
              </button>
              <button
                type="button"
                className="layer-icon-btn"
                aria-label="Layer settings"
                title="Settings"
                onClick={() => setExpanded(isOpen ? null : layer.id)}
              >
                {isOpen ? "▾" : "⋯"}
              </button>
            </div>

            {isOpen ? (
              <div className="layer-settings">
                <label className="layer-ctrl">
                  <span className="layer-ctrl__label">Opacity</span>
                  <input
                    type="range"
                    min={0}
                    max={1}
                    step={0.05}
                    value={layer.opacity}
                    onChange={(e) => onUpdate(layer.id, { opacity: Number(e.target.value) })}
                  />
                  <span className="layer-ctrl__val">{Math.round(layer.opacity * 100)}%</span>
                </label>
                <div className="layer-ctrl">
                  <span className="layer-ctrl__label">Zoom</span>
                  <input
                    type="number"
                    min={0}
                    max={24}
                    className="zoom-input"
                    placeholder="min"
                    value={layer.min_zoom ?? ""}
                    onChange={(e) =>
                      onUpdate(layer.id, {
                        min_zoom: e.target.value === "" ? null : Number(e.target.value),
                      })
                    }
                  />
                  <input
                    type="number"
                    min={0}
                    max={24}
                    className="zoom-input"
                    placeholder="max"
                    value={layer.max_zoom ?? ""}
                    onChange={(e) =>
                      onUpdate(layer.id, {
                        max_zoom: e.target.value === "" ? null : Number(e.target.value),
                      })
                    }
                  />
                </div>
                <div className="row" style={{ justifyContent: "flex-end" }}>
                  <Button variant="ghost" onClick={() => onSolo(layer.id)}>
                    Solo
                  </Button>
                  <Button variant="ghost" onClick={() => onRemove(layer.id)}>
                    Remove
                  </Button>
                </div>
              </div>
            ) : null}
          </li>
        );
      })}
    </ul>
  );
}
