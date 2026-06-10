import type { DataLayer } from "../map/renderLayers";

interface LayerListProps {
  layers: DataLayer[];
  onToggle: (layerId: string, visible: boolean) => void;
  onRemove: (layerId: string) => void;
}

function swatchColor(layer: DataLayer["layer"]): string {
  return layer.style.color ?? "#2f64e6";
}

export function LayerList({ layers, onToggle, onRemove }: LayerListProps) {
  return (
    <ul className="layer-list">
      {layers.map(({ layer }) => (
        <li key={layer.id} className={`layer-row${layer.visible ? "" : " layer-row--hidden"}`}>
          <span className="layer-swatch" style={{ background: swatchColor(layer) }} />
          <span className="layer-name" title={layer.name}>
            {layer.name}
          </span>
          <button
            type="button"
            className="layer-icon-btn"
            aria-label={layer.visible ? "Hide layer" : "Show layer"}
            title={layer.visible ? "Hide" : "Show"}
            onClick={() => onToggle(layer.id, !layer.visible)}
          >
            {layer.visible ? "○" : "—"}
          </button>
          <button
            type="button"
            className="layer-icon-btn layer-icon-btn--danger"
            aria-label="Remove layer"
            title="Remove"
            onClick={() => onRemove(layer.id)}
          >
            ✕
          </button>
        </li>
      ))}
    </ul>
  );
}
