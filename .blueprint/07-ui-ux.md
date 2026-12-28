# UI/UX: Brick Kiln Finder India

> Adapted (D-10): covers the look of the map page, charts and README figures, not app screens.

## Vibe
Calm, plain, readable. A reviewer should read the result in ten seconds, and colour-blind readers should see the same thing.

## Colors
Kiln-type colours come from the Okabe-Ito colour-blind-safe set.
| Role | Hex |
|---|---|
| Background | #FFFFFF |
| Text | #1F2328 |
| Muted text, grid lines | #6E7781 / #D0D7DE |
| FCBK | #E69F00 (orange) |
| Zigzag | #0072B2 (blue) |
| CFCBK | #009E73 (green) |
| Error / low-confidence | #D55E00 (vermilion) |

## Typography
- Font: system font stack (zero setup); charts use matplotlib's default sans.
- Sizes: chart titles 14 px, labels 11 px, map legend 12 px.

## Components
- Map page (folium): light basemap (OpenStreetMap; CartoDB tiles now need an API key in folium), kilns as small circles or outlines coloured by type, legend top right, popup with type and confidence, state border drawn in grey.
- Score card figure: mAP50 overall and per type as a plain horizontal bar chart, with the paper baseline as a thin grey line.
- Example tiles: 2 x 5 grid, predicted boxes in the type colour, true boxes dashed grey.
- Frame selection strip: cloudy date on the left, chosen date on the right, date and cloud score under each.
- Counts table: Markdown table in the README, kiln types as rows.

## Layout per screen
### docs/map.html
Full-width map centred on the v1 state; legend top right; a one-line note at the bottom: "Kilns found by a model with test mAP50 = <value>; see README."
### README
Title → one-line pitch → map screenshot linking to the map → score card → counts table → example tiles → frame selection strip → how to run → credits.

## Accessibility
- Colours are colour-blind safe; kiln types also differ by marker shape on figures (circle, square, triangle).
- Text contrast at least 4.5:1; every figure has a short caption and alt text in the README.
