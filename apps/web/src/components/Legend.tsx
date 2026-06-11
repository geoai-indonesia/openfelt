import type { DataLayer } from "../map/renderLayers";

/**
 * Auto-generated legend (OF-S4-3). Mirrors what a viewer sees: one symbol +
 * label per visible layer, derived from the style. Renderers are per style
 * type so categorical/graduated styling (Sprint 6) can extend this.
 */
export function Legend({ layers }: { layers: DataLayer[] }) {
  const visible = layers.filter((l) => l.layer.visible);
  if (visible.length === 0) {
    return (
      <p className="subtle" style={{ margin: 0 }}>
        No visible layers to show in the legend.
      </p>
    );
  }
  return (
    <ul className="legend">
      {visible.map(({ layer }) => (
        <li key={layer.id} className="legend-row">
          <span
            className={`legend-symbol legend-symbol--${layer.style.type}`}
            style={{
              background: layer.style.color,
              borderColor: layer.style.strokeColor ?? layer.style.color,
            }}
          />
          <span className="legend-label">{layer.name}</span>
        </li>
      ))}
    </ul>
  );
}
