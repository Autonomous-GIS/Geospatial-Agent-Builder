from pathlib import Path
import os
out=Path(os.environ['AGENT_WORKSPACE'])
text='''# Road–county boundary audit note

## Deliverables and scope

- `road_boundary_audit.csv` contains **all 374,761** road features from `roads_wa.gpkg` (layer `roads`), not just flagged records. Every non-geometry source attribute is retained, with added spatial-audit fields. The read-only source files were not modified.
- The road inventory covers Washington statewide. The audit compares its recorded `county_geoid` values to the supplied county polygons in `counties.geojson`, using the 39 features with `STATEFP = 53`. King County is `GEOID = 53033`.
- `source_row` is the zero-based feature order as read from the source layer and is the unambiguous row-level cross-reference to the source geometry. `LINEARID` is retained but is not unique (354 records are additional occurrences of a repeated `LINEARID`). Geometry is not duplicated into the CSV; it remains in the unchanged GeoPackage.

## Result

For the **66,653 roads recorded as King County**:

| Audit status | Count | Interpretation |
|---|---:|---|
| `STRONG_MATCH` | 65,844 | At least 99% of the feature's length lies in the recorded King County polygon, with at least 50% of total feature length covered by Washington county polygons. |
| `PARTIAL_MATCH` | 223 | 50% to less than 99% of total feature length lies in King County, with at least 50% of the feature covered by county polygons. |
| `ASSOCIATION_MISMATCH` | 524 | At least 50% of the feature is covered by county polygons, but less than 50% lies in its recorded county. These are review candidates, not automatically proven errors. |
| `LOW_COVERAGE_REVIEW` | 17 | Some county overlap exists, but less than 50% of the feature's length is covered by any supplied Washington county polygon; the association is inconclusive from this comparison. |
| `NO_INTERSECTION` | 45 | No positive-length overlap with a supplied Washington county polygon. The boundary comparison cannot assess the county code. |

Among the **66,591 King records with adequate polygon coverage** (at least 50%), 66,067 (99.21%) are strong or partial matches; 524 (0.79%) are mismatch candidates. Of these matches, 65,844 are strong (at least 99%). Separately, 314 roads recorded in another county have positive-length overlap with the King polygon. Those may be boundary-crossing features and are not, by that fact alone, errors.

For context, the statewide status counts are 368,120 strong matches, 2,567 partial matches, 3,244 mismatch candidates, 210 low-coverage reviews, and 620 with no county intersection. Of 373,931 features with at least 50% county-polygon coverage, 370,687 (99.13%) are strong or partial matches.

## Method and interpretation

1. Read the road layer and the supplied county file in their declared CRS (both EPSG:4326); selected Washington counties by `STATEFP`.
2. Reprojected both to **EPSG:32610 (UTM zone 10N)** for planar length calculations in metres. This is suitable for the King County focus; the statewide percentages are approximate, particularly toward the eastern edge of Washington.
3. Spatially intersected every road with candidate Washington county polygons. For each road, summed positive-length intersection with its recorded county and with all counties. Point-only touches (intersection length at or below 0.001 m) do not count as overlap.
4. Calculated overlap percentages against the full projected line length. `county_coverage_length_pct` is the fraction of the road covered by any supplied Washington county polygon; `recorded_county_length_pct` is the fraction in the recorded county. `dominant_mapped_geoid` is the county with the greatest positive-length overlap. `mapped_county_geoids` lists all counties with positive-length overlap, separated by `|`.
5. Applied the thresholds displayed above. They are transparent audit conventions, **not** a supplied agency specification or legally authoritative rule. In particular, a line feature can cross county boundaries, and a geometry/code disagreement is a prompt for review—not proof of a bad source record.

## Limits

This is a comparison against the supplied boundary file only; no independent boundary vintage, county-code specification, or road segmentation policy was supplied. Coastlines, water, boundary differences, and road features extending beyond county polygons can produce low-coverage or no-intersection results. No source attributes or geometries were repaired or changed. The findings assess the configured boundary-overlap checks only and do not establish general dataset correctness.
'''
(out/'audit_note.md').write_text(text,encoding='utf-8')
# validate deliverable row coverage, uniqueness, statuses, and note presence
import pandas as pd
csv=out/'road_boundary_audit.csv'; d=pd.read_csv(csv,dtype={'county_geoid':'string'})
assert len(d)==374761 and d.source_row.is_unique
assert d.audit_status.notna().all()
assert (out/'audit_note.md').is_file()
print('files',[(p.name,p.stat().st_size) for p in [csv,out/'audit_note.md']])
print('rows',len(d),'source rows unique',d.source_row.is_unique,'status counts',d.audit_status.value_counts().to_dict())