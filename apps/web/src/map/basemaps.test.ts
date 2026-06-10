import { describe, expect, it } from "vitest";

import { buildStyle, supportsLabels, validateTileUrl } from "./basemaps";

function tileUrls(style: ReturnType<typeof buildStyle>): string[] {
  const src = style.sources.base;
  return src.type === "raster" ? (src.tiles ?? []) : [];
}

describe("buildStyle", () => {
  it("produces a valid v8 raster style for built-ins", () => {
    const style = buildStyle("light", true, null);
    expect(style.version).toBe(8);
    expect(style.layers).toHaveLength(1);
    expect(style.layers[0]).toMatchObject({ type: "raster", source: "base" });
  });

  it("swaps CARTO label variants when labels toggle", () => {
    expect(tileUrls(buildStyle("light", true, null))[0]).toContain("light_all");
    expect(tileUrls(buildStyle("light", false, null))[0]).toContain("light_nolabels");
    expect(tileUrls(buildStyle("dark", false, null))[0]).toContain("dark_nolabels");
  });

  it("uses provider URLs for streets / google / satellite / terrain", () => {
    expect(tileUrls(buildStyle("streets", true, null))[0]).toContain("tile.openstreetmap.org");
    expect(tileUrls(buildStyle("google", true, null))[0]).toContain("google.com/vt/lyrs=m");
    expect(tileUrls(buildStyle("satellite", true, null))[0]).toContain("World_Imagery");
    expect(tileUrls(buildStyle("terrain", true, null))[0]).toContain("opentopomap.org");
  });

  it("renders a custom XYZ source when basemap is custom", () => {
    const style = buildStyle("custom", true, {
      url: "https://t.example.com/{z}/{x}/{y}.png",
      attribution: "© Example",
    });
    expect(tileUrls(style)[0]).toBe("https://t.example.com/{z}/{x}/{y}.png");
  });

  it("falls back to a default style for custom-with-no-source and unknown ids", () => {
    expect(tileUrls(buildStyle("custom", true, null)).length).toBeGreaterThan(0);
    expect(tileUrls(buildStyle("nonsense", true, null))[0]).toContain("light_all");
  });
});

describe("supportsLabels", () => {
  it("is true only for the CARTO basemaps", () => {
    expect(supportsLabels("light")).toBe(true);
    expect(supportsLabels("dark")).toBe(true);
    expect(supportsLabels("streets")).toBe(false);
    expect(supportsLabels("satellite")).toBe(false);
  });
});

describe("validateTileUrl", () => {
  it("accepts a valid https XYZ template", () => {
    expect(validateTileUrl("https://t.example.com/{z}/{x}/{y}.png")).toBeNull();
  });

  it("rejects http, missing placeholders, and private hosts", () => {
    expect(validateTileUrl("http://t.example.com/{z}/{x}/{y}.png")).toMatch(/https/);
    expect(validateTileUrl("https://t.example.com/tiles.png")).toMatch(/placeholder/);
    expect(validateTileUrl("https://localhost/{z}/{x}/{y}.png")).toMatch(/private/i);
    expect(validateTileUrl("https://127.0.0.1/{z}/{x}/{y}.png")).toMatch(/private/i);
    expect(validateTileUrl("https://192.168.1.5/{z}/{x}/{y}.png")).toMatch(/private/i);
    expect(validateTileUrl("not a url")).toMatch(/valid/i);
  });
});
