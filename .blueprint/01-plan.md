# Plan: Brick Kiln Finder India

## One-liner
Researchers and students can find, count and outline brick kilns across north India from free satellite images, so that the pollution and labour around kilns can be studied with real numbers.

## Problem
Brick kilns are a big source of air pollution in north India and employ a lot of seasonal migrant workers, but nobody has an up-to-date map of where every kiln is. Counting them by hand from satellite images is slow. A model that spots kilns in Sentinel-2 images can turn a few thousand image tiles into a kiln map in minutes.

## What a brick kiln is
A brick kiln is a large outdoor furnace where clay bricks are baked hard. In the Indo-Gangetic Plain most are open-air kilns with a tall chimney: bricks are stacked in a long oval or rectangular trench and a fire moves slowly through them. From space a kiln looks like a pale oval or rectangle, roughly 100 m long, which is only about 10 pixels wide in a 10 m Sentinel-2 image. The dataset uses three types:
- **FCBK** (Fixed Chimney Bull's Trench Kiln): the older oval design, the most common type.
- **Zigzag**: a redesign where air zigzags through the bricks; burns less fuel and is cleaner; looks more rectangular.
- **CFCBK** (Continuous FCBK): a variant of the fixed chimney design; the rarest class in the data.

## Who it's for
- Primary user: the student (portfolio and research-internship applications), then researchers studying pollution or labour near kilns.
- Not for: government enforcement or any commercial use (the data licence is non-commercial).

## Data (checked on the dataset page)
- SentinelKilnDB (SustainabilityLabIITGN, Hugging Face): 62,671 hand-checked kilns (FCBK 33,963, Zigzag 26,764, CFCBK 1,944) in 114,300 Sentinel-2 tiles, 128 x 128 px at 10 m, Nov 2023 to Feb 2024.
- Labels are boxes (YOLO oriented boxes, YOLO plain boxes, DOTA), not outlines.
- Licence: CC BY-NC 4.0 (credit the authors, no commercial use).
- India only: the dataset also covers Pakistan, Bangladesh and Afghanistan and has no country column. Tiles are named by lat,lon, so India tiles are picked with an India border shape (a plain rectangle would pull in Pakistan and Bangladesh).

## Goal and success
- Goal type: portfolio (for research-internship applications)
- End goal: the full version (detector, SAM outlines, social angle), built in two versions.
- **Version 1** (finish this first):
  1. A kiln detector trained on India's tiles, with a reported test score (mAP).
  2. Boxes turned into kiln outlines with SAM.
  3. Kiln counts by type (FCBK, Zigzag, CFCBK) for one state: Uttar Pradesh for now, to be confirmed by counting India's tiles per state in the first data step.
  4. Frame selection: pick the clearest, cloud-free image for each kiln spot.
- **Version 2** (builds on version 1):
  1. Extend the counts and outlines to all of India's tiles.
  2. Social angle: how many kilns sit near villages and schools, using free OpenStreetMap locations.

## Constraints
- Time: flexible, at your own pace (sized as about 8h a week)
- Experience: built a few things
- Budget: free tiers only; training on a free Kaggle GPU (weekly quota and session time limits)
- Compute: training needs a GPU; the dataset is large, so v1 may use a subset.

## Risks
- Kaggle's free GPU has a weekly quota and session limits → train on a subset first, save checkpoints often.
- The social angle needs village and school locations → free OpenStreetMap data (version 2).
- Frame selection needs more than one image per spot, but SentinelKilnDB has one image per tile → pull extra Sentinel-2 dates for the same spots (source chosen in design).
- The dataset has no state column → map tile coordinates to states with a state border file.
- The full version is big → split into version 1 and version 2, and the features stage sizes version 1.

## Out of scope
- Pakistan, Bangladesh and Afghanistan tiles.
- Commercial use of the data or model.
- Live, real-time monitoring.
