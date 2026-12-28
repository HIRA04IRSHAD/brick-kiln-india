import csv
import json

import numpy as np
import pytest
from kilns.outputs import write_csv, write_kilns_geojson, write_metrics
from kilns.sam_outline import mask_to_pixel_polygon, pixel_polygon_to_latlon
from shapely.geometry import box


def test_mask_to_polygon_and_latlon():
    m = np.zeros((128, 128), np.uint8)
    m[50:70, 40:80] = 1     # a 40 x 20 px "kiln"
    poly = mask_to_pixel_polygon(m)
    assert poly is not None and 600 < poly.area < 900
    geo = pixel_polygon_to_latlon(poly, 26.0, 80.0)
    lon, lat = geo.centroid.x, geo.centroid.y
    assert abs(lat - 26.0) < 0.002 and abs(lon - 80.0) < 0.002


def test_empty_mask():
    assert mask_to_pixel_polygon(np.zeros((8, 8))) is None


def test_writers_follow_schema(tmp_path):
    p = write_csv("kiln_counts", [{"kiln_type": "fcbk", "n_predicted": 3, "conf_threshold": 0.25}], tmp_path / "c.csv")
    assert next(csv.reader(p.open())) == ["kiln_type", "n_predicted", "conf_threshold"]
    with pytest.raises(ValueError):
        write_csv("kiln_counts", [{"kiln_type": "fcbk"}], tmp_path / "bad.csv")
    with pytest.raises(ValueError):
        write_metrics({"map50": 0.5}, tmp_path / "m.json")
    k = {"kiln_id": "t_0", "tile_id": "t", "kiln_type": "zigzag", "confidence": 0.8,
         "box": box(80, 26, 80.001, 26.001), "outline_checked": "", "geometry": box(80, 26, 80.001, 26.001)}
    g = json.loads(write_kilns_geojson([k], tmp_path / "k.geojson").read_text())
    assert g["features"][0]["properties"]["kiln_type"] == "zigzag"


def test_self_touching_mask_gives_single_polygon():
    # two squares touching at one corner: the contour touches itself, buffer(0) makes a MultiPolygon
    m = np.zeros((20, 20), dtype=np.uint8)
    m[2:8, 2:8] = 1
    m[8:16, 8:16] = 1
    poly = mask_to_pixel_polygon(m)
    assert poly is not None and poly.geom_type == "Polygon"
    geo = pixel_polygon_to_latlon(poly, 26.0, 80.0)
    assert geo.geom_type == "Polygon"


def test_multipolygon_input_is_handled():
    from shapely.geometry import MultiPolygon, box
    mp = MultiPolygon([box(0, 0, 2, 2), box(5, 5, 10, 10)])
    geo = pixel_polygon_to_latlon(mp, 26.0, 80.0)
    assert geo.geom_type == "Polygon"
