# PRD: Brick Kiln Finder India

## Users
- You (portfolio owner): want a finished, honest project that shows detection, segmentation and frame selection in PyTorch.
- A reviewer (professor or internship lead): wants to see the score, the map and the code in a few minutes.

## Features (v1 only)
### F1 · India tile filter
- User story: As the builder, I want only India's tiles, each tagged with a state, so that every count is for India and per state.
- Acceptance criteria:
  - [ ] Every kept tile's lat,lon falls inside India's border file; none from Pakistan, Bangladesh or Afghanistan.
  - [ ] Each kept tile has a state name; a table lists tiles and kilns per state, which confirms or changes the v1 state.
  - [ ] Train, val and test splits keep the dataset's own split.

### F2 · Kiln detector
- User story: As a reviewer, I want a clear test score, so that I can judge how well the model finds kilns.
- Acceptance criteria:
  - [ ] A YOLO angled-box model is trained on India's train tiles in Kaggle, with checkpoints saved.
  - [ ] mAP50 and mAP50-95 are reported on India's test tiles, overall and for FCBK, Zigzag and CFCBK.
  - [ ] The score is shown next to the dataset paper's own baseline, and weak classes (likely CFCBK, the rarest) are named honestly.
  - [ ] 10 example tiles with predicted boxes are saved as images.

### F3 · Kiln outlines
- User story: As the builder, I want outlines, not just boxes, so that the project covers segmentation.
- Acceptance criteria:
  - [ ] SAM produces one outline per detected box on the v1 state's tiles.
  - [ ] A random sample of 50 outlines is checked by eye, and the share that look right is reported.
  - [ ] Outlines are saved as a file (GeoJSON) with kiln type and confidence.

### F4 · State kiln count and map
- User story: As a reviewer, I want a map and a count, so that I can see the result at a glance.
- Acceptance criteria:
  - [ ] A table gives kiln counts by type for the v1 state.
  - [ ] A map page in the repo shows each kiln as a point or outline, coloured by type, and opens in a browser.
  - [ ] The README says counts come from model predictions, with the test score beside them.

### F5 · Frame selection
- User story: As the builder, I want the clearest image for each kiln spot, so that the project covers frame selection.
- Acceptance criteria:
  - [ ] For a sample of at least 50 kiln spots, Sentinel-2 dates from Nov 2023 to Feb 2024 are pulled from Planetary Computer.
  - [ ] Each date gets a cloud score, and the least cloudy one is kept.
  - [ ] A before/after strip (a cloudy date vs the chosen date) is saved for 5 spots.

## Non-functional
- Runs on a free Kaggle GPU; each notebook step finishes within one session and saves its output.
- Reproducible: fixed random seed, notebook steps run top to bottom, data versions written down.
- Honest: every number in the README comes from a saved output file.
- Licence: SentinelKilnDB credited, non-commercial (D-9).

## Out of scope
- See Later and Not doing in 03-features.md.
