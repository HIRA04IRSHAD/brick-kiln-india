# Schema: Brick Kiln Finder India

> Adapted (D-10): no database. These are the columns of the output files the notebooks write. Think of each file as one sheet in a spreadsheet: each row is one thing (a tile, a kiln, a date), each column one fact about it.

## Tables (files)
### outputs/tiles.csv (India tiles only)
| Column | Type | Notes |
|---|---|---|
| tile_id | text | file name stem, "lat,lon" |
| lat, lon | float | tile centre, from the file name |
| split | text | train / val / test (dataset's own split) |
| state | text | from the state border file |
| n_kilns | int | label lines in the tile (0 = negative tile) |

### outputs/outline_check.csv (filled by hand)
| Column | Type | Notes |
|---|---|---|
| n | int | number shown on the check grid |
| kiln_id | text | links to the geojson |
| kiln_type | text | |
| outline_checked | text | ok / wrong |

### outputs/state_tile_counts.csv
| Column | Type | Notes |
|---|---|---|
| state | text | |
| n_tiles | int | |
| n_kilns_fcbk, n_kilns_zigzag, n_kilns_cfcbk | int | from ground-truth labels |

### outputs/metrics.json
| Field | Type | Notes |
|---|---|---|
| model, epochs, img_size, seed | text / int | training settings |
| map50, map50_95 | float | overall, India test tiles |
| per_class | object | {fcbk, zigzag, cfcbk} → {map50, map50_95, n_test} |
| paper_baseline_map50 | float | copied from the dataset paper, with source note |

### outputs/kilns_<state>.geojson (one feature per detected kiln)
| Property | Type | Notes |
|---|---|---|
| kiln_id | text | "<tile_id>_<n>" |
| tile_id | text | links to tiles.csv |
| kiln_type | text | fcbk / zigzag / cfcbk |
| confidence | float | detector score 0–1 |
| geometry | polygon | SAM outline in lat/lon |
| box | polygon | detector's angled box in lat/lon |
| outline_checked | text | "ok" / "wrong" / blank (only for the 50 hand-checked) |

### outputs/kiln_counts_<state>.csv
| Column | Type | Notes |
|---|---|---|
| kiln_type | text | |
| n_predicted | int | from the geojson, confidence ≥ threshold |
| conf_threshold | float | the cut-off used |

### outputs/frame_selection.csv (one row per spot per date)
| Column | Type | Notes |
|---|---|---|
| kiln_id | text | links to the geojson |
| date | date | Sentinel-2 acquisition date |
| item_id | text | Planetary Computer item id |
| cloud_score | float | 0 = clear, 1 = fully cloudy, over a small window round the kiln |
| chosen | bool | true for the clearest date per kiln |

## Relationships
```mermaid
erDiagram
  TILE ||--o{ KILN : contains
  KILN ||--o{ FRAME : "has dates"
  STATE ||--o{ TILE : holds
```
(A link between files works like a matching column in two sheets: kiln_id in frame_selection.csv points to the same kiln in the geojson.)

## Feature → file map
| Feature | Files |
|---|---|
| F1 India tile filter | tiles.csv, state_tile_counts.csv, class_names_guess.json |
| F2 Kiln detector | metrics.json |
| F3 Kiln outlines | kilns_<state>.geojson |
| F4 State count and map | kiln_counts_<state>.csv, docs/map.html |
| F5 Frame selection | frame_selection.csv |

## Access rules
- Committed: everything in outputs/ and docs/ (small, no raw imagery).
- Not committed: data/ (except the small public-domain border file in data/borders/) and model weights (size; the dataset licence asks for credit, not re-hosting).

## Consistency check (before lock)
✅ consistent: every file maps to a v1 feature in 03-features.md; nothing for Later items (all-India, villages and schools, kiln size); tools match 02-design.md and D-6, D-7.
