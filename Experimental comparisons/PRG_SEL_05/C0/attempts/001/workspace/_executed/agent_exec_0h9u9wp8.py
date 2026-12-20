from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# King County tract-to-road proximity

## Decision and method

`analysis.py` uses Census `INTPTLAT`/`INTPTLON` as each tract's representative location and measures its straight-line shortest distance to the supplied road centerlines. The input contains 1,784 Washington tracts, 495 in King County, and 374,761 road features. A Shapely 2 `STRtree` nearest-neighbor index is a suitable scalable choice: it avoids a full 495 × 374,761 distance matrix while still considering every supplied WA road. Roads and points are projected to NAD83 / UTM zone 10N (EPSG:26910), so distances are in metres. All WA roads are retained rather than clipping to King County, allowing a neighboring-county road to win at the county edge.

## Accuracy check and results

The program checks a seeded, reproducible 12-tract reference subset against exhaustive point-to-every-road distance calculations using the same projected geometries. Maximum and mean absolute differences were both **0.000 m** (floating precision in this run). This validates the nearest-search computation against the supplied linework; it does not establish positional accuracy of that linework. `results.csv` contains one row for each of 495 unique King County GEOIDs. Median distance is **32.102 m**; range is **0.033–3,936.061 m**. All selected nearest roads in these results carry King County's county GEOID, 53033.

Run with `python analysis.py` (or pass `--data-dir` and `--output-dir`). Run tests with `python -m unittest -v`.

## Interpretation limits

A tract internal point is a single representative location, not its population-weighted center or an individual residence. It cannot describe within-tract variation, and distances may differ substantially from where residents live. Results are geometric proximity to mapped line features—not walking/driving distance, travel time, legal access, road width, sidewalks, or an entrance-to-road distance. Completeness, positional accuracy, and currency are limited by the supplied datasets; projection also entails small planar-distance distortion. Treat very small distances as approximate, not as evidence of physical contact or access.
'''
(w/'decision_note.md').write_text(note)
print(len(note.split()), [p.name for p in w.iterdir() if p.is_file() and p.name in ['results.csv','analysis.py','test_analysis.py','decision_note.md']])