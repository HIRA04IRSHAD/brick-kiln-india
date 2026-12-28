# Features: Brick Kiln Finder India

## v1 must-haves (5)
1. **India tile filter**: keep only SentinelKilnDB tiles inside India and tag each with its state, so counts per state are possible.
2. **Kiln detector**: a YOLO angled-box model trained on India's tiles, with mAP on the test split for each kiln type (FCBK, Zigzag, CFCBK).
3. **Kiln outlines**: SAM turns each detected box into an outline, with a hand-checked sample showing how many look right.
4. **State kiln count and map**: counts of each kiln type for Uttar Pradesh (or the state with most tiles), shown on a kiln map page in the repo.
5. **Frame selection**: for a sample of kiln spots, pull extra Sentinel-2 dates and keep the clearest, least cloudy one.

## Later (version 2)
- All-India counts and outlines: needs v1 working on one state first.
- Kilns near villages and schools (OpenStreetMap): the social angle, builds on all-India counts.
- Kiln size from outlines (area in m²): easy once outlines exist.

## Not doing
- Pakistan, Bangladesh, Afghanistan tiles: India only (D-1).
- Interactive demo app: results shown as a repo (D-8).
- Live monitoring or commercial use: out of scope and against the data licence.

## Time check
5 features ≈ 6 + 15 + 10 + 8 + 12 = about 51 hours ≈ 6 to 7 weeks at about 8h a week (you go at your own pace, so this is a guide).
