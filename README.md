# Brick Kiln Finder India

Find, outline and count brick kilns in Indian Sentinel-2 satellite images with PyTorch, so the pollution and labour around kilns can be studied with real numbers.

> **Status:** version 1 done for one state, Uttar Pradesh. All six notebooks have run on Kaggle. Every number below comes from a file in `outputs/`.

## What a brick kiln is
A large outdoor oven where clay bricks are baked. In north India most have a tall chimney and an oval or rectangular trench of bricks; from space a kiln is a pale shape roughly 100 m long, about 10 pixels in a 10 m Sentinel-2 image. Three types: **FCBK** (fixed chimney, oval, most common), **Zigzag** (cleaner redesign), **CFCBK** (rare variant).

## Kiln map
[![Map of predicted brick kilns in Uttar Pradesh, coloured by type](docs/map.png)](docs/map.html)

*A still picture of the 22,372 predicted kilns, drawn from `outputs/kilns_uttar_pradesh.geojson` with no background map (FCBK orange, Zigzag blue, CFCBK green). The interactive map, [docs/map.html](docs/map.html), shows the same kilns as dots on OpenStreetMap; click one for its type and confidence.*

## How well the detector works
![Score card: mAP50 overall and per kiln type on India's test tiles](outputs/figures/score_card.png)

*Scored on India's test tiles only (`outputs/metrics.json`).*

| | mAP50 | mAP50-95 |
|---|---|---|
| All kilns | 0.781 | 0.416 |
| FCBK | 0.744 | 0.390 |
| Zigzag | 0.810 | 0.440 |
| CFCBK | 0.790 | 0.419 |

Model: YOLO11s with angled boxes, 60 epochs, 256 px images, seed 42. The SentinelKilnDB paper reports a class-agnostic mAP50 of 0.7556 for its benchmark model; that score is on all of South Asia with a larger model, so it is a rough guide, not a like-for-like comparison.

## Kilns in Uttar Pradesh
| Kiln type | Predicted kilns |
|---|---|
| FCBK | 14,617 |
| Zigzag | 6,119 |
| CFCBK | 1,636 |
| **Total** | **22,372** |

*Model predictions at a confidence cut-off of 0.25 (`outputs/kiln_counts_uttar_pradesh.csv`), not a confirmed count.*

Outline check: 50 kilns picked at random had their outlines looked over. 39 looked right, 0 looked wrong and 11 were unsure, mostly kilns at a tile's edge or faint patches. This check was AI-assisted, not done by a person (`outputs/outline_check_summary.json`).

## Example tiles
![Ten India test tiles with predicted kiln boxes in type colours and true boxes dashed grey](outputs/figures/example_tiles.png)

*Predicted boxes in the type colour; true boxes dashed grey.*

## Picking a clear winter image
![Cloudiest date beside the chosen clear date for 5 kiln spots](outputs/figures/frame_selection_strip.png)

*Left: the image with the worst cloud score for a kiln. Right: the image picked as clearest. Date and cloud score above each. The three blank left panels are thick cloud covering the whole 1.3 km view: the true-colour image turns white where cloud is brighter than its range, while missing data would show black. The fourth row's left image looks mostly clear but scored 1.00. The score only covers the 200 m round the kiln and comes from Sentinel-2's own cloud mask, so this is likely thin cloud or a mask mistake; it could not be checked here.*

For 60 kilns picked at random, every Sentinel-2 image from Nov 2023 to Feb 2024 was scored for cloud in a 200 m window round the kiln. Each kiln had a median of 32 images on 24 different dates (some dates appear twice, as two processed copies or two overlapping satellite tiles), and every kiln got a chosen image with a cloud score of 0. When several images score 0, the earliest is kept, so all 60 chosen dates fall between Nov 1 and Nov 6, 2023 (`outputs/frame_selection.csv`).

## How it works
1. **Filter India** (`01`): keep SentinelKilnDB tiles inside India (Natural Earth state borders) and tag each with its state.
2. **Train** (`02`): YOLO with angled boxes (Ultralytics) on India's train tiles, on a free Kaggle GPU.
3. **Evaluate** (`03`): mAP50 and mAP50-95 overall and per kiln type on India's test tiles.
4. **Outline** (`04`, `04b`): SAM turns each detected box into an outline; overlapping tiles are de-duplicated (kilns closer than 60 m count once).
5. **Count and map** (`05`): kilns by type for one state, on a map.
6. **Frame selection** (`06`): for sampled kiln spots, every Sentinel-2 date Nov 2023 to Feb 2024 from Microsoft Planetary Computer is scored for cloud with the scene classification (SCL) band, and the clearest is kept.

## Run on Kaggle
1. Create a Kaggle dataset from this folder (name it `brick-kiln-india`).
2. New notebook → File > Import notebook → `notebooks/01_filter_india.ipynb`; Add Input → your `brick-kiln-india` dataset; Settings → Internet **on**.
3. Save Version → Save & Run All. Then notebooks 02 to 06 in order (02 to 04 need a GPU). Each notebook says which earlier output to attach and what it writes.

## Tests
```
pip install shapely numpy pytest pyyaml opencv-python-headless pyarrow pillow
python -m pytest -q tests
```

## Limits
- The counts are model predictions, not a census. Read them next to the test score above.
- The outline check and the check that a tile's name marks its centre (not its corner) were AI-assisted, not done by a person.
- The cloud score uses Sentinel-2's own cloud classes, which miss winter haze: a date can score 0 and still look hazy (the Nov 6 image in the strip). Ties go to the earliest date, which is why every chosen date is in early November; breaking ties by haze instead would pick better images.
- The paper's score is on a different region and model, so it is not a like-for-like comparison.
- The 1:50m state borders are simplified: a tile within about 1-2 km of a border can be tagged to the wrong side.
- The border file shows Natural Earth's de facto boundaries, not the Survey of India boundary; it is used only to tag tiles in the Indo-Gangetic Plain, and published maps show only Uttar Pradesh's outline.

## Credits and licence
- **Data:** SentinelKilnDB by SustainabilityLabIITGN (Hugging Face), CC BY-NC 4.0. This project is non-commercial.
```bibtex
@inproceedings{mondal2025sentinelkilndb,
  title={SentinelKilnDB: A Large-Scale Dataset and Benchmark for OBB Brick Kiln Detection in South Asia Using Satellite Imagery},
  author={Rishabh Mondal and Jeet Parab and Heer Kubadia and Shataxi Dubey and Shardul Junagade and Zeel B. Patel and Nipun Batra},
  booktitle={The Thirty-Ninth Annual Conference on Neural Information Processing Systems Datasets and Benchmarks Track},
  year={2025}
}
```
- **Imagery for frame selection:** Copernicus Sentinel-2 data, via Microsoft Planetary Computer.
- **Models:** Ultralytics YOLO (AGPL-3.0), Segment Anything (Meta AI), run through Ultralytics.
- **Borders:** Natural Earth (public domain).
- **Code licence:** AGPL-3.0 (see `LICENSE`), because it builds on Ultralytics.
