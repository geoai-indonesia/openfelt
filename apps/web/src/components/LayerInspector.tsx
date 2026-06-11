import type { Layer } from "@openfelt/shared";
import { Button, Panel } from "@openfelt/ui";

import type { LayerPatch } from "../lib/ingest";
import { ZoomToIcon } from "./icons";

interface LayerInspectorProps {
  layer: Layer;
  onUpdate: (patch: LayerPatch) => void;
  onZoomTo: () => void;
  onShowOnly: () => void;
  onRemove: () => void;
  onClose: () => void;
}

/**
 * Right contextual panel for the selected layer (master §5; Felt/Carto style
 * editor pattern): rename, opacity, visible zoom range, and per-layer actions.
 * Categorical/graduated styling controls plug in here in Sprint 6.
 */
export function LayerInspector({
  layer,
  onUpdate,
  onZoomTo,
  onShowOnly,
  onRemove,
  onClose,
}: LayerInspectorProps) {
  return (
    <Panel className="inspector">
      <div className="inspector__head">
        <span
          className={`layer-swatch layer-swatch--${layer.style.type}`}
          style={{ background: layer.style.color }}
        />
        <input
          className="inspector__name"
          value={layer.name}
          aria-label="Layer name"
          onChange={(e) => onUpdate({ name: e.target.value })}
        />
        <button
          type="button"
          className="layer-icon-btn"
          aria-label="Close"
          title="Close"
          onClick={onClose}
        >
          ✕
        </button>
      </div>
      <div className="inspector__meta subtle">
        {layer.geometry_type ?? "Layer"}
        {layer.feature_count != null ? ` · ${layer.feature_count.toLocaleString()} features` : ""}
        {layer.tiled ? " · tiled (MVT)" : ""}
      </div>

      <div className="inspector__group">
        <label className="layer-ctrl">
          <span className="layer-ctrl__label">Opacity</span>
          <input
            type="range"
            min={0}
            max={1}
            step={0.05}
            value={layer.opacity}
            onChange={(e) => onUpdate({ opacity: Number(e.target.value) })}
          />
          <span className="layer-ctrl__val">{Math.round(layer.opacity * 100)}%</span>
        </label>
      </div>

      <div className="inspector__group">
        <div className="inspector__group-title">Limit visibility</div>
        <p className="subtle inspector__hint">
          Show the layer only between these map zoom levels (0–24).
        </p>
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
              onUpdate({ min_zoom: e.target.value === "" ? null : Number(e.target.value) })
            }
          />
          <span className="subtle">to</span>
          <input
            type="number"
            min={0}
            max={24}
            className="zoom-input"
            placeholder="max"
            value={layer.max_zoom ?? ""}
            onChange={(e) =>
              onUpdate({ max_zoom: e.target.value === "" ? null : Number(e.target.value) })
            }
          />
        </div>
      </div>

      <div className="inspector__actions">
        <Button variant="secondary" onClick={onZoomTo}>
          <ZoomToIcon /> Zoom to layer
        </Button>
        <Button variant="ghost" onClick={onShowOnly}>
          Show only this
        </Button>
        <Button variant="ghost" onClick={onRemove}>
          Remove layer
        </Button>
      </div>
    </Panel>
  );
}
