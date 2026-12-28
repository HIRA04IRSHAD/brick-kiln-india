"""Where is a tile? India or not, and which state.

Uses a GeoJSON of Indian states (Natural Earth 1:50m by default). India is the
union of its states, so "in India" and "which state" always agree.
The 1:50m borders are simplified, so a point within ~1-2 km of a border can land
on the wrong side. That only matters for a handful of tiles next to Pakistan,
Nepal or Bangladesh.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from shapely.geometry import Point, shape
from shapely.strtree import STRtree

# Real SentinelKilnDB names use an underscore ("20.1749_72.7295.png"); the dataset page shows a comma.
_NAME_RE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*[,_]\s*(-?\d+(?:\.\d+)?)\s*$")


def parse_tile_name(name: str) -> tuple[float, float]:
    """'20.1749_72.7295.png', '28.64,77.21.png' or '28.64,77.21' -> (lat, lon)."""
    stem = Path(name).name
    for ext in (".png", ".txt", ".jpg", ".tif"):
        if stem.lower().endswith(ext):
            stem = stem[: -len(ext)]
    m = _NAME_RE.match(stem)
    if not m:
        raise ValueError(f"not a 'lat_lon' or 'lat,lon' tile name: {name!r}")
    lat, lon = float(m.group(1)), float(m.group(2))
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError(f"lat,lon out of range: {name!r}")
    return lat, lon


class StateLocator:
    """Look up the Indian state for a lat,lon point."""

    def __init__(self, geojson_path: str | Path, name_field: str = "state"):
        data = json.loads(Path(geojson_path).read_text())
        self.names: list[str] = []
        geoms = []
        for feat in data["features"]:
            self.names.append(feat["properties"][name_field])
            geoms.append(shape(feat["geometry"]))
        self.geoms = geoms
        self.tree = STRtree(geoms)

    def state_of(self, lat: float, lon: float) -> str | None:
        p = Point(lon, lat)  # GeoJSON order is lon, lat
        for i in self.tree.query(p, predicate="intersects"):
            return self.names[int(i)]
        return None

    def in_india(self, lat: float, lon: float) -> bool:
        return self.state_of(lat, lon) is not None


def offset_latlon(lat: float, lon: float, dx_m: float, dy_m: float) -> tuple[float, float]:
    """Move a point dx_m east and dy_m north (small distances, flat-earth approx)."""
    dlat = dy_m / 111_320.0
    dlon = dx_m / (111_320.0 * math.cos(math.radians(lat)))
    return lat + dlat, lon + dlon


def pixel_to_latlon(px: float, py: float, tile_lat: float, tile_lon: float,
                    tile_px: int = 128, gsd_m: float = 10.0, anchor: str = "center") -> tuple[float, float]:
    """Pixel (x right, y down) inside a tile -> lat,lon.

    anchor: what the tile's file-name lat,lon refers to: "center" or "topleft".
    """
    if anchor == "center":
        dx = (px - tile_px / 2) * gsd_m
        dy = -(py - tile_px / 2) * gsd_m
    elif anchor == "topleft":
        dx = px * gsd_m
        dy = -py * gsd_m
    else:
        raise ValueError("anchor must be 'center' or 'topleft'")
    return offset_latlon(tile_lat, tile_lon, dx, dy)


def latlon_to_pixel(lat: float, lon: float, tile_lat: float, tile_lon: float,
                    tile_px: int = 128, gsd_m: float = 10.0, anchor: str = "center") -> tuple[float, float]:
    """The reverse of pixel_to_latlon: lat,lon -> pixel (x right, y down) inside a tile."""
    dx = (lon - tile_lon) * 111_320.0 * math.cos(math.radians(tile_lat))
    dy = (lat - tile_lat) * 111_320.0
    if anchor == "center":
        return dx / gsd_m + tile_px / 2, -dy / gsd_m + tile_px / 2
    if anchor == "topleft":
        return dx / gsd_m, -dy / gsd_m
    raise ValueError("anchor must be 'center' or 'topleft'")


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6_371_000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def dedupe_points(points: list[dict], radius_m: float = 60.0, score_key: str = "confidence") -> list[dict]:
    """Tiles overlap, so one kiln can be detected twice. Keep the highest-scoring
    detection and drop any other within radius_m of it (greedy, like NMS on a map).
    Each point dict needs 'lat', 'lon' and score_key."""
    order = sorted(points, key=lambda p: p.get(score_key, 0.0), reverse=True)
    kept: list[dict] = []
    cell = radius_m / 111_320.0  # grid cell in degrees (lat); fine for India's latitudes
    grid: dict[tuple[int, int], list[dict]] = {}
    for p in order:
        gx, gy = int(p["lon"] / cell), int(p["lat"] / cell)
        clash = False
        for ix in (gx - 2, gx - 1, gx, gx + 1, gx + 2):
            for iy in (gy - 1, gy, gy + 1):
                for q in grid.get((ix, iy), []):
                    if haversine_m(p["lat"], p["lon"], q["lat"], q["lon"]) < radius_m:
                        clash = True
                        break
                if clash:
                    break
            if clash:
                break
        if not clash:
            kept.append(p)
            grid.setdefault((gx, gy), []).append(p)
    return kept
