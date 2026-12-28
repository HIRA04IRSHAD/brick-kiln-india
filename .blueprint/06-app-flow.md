# App flow: Brick Kiln Finder India

> Adapted (D-10): there are no app screens. This doc maps the pipeline steps and how a reviewer moves through the results.

## Steps
| Step | Purpose | Feature |
|---|---|---|
| 01 Filter India | keep India's tiles, tag states, count per state | F1 |
| 02 Train detector | train YOLO angled-box model on India's train tiles | F2 |
| 03 Evaluate | mAP overall and per kiln type, example images | F2 |
| 04 SAM outlines | turn boxes on the v1 state into outlines | F3 |
| 05 Count and map | kiln counts by type, map page | F4 |
| 06 Frame selection | clearest Sentinel-2 date for sampled kiln spots | F5 |

## Pipeline flow
```mermaid
flowchart LR
  A[SentinelKilnDB tiles] --> B[01 Filter India]
  BD[India + state borders] --> B
  B --> C[02 Train detector]
  C --> D[03 Evaluate]
  C --> E[04 SAM outlines]
  E --> F[05 Count and map]
  E --> G[06 Frame selection]
  PC[Planetary Computer dates] --> G
  D --> R[README]
  F --> R
  G --> R
```

## Reviewer flow
```mermaid
flowchart LR
  README --> Score[metrics and example images]
  README --> Map[docs/map.html]
  README --> NB[notebooks 01 to 06]
  README --> Credits
```

## States per step
| Step | Empty | Running | Error |
|---|---|---|---|
| 01 Filter India | no tiles inside India → check border file and lat,lon order | progress per split | border file missing → stop with a clear message |
| 02 Train detector | no labels found → check data.yaml paths | epoch progress, checkpoint each epoch | Kaggle session ends → resume from last checkpoint |
| 03 Evaluate | no test tiles → stop | per-class scoring | missing checkpoint → point to step 02 output |
| 04 SAM outlines | no boxes above confidence → lower threshold or report zero | progress per tile | SAM out of GPU memory → smaller batches |
| 05 Count and map | no outlines → stop | building map | geojson invalid → re-run step 04 |
| 06 Frame selection | no dates found for a spot → mark as "no data" | per spot | Planetary Computer unreachable → retry later, keep partial CSV |
