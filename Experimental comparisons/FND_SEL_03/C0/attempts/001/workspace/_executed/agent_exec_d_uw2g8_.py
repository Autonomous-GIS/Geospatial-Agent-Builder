from pathlib import Path
import geopandas as gpd, pandas as pd, os
out=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note — 10 km reach of recorded OPEN hospitals

## Result

**Point estimate: 115,933 Centre County residents** living within 10 km of at least one facility recorded as `OPEN` (about **73.1%** of the county population estimate of 158,576). A defensible tract-allocation range is **95,351–143,449 residents** (**60.1%–90.5%**).

| Measure | Residents | Share of county |
|---|---:|---:|
| Lower bound | 95,351 | 60.1% |
| Point estimate | 115,933 | 73.1% |
| Upper bound | 143,449 | 90.5% |

The bounds are *allocation bounds*, not statistical confidence limits. The lower bound counts only completely covered census tracts; the upper bound counts every resident of any touched tract. The point estimate allocates each tract's ACS population in proportion to the share of its polygon area in the coverage footprint. This assumes uniform population density within each tract. These estimates use the supplied tract population estimates and are rounded to whole residents.

## Spatial method and scope

- Used a 10,000 m straight-line buffer around every geocoded record whose status is `OPEN`, regardless of facility type. Four records' buffers reach Centre County: three with county listed as Centre (general acute care, psychiatric, rehabilitation) and one general acute care facility listed in Blair County, approximately 7.0 km from the Centre County boundary. Including the outside-county record follows the requested cross-boundary rule.
- Created buffers in projected CRS **EPSG:26918**, took their union, and clipped that footprint to the Centre County boundary (county GEOID 42027). Residents are assigned by Centre County tract, not by the hospitals' county labels.
- There are 41 Centre County tracts in the supplied tract/ACS inputs: 24 fully covered, 12 partially covered, and 5 not touched. ACS tract population estimates sum to 158,576.

## Reliability and interpretation

**Overall reliability: moderate-low for an actual resident count; useful as a transparent screening estimate.** The GIS overlay and broad bounds are reproducible from the supplied files, and the point estimate lies between explicit tract-based bounds. But the point estimate is sensitive to the within-tract distribution assumption: residents cluster in settlements, while tract area includes sparsely populated and possibly uninhabited land. The population bounds can therefore be wide and should not be interpreted as precise coverage counts.

Other material limitations: a 10 km Euclidean radius is not travel distance or travel time; the hospital file's observation date, completeness, and coordinate accuracy are not specified; `OPEN` is accepted as provided; and the calculation counts all listed types, including psychiatric and rehabilitation facilities, not just general acute-care hospitals. The supplied ACS file has population estimates but no margin-of-error fields, so sampling uncertainty is not represented. If the intended policy definition excludes certain facility types, or requires road-network access, recalculate under that definition before making decisions.

## Deliverables

- `population_reach.csv`: lower, point, and upper population estimates with shares and definitions.
- `coverage.gpkg` (EPSG:26918): `centre_county`, `open_hospitals_used`, `hospital_buffers_10km`, `coverage_within_centre`, and `centre_tract_reach` layers. The tract layer includes population, coverage fraction, and tract-level bound/point contributions.
'''
(out/'decision_note.md').write_text(note)
# Verify outputs and layers/records
print((out/'decision_note.md').stat().st_size)
print(pd.read_csv(out/'population_reach.csv').to_string(index=False))
for layer in ['centre_county','open_hospitals_used','hospital_buffers_10km','coverage_within_centre','centre_tract_reach']:
 d=gpd.read_file(out/'coverage.gpkg',layer=layer); print(layer,len(d),d.crs,d.geometry.is_valid.all())
