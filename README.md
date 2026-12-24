# Rain Ready Morrisville

A free, mobile-first guide for homeowners in Morrisville Borough, Bucks County, PA:
trace where the rain on your roof flows, and learn five simple, safe ways to keep
water out of basements and off the street.

**Moved:** the live site is now https://flood-atlas.com/Morrisville/ and its source lives in `Morrisville/` of [scott-jeffers/exton-stormwater](https://github.com/scott-jeffers/exton-stormwater). The old address https://scott-jeffers.github.io/morrisville-pa/ redirects there. Make changes in exton-stormwater, not here.

## What's here
- `index.html`, `style.css`, `app.js` — static site (Leaflet + proj4, no build step).
- `data/flow.geojson` — surface flow paths (≥1 acre drainage), D8 routing on USGS 3DEP 1 m lidar (PA 17-County project), resampled to 2 m.
- `data/lowspots.png` — closed depressions ≥6 in deep and ≥100 m².
- `data/fdir.png` — flow-direction grid used by the in-browser raindrop tracer
  (R = D8 code×28, G = depression depth in 5 cm steps, B = 255 river/no-data, 200 canal, 170 pond, 128 low spot).
- `tools/mkfdir.py` — script that builds the grid (pysheds).

## Limits
Lidar sees the ground, not storm pipes or pumps. The map shows where water heads
when the drainage system is full or blocked. Educational only — not an engineering
study, flood forecast, or official flood map.

Photos: Wikimedia Commons, credited on the page (`img/credits.json`).
Independent volunteer project; not affiliated with Morrisville Borough, Bucks County or FEMA.

## License
Free to use and share with credit, not for commercial use. © 2026 Anthropocene Engineering, LLC. Created by Scott Jeffers. Our content is under CC BY-NC 4.0 and our code under PolyForm Noncommercial 1.0.0, with an extra permission for the borough, Bucks County and those working for them. Public data, photos and other people's software keep their own terms. See [LICENSE.md](LICENSE.md).
