"""Writers for the output files in .blueprint/08-schema.md. They refuse rows
with missing columns, so every file matches the schema."""
from __future__ import annotations

import csv
import json
from pathlib import Path

SCHEMAS = {
    "tiles": ["tile_id", "lat", "lon", "split", "state", "n_kilns"],
    "state_tile_counts": ["state", "n_tiles", "n_kilns_fcbk", "n_kilns_zigzag", "n_kilns_cfcbk"],
    "kiln_counts": ["kiln_type", "n_predicted", "conf_threshold"],
    "frame_selection": ["kiln_id", "date", "item_id", "cloud_score", "chosen"],
}
KILN_PROPS = ["kiln_id", "tile_id", "kiln_type", "confidence", "box", "outline_checked"]
METRICS_KEYS = ["model", "epochs", "img_size", "seed", "map50", "map50_95", "per_class", "paper_baseline_map50"]


def write_csv(kind: str, rows: list[dict], path: str | Path) -> Path:
    cols = SCHEMAS[kind]
    for i, r in enumerate(rows):
        missing = [c for c in cols if c not in r]
        if missing:
            raise ValueError(f"{kind} row {i} missing {missing}")
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return p


def write_metrics(metrics: dict, path: str | Path) -> Path:
    missing = [k for k in METRICS_KEYS if k not in metrics]
    if missing:
        raise ValueError(f"metrics missing {missing}")
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(metrics, indent=2))
    return p


def write_kilns_geojson(kilns: list[dict], path: str | Path) -> Path:
    """kilns: dicts with KILN_PROPS plus 'geometry' (shapely polygon, lon/lat).
    'box' is a shapely polygon too; it is stored as a coordinate list property."""
    from shapely.geometry import mapping

    feats = []
    for i, k in enumerate(kilns):
        missing = [c for c in KILN_PROPS + ["geometry"] if c not in k]
        if missing:
            raise ValueError(f"kiln {i} missing {missing}")
        props = {c: k[c] for c in KILN_PROPS}
        props["box"] = mapping(k["box"])["coordinates"] if k["box"] is not None else None
        feats.append({"type": "Feature", "properties": props, "geometry": mapping(k["geometry"])})
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
    return p
