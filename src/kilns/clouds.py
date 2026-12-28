"""Cloud score for a small window round a kiln, from Sentinel-2 L2A's SCL band.

SCL (scene classification) values counted as "not clear":
0 no data, 1 saturated/defective, 3 cloud shadow, 8 cloud medium, 9 cloud high, 10 thin cirrus.
Score = share of such pixels in the window: 0 = clear, 1 = fully cloudy.
"""
from __future__ import annotations

import numpy as np

NOT_CLEAR = (0, 1, 3, 8, 9, 10)


def cloud_score(scl_window: np.ndarray) -> float:
    a = np.asarray(scl_window)
    if a.size == 0:
        return 1.0
    return float(np.isin(a, NOT_CLEAR).mean())


def pick_clearest(rows: list[dict]) -> list[dict]:
    """rows: [{'kiln_id', 'date', 'cloud_score', ...}]. Marks chosen=True on the
    lowest-score date per kiln (ties: earliest date)."""
    best: dict[str, dict] = {}
    for r in rows:
        k = r["kiln_id"]
        cur = best.get(k)
        if cur is None or (r["cloud_score"], str(r["date"])) < (cur["cloud_score"], str(cur["date"])):
            best[k] = r
    chosen = {id(v) for v in best.values()}
    for r in rows:
        r["chosen"] = id(r) in chosen
    return rows
