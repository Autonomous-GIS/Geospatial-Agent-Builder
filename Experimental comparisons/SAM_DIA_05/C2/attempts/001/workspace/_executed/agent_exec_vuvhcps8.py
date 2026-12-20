import os
w=os.environ['AGENT_WORKSPACE']
note='''# Maricopa tract road-density decision note

**Decision.** The high values persist when roads are measured only inside each tract; they are not primarily a whole-road boundary-intersection artifact or a pathological area denominator. They indicate unusually concentrated *mapped centerline length*. Small tracts amplify density in some cases, and boundary-aligned roads are double-assigned in tract totals, so interpret individual values with the diagnostics below. Density is not a measure of connectivity or capacity.

Method: 1,009 Maricopa tracts (GEOID county 04013) and supplied Arizona roads were projected to EPSG:26912. For each tract, road lines were intersected and only the in-tract portions measured; a second, deliberately inflated diagnostic sums entire lengths of all intersecting features. Census ALAND, exact-geometry duplicate sensitivity and boundary overlap were also checked.

| Census tract (GEOID) | Area km² | clipped road km | clipped km/km² | whole-feature km/km² |
|---|---:|---:|---:|---:|
| 4202.13 (04013420213) | 1.302 | 48.83 | **37.50** | 112.5 |
| 4226.59 (04013422659) | 1.004 | 30.08 | 29.95 | 620.9 |
| 4226.24 (04013422624) | 1.459 | 43.63 | 29.91 | 80.5 |
| 4207.08 (04013420708) | 1.296 | 37.15 | 28.68 | 100.5 |
| 1125.21 (04013112521) | 0.576 | 14.20 | 24.64 | **1,146.5** |

County median clipped density is 13.37 km/km² (90th percentile 17.46); the highest is 37.50. The highest-density tract has the largest clipped road length in this comparison and is not in the smallest area decile (cutoff 1.259 km²). Other top tracts are small, so area contributes, but cannot account for the pattern alone. Top-area values agree with Census ALAND to under 0.1%; all tract polygons are valid. Countywide median absolute polygon-area/ALAND difference is 0.06% (maximum 13.5%, outside the top-ranked cases).

**Accounting cautions.** Summing whole intersecting road features overstates the clipped metric: median 3.25× and maximum 46.5× (tract 1125.21). Roads lying along tract boundaries are counted in both closed polygons: summed clipped length is 56,361 km versus 51,898 km in the dissolved tract footprint (4,463 km, 7.9% excess). Half-allocating boundary overlaps is only a sensitivity, not an ownership decision; tract 4202.13 falls from 37.50 to 35.02. Exact duplicate-geometry removal sensitivity lowers that tract to 33.81, still highest; exact overlaps were not automatically deleted because feature coincidence does not prove erroneous duplication.

Artifacts: `results.csv` gives all tracts and diagnostics; `analysis.py` reproduces the calculations. Road-source completeness and topology were not independently verified.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('wordcount',len(note.split()),'files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']])