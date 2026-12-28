import pytest
from conftest import BORDERS
from kilns.geo import StateLocator, dedupe_points, parse_tile_name, pixel_to_latlon, haversine_m


@pytest.fixture(scope="module")
def loc():
    return StateLocator(BORDERS)


def test_lucknow_is_uttar_pradesh(loc):
    assert loc.state_of(26.8467, 80.9462) == "Uttar Pradesh"


@pytest.mark.parametrize("lat,lon,state", [
    (25.5941, 85.1376, "Bihar"),       # Patna
    (30.9010, 75.8573, "Punjab"),      # Ludhiana
    (28.4595, 77.0266, "Haryana"),     # Gurugram
    (22.5726, 88.3639, "West Bengal"), # Kolkata
])
def test_igp_cities(loc, lat, lon, state):
    assert loc.state_of(lat, lon) == state


@pytest.mark.parametrize("lat,lon", [
    (31.5204, 74.3587),  # Lahore, Pakistan
    (23.8103, 90.4125),  # Dhaka, Bangladesh
    (27.7172, 85.3240),  # Kathmandu, Nepal
    (34.5553, 69.2075),  # Kabul, Afghanistan
])
def test_neighbours_not_india(loc, lat, lon):
    assert not loc.in_india(lat, lon)


def test_parse_tile_name():
    assert parse_tile_name("28.64,77.21.png") == (28.64, 77.21)
    assert parse_tile_name("dir/26.1,80.5.txt") == (26.1, 80.5)
    assert parse_tile_name("20.1749_72.7295.png") == (20.1749, 72.7295)   # real SentinelKilnDB name
    assert parse_tile_name("labels/26.85_80.95.txt") == (26.85, 80.95)
    with pytest.raises(ValueError):
        parse_tile_name("kiln_001.png")


def test_pixel_to_latlon_center_and_corner():
    lat, lon = pixel_to_latlon(64, 64, 26.0, 80.0)
    assert abs(lat - 26.0) < 1e-9 and abs(lon - 80.0) < 1e-9
    lat2, lon2 = pixel_to_latlon(0, 0, 26.0, 80.0)  # top-left is north-west of centre
    assert lat2 > 26.0 and lon2 < 80.0
    assert 880 < haversine_m(26.0, 80.0, lat2, lon2) < 930  # sqrt(640^2+640^2) ~ 905 m


def test_dedupe_keeps_best_of_close_pair():
    pts = [
        {"lat": 26.0, "lon": 80.0, "confidence": 0.6},
        {"lat": 26.0002, "lon": 80.0, "confidence": 0.9},   # ~22 m away: same kiln
        {"lat": 26.01, "lon": 80.0, "confidence": 0.5},     # ~1.1 km away: another kiln
    ]
    kept = dedupe_points(pts, radius_m=60)
    assert len(kept) == 2
    assert max(k["confidence"] for k in kept) == 0.9


def test_latlon_to_pixel_reverses_pixel_to_latlon():
    from kilns.geo import pixel_to_latlon, latlon_to_pixel
    for anchor in ("center", "topleft"):
        for px, py in [(0, 0), (64, 64), (100.5, 12.25)]:
            lat, lon = pixel_to_latlon(px, py, 26.85, 80.95, 128, 10.0, anchor)
            x, y = latlon_to_pixel(lat, lon, 26.85, 80.95, 128, 10.0, anchor)
            assert abs(x - px) < 0.05 and abs(y - py) < 0.05
