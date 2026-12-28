"""Turn a SAM mask (pixels) into a kiln outline (lat/lon polygon)."""
from __future__ import annotations

import numpy as np
from shapely.geometry import Polygon

from .geo import pixel_to_latlon


def mask_to_pixel_polygon(mask: np.ndarray, min_area_px: float = 4.0) -> Polygon | None:
    """Largest outer contour of a binary mask as a shapely polygon in pixel units.
    Returns None (the caller keeps the detector box) if the mask can't be turned
    into one clean polygon, so one odd mask never stops a long run."""
    try:
        return _mask_to_pixel_polygon(mask, min_area_px)
    except Exception as e:  # noqa: BLE001
        print("outline skipped, box kept:", type(e).__name__, e)
        return None


def _mask_to_pixel_polygon(mask: np.ndarray, min_area_px: float) -> Polygon | None:
    import cv2

    m = (np.asarray(mask) > 0).astype(np.uint8)
    if m.sum() == 0:
        return None
    contours, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    best = max(contours, key=cv2.contourArea)
    if cv2.contourArea(best) < min_area_px or len(best) < 3:
        return None
    pts = [(float(x), float(y)) for [[x, y]] in best]
    poly = Polygon(pts)
    if not poly.is_valid:
        # a contour that touches itself becomes a MultiPolygon after buffer(0)
        poly = _largest_polygon(poly.buffer(0))
    if poly is None or poly.is_empty or poly.area < min_area_px:
        return None
    return poly


def _largest_polygon(geom) -> Polygon | None:
    """Keep the biggest piece when shapely hands back a MultiPolygon or collection."""
    if geom is None or geom.is_empty:
        return None
    if isinstance(geom, Polygon):
        return geom
    parts = [g for g in getattr(geom, "geoms", []) if isinstance(g, Polygon) and not g.is_empty]
    return max(parts, key=lambda g: g.area) if parts else None


def pixel_polygon_to_latlon(poly: Polygon, tile_lat: float, tile_lon: float,
                            tile_px: int = 128, gsd_m: float = 10.0, anchor: str = "center") -> Polygon:
    poly = _largest_polygon(poly)
    if poly is None:
        raise ValueError("empty polygon")
    coords = []
    for x, y in poly.exterior.coords:
        lat, lon = pixel_to_latlon(x, y, tile_lat, tile_lon, tile_px, gsd_m, anchor)
        coords.append((lon, lat))  # GeoJSON order
    return Polygon(coords)


def scale_mask(mask: np.ndarray, tile_px: int) -> np.ndarray:
    """SAM may return masks at a different size; bring them back to tile pixels."""
    import cv2

    m = np.asarray(mask, dtype=np.uint8)
    if m.shape[0] == tile_px and m.shape[1] == tile_px:
        return m
    return cv2.resize(m, (tile_px, tile_px), interpolation=cv2.INTER_NEAREST)
