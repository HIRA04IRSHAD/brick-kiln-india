"""Download SentinelKilnDB, keep India's tiles, and lay them out the way YOLO wants:
india_dir/images/<split>/<lat_lon>.png and india_dir/labels/<split>/<lat_lon>.txt

Safe to re-run: finished splits are skipped (a marker file is written per split).
The dataset page shows parquet files with 'image_name' and 'image' (bytes) columns.
Where the labels live is not stated there, so find_label_column() looks for them
and stops with a clear message if it can't tell.
"""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

from .data import parse_obb_line, save_png
from .geo import StateLocator, parse_tile_name


def download(repo_id: str, raw_dir: str) -> Path:
    from huggingface_hub import snapshot_download

    return Path(snapshot_download(repo_id=repo_id, repo_type="dataset", local_dir=raw_dir))


def find_parquets(raw_dir: str) -> dict[str, Path]:
    found = {}
    for p in sorted(Path(raw_dir).rglob("*.parquet")):
        for split in ("train", "val", "test"):
            if split in p.parts or p.stem.startswith(split):
                found.setdefault(split, p)
    return found


def describe(parquet: Path, n: int = 2) -> str:
    """Schema plus a short look at the first rows, to send back if anything is unclear."""
    import pyarrow.parquet as pq

    f = pq.ParquetFile(parquet)
    lines = [f"{parquet}  rows={f.metadata.num_rows}", str(f.schema_arrow)]
    batch = next(f.iter_batches(batch_size=n))
    for row in batch.to_pylist():
        lines.append({k: (f"<{len(v)} bytes>" if isinstance(v, (bytes, bytearray)) else
                          ("<image dict>" if isinstance(v, dict) and "bytes" in v else str(v)[:200]))
                      for k, v in row.items()}.__repr__())
    return "\n".join(lines)


def find_label_column(columns: list[str]) -> str | None:
    """Prefer a YOLO-OBB label column; return None if no label column is visible."""
    low = {c.lower(): c for c in columns}
    for key in ("yolo_obb", "yolo_obb_labels", "obb", "labels_obb"):
        if key in low:
            return low[key]
    cands = [c for c in columns if "obb" in c.lower() and "dota" not in c.lower()]
    return cands[0] if len(cands) == 1 else None


def extract_split(parquet: Path, split: str, india_dir: str, locator: StateLocator,
                  label_col: str | None = None, batch_size: int = 512) -> tuple[list[dict], Counter]:
    """Write India's tiles and labels for one split. Returns tile rows (schema: tiles)
    and a counter of kept / dropped tiles and label class ids."""
    import pyarrow.parquet as pq

    img_dir = Path(india_dir) / "images" / split
    lab_dir = Path(india_dir) / "labels" / split
    img_dir.mkdir(parents=True, exist_ok=True)
    lab_dir.mkdir(parents=True, exist_ok=True)
    f = pq.ParquetFile(parquet)
    cols = f.schema_arrow.names
    label_col = label_col or find_label_column(cols)
    if label_col is None:
        raise RuntimeError(
            "No YOLO-OBB label column found in " + str(parquet) + ". Columns: " + ", ".join(cols)
            + ". Send this message back so the label step can be fixed.")
    rows, stats = [], Counter()
    for batch in f.iter_batches(batch_size=batch_size):
        for r in batch.to_pylist():
            name = Path(str(r["image_name"])).name
            lat, lon = parse_tile_name(name)
            state = locator.state_of(lat, lon)
            if state is None:
                stats["dropped_not_india"] += 1
                continue
            stem = name[:-4] if name.lower().endswith(".png") else name
            save_png(r["image"], img_dir / f"{stem}.png")
            text = r.get(label_col) or ""
            if isinstance(text, (list, tuple)):
                text = "\n".join(map(str, text))
            lines = [l for l in str(text).splitlines() if l.strip()]
            for l in lines:
                stats[f"cls_{parse_obb_line(l)['cls']}"] += 1
            if lines:
                (lab_dir / f"{stem}.txt").write_text("\n".join(lines) + "\n")
            stats["kept_india"] += 1
            rows.append({"tile_id": stem, "lat": lat, "lon": lon, "split": split,
                         "state": state, "n_kilns": len(lines)})
    (Path(india_dir) / f".done_{split}").write_text(str(len(rows)))
    return rows, stats


def write_tiles_csv(rows: list[dict], path: str | Path) -> None:
    from .outputs import write_csv

    write_csv("tiles", rows, path)


def read_tiles_csv(path: str | Path) -> list[dict]:
    with open(path) as f:
        out = []
        for r in csv.DictReader(f):
            r["lat"], r["lon"], r["n_kilns"] = float(r["lat"]), float(r["lon"]), int(r["n_kilns"])
            out.append(r)
        return out


def write_data_yaml(india_dir: str, class_names: dict[int, str], path: str | Path) -> Path:
    import yaml

    doc = {"path": str(india_dir), "train": "images/train", "val": "images/val", "test": "images/test",
           "names": {int(k): v for k, v in sorted(class_names.items())}}
    p = Path(path)
    p.write_text(yaml.safe_dump(doc, sort_keys=False))
    return p
