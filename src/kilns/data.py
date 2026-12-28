"""Reading SentinelKilnDB: parquet rows to png tiles, YOLO OBB label lines."""
from __future__ import annotations

from collections import Counter
from pathlib import Path


def parse_obb_line(line: str) -> dict:
    """'cls x1 y1 x2 y2 x3 y3 x4 y4' -> {'cls': int, 'pts': [(x,y)*4]}."""
    parts = line.split()
    if len(parts) != 9:
        raise ValueError(f"expected 9 values, got {len(parts)}: {line!r}")
    cls = int(float(parts[0]))
    xy = [float(v) for v in parts[1:]]
    pts = list(zip(xy[0::2], xy[1::2]))
    return {"cls": cls, "pts": pts}


def read_obb_labels(path: str | Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []  # negative tile: no kilns
    return [parse_obb_line(l) for l in p.read_text().splitlines() if l.strip()]


def is_normalized(labels: list[dict]) -> bool:
    """YOLO OBB (ultralytics) wants corners as fractions of the tile (0-1)."""
    return all(0.0 <= v <= 1.0 for lab in labels for pt in lab["pts"] for v in pt)


def obb_to_xyxy(pts, tile_px: int = 128, normalized: bool = True) -> list[float]:
    """Axis-aligned box around the 4 corners, in pixels (used as a SAM prompt)."""
    s = tile_px if normalized else 1.0
    xs = [x * s for x, _ in pts]
    ys = [y * s for _, y in pts]
    return [min(xs), min(ys), max(xs), max(ys)]


def obb_center(pts, tile_px: int = 128, normalized: bool = True) -> tuple[float, float]:
    s = tile_px if normalized else 1.0
    return (sum(x for x, _ in pts) / 4 * s, sum(y for _, y in pts) / 4 * s)


def class_counts(label_files) -> Counter:
    c: Counter = Counter()
    for f in label_files:
        for lab in read_obb_labels(f):
            c[lab["cls"]] += 1
    return c


# Kiln totals on the dataset page (all four countries): FCBK 33,963; Zigzag 26,764; CFCBK 1,944.
DATASET_PAGE_ORDER = ("fcbk", "zigzag", "cfcbk")  # most to fewest


def guess_class_names(counts: Counter) -> dict[int, str]:
    """Guess which id is which type by ranking box counts against the dataset page.
    Only a guess: confirm against the dataset's own yaml or paper before training."""
    if len(counts) != 3:
        raise ValueError(f"expected 3 class ids, found {sorted(counts)}")
    ranked = [cid for cid, _ in counts.most_common()]
    return {cid: name for cid, name in zip(ranked, DATASET_PAGE_ORDER)}


def save_png(image_value, out_path: str | Path) -> None:
    """Write one parquet 'image' cell to a png. Handles raw bytes or {'bytes': ...}."""
    import io
    from PIL import Image

    raw = image_value["bytes"] if isinstance(image_value, dict) else image_value
    img = Image.open(io.BytesIO(raw))
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
