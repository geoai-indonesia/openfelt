import type { CustomBasemap } from "@openfelt/shared";
import { Button, Panel, TextInput } from "@openfelt/ui";
import { useState } from "react";

import { BASEMAPS, supportsLabels, validateTileUrl } from "../map/basemaps";
import { LayersIcon } from "./icons";

interface BasemapPickerProps {
  basemapId: string;
  labels: boolean;
  customBasemap: CustomBasemap | null;
  onSelect: (id: string) => void;
  onToggleLabels: (labels: boolean) => void;
  onSetCustom: (c: CustomBasemap) => void;
}

export function BasemapPicker(props: BasemapPickerProps) {
  const [open, setOpen] = useState(false);
  const [showCustom, setShowCustom] = useState(false);
  const [url, setUrl] = useState(props.customBasemap?.url ?? "");
  const [attribution, setAttribution] = useState(props.customBasemap?.attribution ?? "");
  const [error, setError] = useState<string | null>(null);

  const currentLabel =
    props.basemapId === "custom"
      ? "Custom"
      : (BASEMAPS.find((b) => b.id === props.basemapId)?.label ?? "Light");
  const labelsEnabled = supportsLabels(props.basemapId);

  function addCustom() {
    const validationError = validateTileUrl(url);
    setError(validationError);
    if (validationError) return;
    props.onSetCustom({ url, attribution });
    setShowCustom(false);
    setOpen(false);
  }

  return (
    <div className="basemap">
      <Button
        variant="secondary"
        className="icon-btn"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        aria-label="Change basemap"
        title={`Basemap: ${currentLabel}`}
      >
        <LayersIcon />
      </Button>
      {open ? (
        <Panel className="basemap-popover stack">
          <div className="basemap-swatches">
            {BASEMAPS.map((b) => (
              <button
                key={b.id}
                type="button"
                className={`basemap-swatch basemap-swatch--${b.id}${
                  props.basemapId === b.id ? " is-selected" : ""
                }`}
                onClick={() => {
                  props.onSelect(b.id);
                  setOpen(false);
                }}
              >
                <span>{b.label}</span>
              </button>
            ))}
          </div>

          <label className="toggle-row">
            <input
              type="checkbox"
              checked={props.labels}
              disabled={!labelsEnabled}
              onChange={(e) => props.onToggleLabels(e.target.checked)}
            />
            <span className={labelsEnabled ? "" : "subtle"}>
              Show labels{labelsEnabled ? "" : " (baked into this basemap)"}
            </span>
          </label>

          {showCustom ? (
            <div className="stack">
              <TextInput
                placeholder="https://…/{z}/{x}/{y}.png"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
              />
              <TextInput
                placeholder="Attribution (e.g. © Provider)"
                value={attribution}
                onChange={(e) => setAttribution(e.target.value)}
              />
              {error ? <span className="error-text">{error}</span> : null}
              <div className="row">
                <Button onClick={addCustom}>Add</Button>
                <Button variant="ghost" onClick={() => setShowCustom(false)}>
                  Cancel
                </Button>
              </div>
            </div>
          ) : (
            <Button variant="ghost" onClick={() => setShowCustom(true)}>
              + Custom basemap…
            </Button>
          )}
        </Panel>
      ) : null}
    </div>
  );
}
