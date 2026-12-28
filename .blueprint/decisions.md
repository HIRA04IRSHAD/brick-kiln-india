# Decisions: Brick Kiln Finder India

Every important choice and every change of approach is logged here. Old approaches are never deleted.

## D-1 · Region: India only
- Date: 2026-12-24
- Stage: plan
- Previous approach: none (first decision)
- Why: user said "we will only do it for India"
- Alternatives considered: all four countries in SentinelKilnDB (rejected: user wants India only)
- Affects: 01-plan.md, data filtering step

## D-2 · Dataset: SentinelKilnDB
- Date: 2026-12-24
- Stage: plan
- Previous approach: none (first decision)
- Why: largest open labelled kiln set, ready to train on; user picked brick kilns over settlement mapping
- Alternatives considered: Mumbai informal-settlement dataset (rejected: one city, 110 patches, no change over years)
- Affects: 01-plan.md, 02-design.md

## D-3 · Compute: free Kaggle GPU
- Date: 2026-12-24
- Stage: plan
- Previous approach: none (first decision)
- Why: user chose "kaggle gpu"
- Alternatives considered: Colab free GPU (rejected: user picked Kaggle); own laptop GPU (rejected: not chosen); paid cloud GPU (rejected: free tiers only)
- Affects: 01-plan.md, 02-design.md

## D-4 · Success target: detector + SAM outlines + social angle
- Date: 2026-12-24
- Stage: plan
- Previous approach: none (first decision)
- Why: user picked option C, the full version
- Alternatives considered: detector + one-state map only (rejected: user wants more); detector + SAM outlines without social angle (rejected: user wants the social story too)
- Affects: 01-plan.md, 03-features.md

## D-5 · Success target: full version at once → two versions
- Date: 2026-12-24
- Stage: plan
- Previous approach: detector + SAM outlines + social angle in one go (see D-4)
- Why we changed: user said "Use these changes" to splitting it so something is finished early; frame selection added to cover the research post's last skill
- Alternatives considered: keep one big version (rejected: nothing finished until the end)
- Affects: 01-plan.md, 03-features.md

## D-6 · Detector: Ultralytics YOLO with angled boxes
- Date: 2026-12-24
- Stage: design
- Previous approach: none (first decision)
- Why: user picked A; labels already in this format, fast on Kaggle
- Alternatives considered: torchvision Faster R-CNN (rejected: more work, label conversion); own small model (rejected: slowest to a good score)
- Affects: 02-design.md, 05-trd.md

## D-7 · Extra images for frame selection: Microsoft Planetary Computer
- Date: 2026-12-24
- Stage: design
- Previous approach: none (first decision)
- Why: user picked "Planetary"; free, Python access
- Alternatives considered: Google Earth Engine (rejected: needs sign-up); Copernicus Data Space (rejected: harder to use)
- Affects: 02-design.md, 05-trd.md

## D-8 · Showing results: GitHub repo with notebooks, map and write-up
- Date: 2026-12-24
- Stage: design
- Previous approach: none (first decision)
- Why: user picked "repo"
- Alternatives considered: Streamlit demo (rejected: not chosen); both (rejected: more work)
- Affects: 02-design.md, 06-app-flow.md, 07-ui-ux.md

## D-9 · Use and licence: non-commercial, public repo, dataset credited
- Date: 2026-12-24
- Stage: design
- Previous approach: none (first decision)
- Why: user said "give credit, and its just proj not commercial, public repo will be there"
- Alternatives considered: private repo (rejected: user wants it public)
- Affects: 02-design.md, repo README

## D-10 · Web-app stages: adapt for an ML project
- Date: 2026-12-24
- Stage: trd
- Previous approach: none (first decision)
- Why: user said "Lock and adapt"; app flow → pipeline flow, UI/UX → map and chart look, schema → output file columns
- Alternatives considered: skip all three (rejected: build needs the output formats); keep as written (rejected: screens, colours and database tables don't apply)
- Affects: 06-app-flow.md, 07-ui-ux.md, 08-schema.md

## D-11 · Look: calm and plain
- Date: 2026-12-24
- Stage: ui-ux
- Previous approach: none (first decision)
- Why: user picked "calm and plain"
- Alternatives considered: dark and techy (rejected: charts harder to read); bold (rejected: busier)
- Affects: 07-ui-ux.md, docs/map.html, README figures

## D-12 · TRD: borders and SAM library adjusted during build
- Date: 2026-12-24
- Stage: trd
- Previous approach: borders under a non-committed data/ folder; SAM via the segment-anything package (see TRD v1)
- Why we changed: tests need the border file in the repo (Natural Earth 1:50m, public domain, 114 KB); Ultralytics already ships SAM with box prompts, so one less library
- Alternatives considered: download borders in every notebook (rejected: tests skip on a fresh clone); keep segment-anything (rejected: extra install and code for the same model)
- Affects: 05-trd.md, 08-schema.md, .gitignore, notebooks 04

## D-13 · Map basemap: CartoDB Positron → OpenStreetMap
- Date: 2026-12-24
- Stage: ui-ux
- Previous approach: CartoDB Positron (see D-11)
- Why we changed: folium now warns that CartoDB tiles need an API key
- Alternatives considered: get a CartoDB key (rejected: a secret to manage for a portfolio map)
- Affects: 07-ui-ux.md, notebook 05

## D-14 Notebook 02 keeps a small output; notebooks 03-04 read best.pt from a zip too
- Date: 2026-12-24
- Stage: build
- Previous approach: notebook 02 saved a checkpoint every epoch and left the downloaded tiles in /kaggle/working
- Why we changed: the first full run saved a 9.42 GB output that Kaggle stored as one _output_.zip, so later notebooks can't find best.pt by folder path
- Now: notebook 02 keeps only last.pt/best.pt and deletes raw, extract and india folders at the end; find_best_pt() also looks inside an attached zip
- Affects: notebooks 02, 03, 04
