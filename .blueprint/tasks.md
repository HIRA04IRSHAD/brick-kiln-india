# Tasks: Brick Kiln Finder India

## Setup
- [x] Create the GitHub repo and folders from 05-trd.md (configs, notebooks, src/kilns, tests, outputs, docs)
  - done when: `git log` shows the first commit and the folders exist
- [x] Add README skeleton with the credit section and citation from 02-design.md, AGPL-3.0 LICENSE, .gitignore for data/ and weights
  - done when: README shows the SentinelKilnDB citation and `git status` ignores data/
- [x] Write requirements.txt from the TRD library list
  - done when: `pip install -r requirements.txt` works in a fresh Kaggle notebook
- [x] Set up a Kaggle notebook with GPU and internet on; add HF_TOKEN as a Kaggle secret if the download asks
  - done when: `torch.cuda.is_available()` prints True
- [x] Download SentinelKilnDB (YOLO angled-box labels) to Kaggle
  - done when: train/val/test image and label counts match the dataset page (71,856 / 23,952 / 18,492 images)

## F1 · India tile filter
- [x] Get India and state border files into data/borders/
  - done when: both load in geopandas and India's outline plots correctly
- [x] Write src/kilns/geo.py (point in India, point to state) + tests/test_geo.py
  - done when: Lucknow → India, Uttar Pradesh; Lahore and Dhaka → not India; tests pass
- [x] Notebook 01: parse lat,lon from file names, keep India tiles, tag state, write tiles.csv
  - done when: tiles.csv has one row per India tile, no row without a state
- [x] Write state_tile_counts.csv and pick the v1 state
  - done when: the table shows kilns per state and the v1 state is written in configs/settings.yaml (log a change if it isn't Uttar Pradesh)
- [x] Write configs/data.yaml for India-only splits + tests/test_labels.py
  - done when: YOLO reads the dataset without errors; label test passes

## F2 · Kiln detector
- [x] Notebook 02: train a small YOLO angled-box model on a 2,000-tile subset (smoke run)
  - done when: training finishes and a checkpoint is saved
- [x] Full training on India's train tiles with checkpoints each epoch
  - done when: best.pt is saved as a Kaggle output; resume from checkpoint works once
- [x] Notebook 03: mAP50 and mAP50-95 overall and per type on India's test tiles → metrics.json
  - done when: metrics.json matches 08-schema.md and includes the paper baseline with its source
- [x] Score card figure and 10 example tiles (07-ui-ux.md style)
  - done when: both PNGs are in outputs/figures/

## F3 · Kiln outlines
- [x] Write src/kilns/sam_outline.py (box → outline, pixel → lat/lon)
  - done when: one test tile gives an outline that sits on the kiln
- [x] Notebook 04: run detector + SAM on the v1 state's tiles → kilns_<state>.geojson
  - done when: the geojson opens in geopandas with all schema properties
- [x] Hand-check 50 random outlines, fill outline_checked
  - done when: the share marked "ok" is reported in the notebook

## F4 · State kiln count and map
- [x] Notebook 05: kiln_counts_<state>.csv with the confidence cut-off
  - done when: counts per type are written and the cut-off is recorded
- [x] Build docs/map.html with folium (colours, legend, popups from 07-ui-ux.md)
  - done when: the map opens in a browser and shows kilns by type
- [x] Turn on GitHub Pages for docs/
  - done when: the map's public link opens on a phone

## F5 · Frame selection
- [x] Write src/kilns/clouds.py (cloud score in a window round a point) + tests/test_clouds.py
  - done when: a cloudy fake image scores worse than a clear one
- [x] Notebook 06: for 50+ kiln spots, search Planetary Computer for Nov 2023 to Feb 2024 Sentinel-2 dates → frame_selection.csv
  - done when: each spot has its dates, cloud scores and one chosen date (or "no data")
- [x] Before/after strips for 5 spots
  - done when: the strip PNG is in outputs/figures/

## Deploy (write-up)
- [x] Fill the README in the 07-ui-ux.md order with numbers from outputs/ only
  - done when: every number in the README points to a file in outputs/
- [ ] Re-run all notebooks top to bottom on a 200-tile subset (skipped on 2026-12-28: the full runs are saved and their results are in `outputs/`)
  - done when: all six finish without errors
