import type { MapDoc, MapSummary } from "@openfelt/shared";
import { Button, Card, Spinner, TextInput } from "@openfelt/ui";
import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";

import { TopBar } from "../components/TopBar";
import { api } from "../lib/api";

// Lightweight basemap-tinted thumbnail (a real static render lands with the
// thumbnail worker + object storage once Docker/MinIO is in the loop).
const THUMB: Record<string, string> = {
  light: "linear-gradient(135deg, #eef1f5, #dfe7f2)",
  dark: "linear-gradient(135deg, #2a2f37, #3a414b)",
  streets: "linear-gradient(135deg, #eae6dc, #d7e2c8)",
  satellite: "linear-gradient(135deg, #2c3b2f, #4a5b3a)",
  terrain: "linear-gradient(135deg, #e7e0cf, #cdbb97)",
  custom: "linear-gradient(135deg, #e8ecf2, #cdd6e6)",
};

export function DashboardPage() {
  const nav = useNavigate();
  const [maps, setMaps] = useState<MapSummary[] | null>(null);
  const [query, setQuery] = useState("");
  const [creating, setCreating] = useState(false);

  const load = useCallback(() => {
    api
      .get<MapSummary[]>("/api/maps")
      .then(setMaps)
      .catch(() => setMaps([]));
  }, []);
  useEffect(load, [load]);

  const filtered = useMemo(
    () => (maps ?? []).filter((m) => m.title.toLowerCase().includes(query.toLowerCase())),
    [maps, query],
  );

  async function newMap() {
    setCreating(true);
    try {
      const created = await api.post<MapDoc>("/api/maps", {});
      nav(`/maps/${created.id}`);
    } finally {
      setCreating(false);
    }
  }

  async function duplicate(id: string) {
    await api.post<MapDoc>(`/api/maps/${id}/duplicate`);
    load();
  }

  async function remove(id: string, title: string) {
    if (!window.confirm(`Delete "${title}"? This cannot be undone.`)) return;
    await api.del(`/api/maps/${id}`);
    load();
  }

  return (
    <div style={{ height: "100%", display: "flex", flexDirection: "column" }}>
      <TopBar />
      <main className="dashboard">
        <div className="dashboard__head">
          <h1>Your maps</h1>
          <div className="spacer" />
          <TextInput
            placeholder="Search maps…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            style={{ maxWidth: 220 }}
          />
          <Button onClick={newMap} disabled={creating}>
            {creating ? "Creating…" : "New map"}
          </Button>
        </div>

        {maps === null ? (
          <div className="center-screen" style={{ height: 200 }}>
            <Spinner label="Loading maps" />
          </div>
        ) : filtered.length === 0 ? (
          <div className="empty-state stack" style={{ alignItems: "center" }}>
            <p>{maps.length === 0 ? "No maps yet." : "No maps match your search."}</p>
            {maps.length === 0 ? <Button onClick={newMap}>Create your first map</Button> : null}
          </div>
        ) : (
          <div className="map-grid">
            {filtered.map((m) => (
              <Card
                key={m.id}
                className="map-card"
                role="button"
                tabIndex={0}
                onClick={() => nav(`/maps/${m.id}`)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") nav(`/maps/${m.id}`);
                }}
              >
                <div
                  className="map-card__thumb"
                  style={{ background: THUMB[m.basemap_id] ?? THUMB.light }}
                />
                <div className="map-card__body">
                  <div className="map-card__title">{m.title}</div>
                  <div className="subtle">
                    Edited {new Date(m.updated_at).toLocaleDateString()}
                  </div>
                  <div className="map-card__actions">
                    <Button
                      variant="ghost"
                      onClick={(e) => {
                        e.stopPropagation();
                        void duplicate(m.id);
                      }}
                    >
                      Duplicate
                    </Button>
                    <Button
                      variant="ghost"
                      onClick={(e) => {
                        e.stopPropagation();
                        void remove(m.id, m.title);
                      }}
                    >
                      Delete
                    </Button>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
