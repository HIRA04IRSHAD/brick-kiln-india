# TRD: Brick Kiln Finder India

> Adapted for an ML project: "routes" became pipeline steps (notebooks), since there is no web server.

## Folder structure
```
brick-kiln-india/
├── README.md                 # results, score, map link, credits (D-9)
├── LICENSE                   # AGPL-3.0 (because of Ultralytics)
├── requirements.txt
├── configs/
│   ├── data.yaml             # YOLO dataset file: paths + 3 classes
│   └── settings.yaml         # seed, v1 state, sample sizes
├── notebooks/
│   ├── 01_filter_india.ipynb
│   ├── 02_train_detector.ipynb
│   ├── 03_evaluate.ipynb
│   ├── 04_sam_outlines.ipynb
│   ├── 05_state_count_map.ipynb
│   └── 06_frame_selection.ipynb
├── src/kilns/                # small reusable functions the notebooks import
│   ├── geo.py                # point-in-India, point-to-state, pixel → lat/lon, duplicate removal
│   ├── data.py               # label reading, class-name guess, png writing
│   ├── prepare.py            # parquet → India-only YOLO folders
│   ├── sam_outline.py        # SAM mask → outline polygon
│   ├── clouds.py             # cloud score per Sentinel-2 date
│   └── outputs.py            # writers that follow 08-schema.md
├── tests/                    # quick checks on src/kilns
├── data/                     # NOT committed (see .gitignore), except borders/
│   ├── borders/              # India's states, Natural Earth 1:50m (public domain, 114 KB, committed)
│   └── india/                # filtered tiles + labels
├── outputs/                  # small result files that ARE committed
│   ├── state_tile_counts.csv
│   ├── metrics.json
│   ├── kilns_<state>.geojson
│   ├── kiln_counts_<state>.csv
│   ├── frame_selection.csv
│   └── figures/
└── docs/map.html             # kiln map page (GitHub Pages can serve it)
```

## Pipeline steps (in place of routes)
| Step | Notebook | Input → output | Feature |
|---|---|---|---|
| 1 | 01_filter_india | all tiles + border files → data/india/, outputs/state_tile_counts.csv | F1 |
| 2 | 02_train_detector | data/india train/val → best.pt checkpoint (Kaggle output) | F2 |
| 3 | 03_evaluate | best.pt + test tiles → outputs/metrics.json, figures | F2 |
| 4 | 04_sam_outlines | best.pt boxes on v1 state tiles → outputs/kilns_<state>.geojson | F3 |
| 5 | 05_state_count_map | geojson → kiln_counts_<state>.csv, docs/map.html | F4 |
| 6 | 06_frame_selection | sample of kiln points → Planetary Computer dates → frame_selection.csv, figures | F5 |

## Libraries
| Library | Why | Plain-words meaning |
|---|---|---|
| torch | runs the models | the engine under everything |
| ultralytics | YOLO angled-box training and scoring (D-6) | a ready-made kiln-finder you train on your boxes |
| SAM via ultralytics (`ultralytics.SAM`) | box → outline | draws the shape inside a box you point at; same SAM model, one less library |
| shapely | India/state borders, outlines as shapes | shapes you can test "is this point inside?" |
| pystac-client, planetary-computer | find and open extra Sentinel-2 dates (D-7) | a search box for satellite images |
| rasterio, numpy | read image bands, cloud score | open satellite pictures as numbers |
| folium | kiln map page | turns points into a zoomable web map |
| huggingface_hub, pyarrow | download SentinelKilnDB and read its parquet files | fetches the dataset and opens its tables |
| pytest | quick checks | tests that say "this still works" |

## Environment variables (names only, never values)
- `HF_TOKEN`: only if the dataset download asks for a Hugging Face login (store as a Kaggle secret).
- None needed for Planetary Computer reads, to confirm when building.

## Security and licences
- Tokens live in Kaggle secrets, never in notebooks or git.
- `data/` and model weights are not committed (too big; dataset licence says credit, not re-host).
- README credits SentinelKilnDB (citation in 02-design.md), Ultralytics, SAM, Planetary Computer, Copernicus.

## Testing
- `tests/test_geo.py`: a point in Lucknow is India and Uttar Pradesh; Lahore, Dhaka, Kathmandu and Kabul are not India; duplicate removal keeps the best of two close detections.
- `tests/test_prepare.py`: a made-up 3-row parquet keeps the 2 Indian tiles and drops Lahore (test stand-in only).
- `tests/test_outlines_and_outputs.py`: a square mask becomes a polygon at the right place; writers refuse rows missing schema columns.
- `tests/test_labels.py`: a sample OBB label line parses into 4 corners and a class 0–2.
- `tests/test_clouds.py`: a fully cloudy fake image scores worse than a clear one.
- Notebook check: each notebook runs top to bottom on a 200-tile subset.

## Glossary
- mAP: the average "how often the box is right" score; mAP50 counts a box right if it overlaps the true box by half.
- Angled box (OBB): a box that can rotate to fit a tilted kiln, instead of a box that is always upright.
- Checkpoint: a saved copy of the model mid-training, like saving a game.
- GeoJSON: a text file of shapes with map coordinates, which map tools can open.
- STAC: a catalogue standard for satellite images, like a library index card for each image.
