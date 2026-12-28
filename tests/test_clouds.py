import numpy as np
from kilns.clouds import cloud_score, pick_clearest


def test_cloudy_scores_worse_than_clear():
    clear = np.full((10, 10), 4)    # 4 = vegetation
    cloudy = np.full((10, 10), 9)   # 9 = cloud high probability
    half = clear.copy(); half[:5] = 8
    assert cloud_score(clear) == 0.0
    assert cloud_score(cloudy) == 1.0
    assert cloud_score(half) == 0.5


def test_pick_clearest_per_kiln():
    rows = [
        {"kiln_id": "a", "date": "2023-11-05", "cloud_score": 0.4},
        {"kiln_id": "a", "date": "2023-12-10", "cloud_score": 0.0},
        {"kiln_id": "b", "date": "2024-01-02", "cloud_score": 0.1},
        {"kiln_id": "b", "date": "2023-11-20", "cloud_score": 0.1},
    ]
    pick_clearest(rows)
    chosen = {(r["kiln_id"], r["date"]) for r in rows if r["chosen"]}
    assert chosen == {("a", "2023-12-10"), ("b", "2023-11-20")}
