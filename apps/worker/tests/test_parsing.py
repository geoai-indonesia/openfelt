"""Unit tests for the vector ingest parsing/reprojection logic (OF-S3-2).

No database needed — these cover read/reproject/flatten/style, including the
3D-geometry (Z) flattening that previously broke PostGIS inserts.
"""

import geopandas as gpd
import pytest
from shapely import force_2d
from shapely.geometry import Point

from worker.ingest import (
    IngestError,
    _read_csv,
    default_style,
    geometry_type_of,
    read_vector,
    to_wgs84,
)

GEOJSON = (
    b'{"type":"FeatureCollection","features":[{"type":"Feature",'
    b'"geometry":{"type":"Point","coordinates":[106.8,-6.2]},"properties":{"n":"A"}}]}'
)


def test_read_geojson() -> None:
    gdf = read_vector(GEOJSON, "x.geojson")
    assert len(gdf) == 1
    assert gdf.geometry.iloc[0].geom_type == "Point"


def test_read_csv_latlng(tmp_path) -> None:
    p = tmp_path / "x.csv"
    p.write_text("name,latitude,longitude\nA,-6.2,106.8\n")
    gdf = _read_csv(str(p))
    assert len(gdf) == 1
    assert abs(gdf.geometry.iloc[0].x - 106.8) < 1e-6
    assert abs(gdf.geometry.iloc[0].y - (-6.2)) < 1e-6


def test_read_csv_without_coords_raises(tmp_path) -> None:
    p = tmp_path / "x.csv"
    p.write_text("a,b\n1,2\n")
    with pytest.raises(IngestError):
        _read_csv(str(p))


def test_read_unsupported_raises() -> None:
    with pytest.raises(IngestError):
        read_vector(b"not geo", "x.geojson")


def test_to_wgs84_reprojects_from_3857() -> None:
    gdf = gpd.GeoDataFrame({"geometry": [Point(11_890_000, -690_000)]}, crs="EPSG:3857")
    out, original = to_wgs84(gdf)
    assert "4326" in str(out.crs)
    assert original is not None and "3857" in original
    # ~ Jakarta longitude after reprojection
    assert 100 < out.geometry.iloc[0].x < 115


def test_to_wgs84_assumes_4326_when_missing() -> None:
    gdf = gpd.GeoDataFrame({"geometry": [Point(106.8, -6.2)]}, crs=None)
    out, original = to_wgs84(gdf)
    assert "4326" in str(out.crs)
    assert original is None


def test_force_2d_drops_z() -> None:
    p3 = Point(1, 2, 3)
    assert p3.has_z
    assert not force_2d(p3).has_z


def test_geometry_type_of() -> None:
    gdf = gpd.GeoDataFrame({"geometry": [Point(0, 0), Point(1, 1)]}, crs="EPSG:4326")
    assert geometry_type_of(gdf) == "Point"


def test_default_style_by_geometry() -> None:
    assert default_style("Point")["type"] == "circle"
    assert default_style("LineString")["type"] == "line"
    assert default_style("Polygon")["type"] == "fill"
    # colourblind-safe blue default
    assert default_style("Point")["color"].startswith("#")
