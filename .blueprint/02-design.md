# Design: Brick Kiln Finder India

> Adapted: the skill's design template is for web apps. For this ML project the "stack" is data, model, evaluation and how results are shown.

## Approach
A PyTorch computer-vision pipeline run in Kaggle notebooks: filter SentinelKilnDB to India, train a kiln detector on the boxes, turn boxes into outlines with SAM, count kilns by type per state, and pick the clearest image per kiln spot. Results go to a GitHub repo with a map and a short write-up.

## Platform
Kaggle notebooks with a free GPU; code and results on GitHub (portfolio).

## Stack
| Layer | Choice | Why (plain words) |
|---|---|---|
| Data | SentinelKilnDB India tiles (D-2), filtered by an India border file | ready-made boxes for 3 kiln types |
| Detector | YOLO with angled boxes (Ultralytics, PyTorch underneath) | the dataset already ships labels in this box format, and it trains fast on a free GPU |
| Outlines | SAM with box prompts | SAM draws an outline inside a box you give it, so no new labels are needed |
| Evaluation | mAP on the dataset's test split, per kiln type | the standard score for "how well does it find and box kilns" |
| State counts | tile coordinates matched to a state border file | the dataset has no state column |
| Frame selection | extra Sentinel-2 dates from Microsoft Planetary Computer, ranked by cloud cover | free, used from Python, so the clearest date per kiln spot can be picked in a notebook |
| Compute | free Kaggle GPU (D-3) | |
| Showing results | GitHub repo with the Kaggle notebooks, a kiln map page and a short write-up | a reviewer can read the code, see the map and the score in one place |

## How the pieces talk
Think of an assembly line: the India filter feeds tiles to the detector, the detector hands boxes to SAM, SAM hands outlines to the counter, and the counter fills the map. Each step saves its output to a file, so a Kaggle session that times out only loses one step.

## Risks and how we'll handle them
- Kaggle GPU quota → train on a subset first, save checkpoints.
- SAM outlines may be wrong on tiny 10 m kilns → check a sample by eye and report how many look right.
- Frame selection needs extra Sentinel-2 dates → small sample of kiln spots first; check Planetary Computer's access rules when building.
- Ultralytics is AGPL-licensed → fine for a public open-source portfolio repo; keep the repo public and credit it.
- The dataset is CC BY-NC → credited below; the project is non-commercial with a public repo (D-9).

## Credit and licence (goes into the repo README)
- Dataset: SentinelKilnDB by SustainabilityLabIITGN, Hugging Face, licence CC BY-NC 4.0. This project uses it for non-commercial study only.
- Cite:
```bibtex
@inproceedings{mondal2025sentinelkilndb,
  title={SentinelKilnDB: A Large-Scale Dataset and Benchmark for OBB Brick Kiln Detection in South Asia Using Satellite Imagery},
  author={Rishabh Mondal and Jeet Parab and Heer Kubadia and Shataxi Dubey and Shardul Junagade and Zeel B. Patel and Nipun Batra},
  booktitle={The Thirty-Ninth Annual Conference on Neural Information Processing Systems Datasets and Benchmarks Track},
  year={2025}
}
```
- Also credit: Ultralytics (AGPL-3.0), Segment Anything (SAM), Microsoft Planetary Computer and Copernicus Sentinel-2 data.

## Consistency check (before lock)
✅ consistent: every version 1 item in 01-plan.md has a tool here (detector, SAM outlines, state counts, frame selection); compute matches D-3; version 2's OpenStreetMap step is left for later.
