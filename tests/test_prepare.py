"""Synthetic stand-in parquet (test only, never a reported result)."""
import io

import pytest
from conftest import BORDERS

pa = pytest.importorskip("pyarrow")
pq = pytest.importorskip("pyarrow.parquet")
Image = pytest.importorskip("PIL.Image")

from kilns.geo import StateLocator
from kilns.prepare import extract_split, find_label_column


def _png():
    b = io.BytesIO()
    Image.new("RGB", (128, 128)).save(b, format="PNG")
    return b.getvalue()


def test_extract_keeps_only_india(tmp_path):
    rows = {
        "image_name": ["26.85_80.95.png", "31.52_74.36.png", "25.59_85.14.png"],  # Lucknow, Lahore, Patna (real underscore format)
        "image": [_png(), _png(), _png()],
        "yolo_obb": ["0 0.1 0.1 0.2 0.1 0.2 0.2 0.1 0.2", "1 0.1 0.1 0.2 0.1 0.2 0.2 0.1 0.2", ""],
    }
    path = tmp_path / "train.parquet"
    pq.write_table(pa.table(rows), path)
    tiles, stats = extract_split(path, "train", str(tmp_path / "india"), StateLocator(BORDERS))
    assert stats["kept_india"] == 2 and stats["dropped_not_india"] == 1
    assert {t["state"] for t in tiles} == {"Uttar Pradesh", "Bihar"}
    assert (tmp_path / "india/labels/train/26.85_80.95.txt").exists()
    assert not (tmp_path / "india/labels/train/25.59_85.14.txt").exists()  # negative tile: no label file
    assert (tmp_path / "india/images/train/25.59_85.14.png").exists()


def test_find_label_column():
    assert find_label_column(["image_name", "image", "yolo_obb", "dota"]) == "yolo_obb"
    assert find_label_column(["image_name", "image"]) is None
