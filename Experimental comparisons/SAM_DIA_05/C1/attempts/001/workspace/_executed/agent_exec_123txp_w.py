import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: Maricopa County mapped road-density extremes

**Decision:** The highest values primarily indicate concentrated mapped street linework, not a faulty tiny denominator. Small tracts and boundary accounting amplify some high values, so retain them with sensitivity flags rather than deleting them.

Road density is clipped mapped centerline length divided by tract polygon area, reported as km/km². Tracts and roads were projected to NAD83 / UTM zone 12N (EPSG:26912); road lines were intersected with each tract. The comparison includes all road features intersecting county tracts, including lines tagged to a neighboring county. Among 1,009 tracts, the median is **13.37 km/km²**; Tukey's 1.5-IQR upper fence is 23.04, with 17 tracts above it.

| Tract GEOID | Area (km²) | Clipped line (km) | Density (km/km²) | Boundary-overlap share |
|---|---:|---:|---:|---:|
| 04013420213 | 1.302 | 48.83 | **37.50** | 13.2% |
| 04013422659 | 1.004 | 30.08 | 29.95 | 23.8% |
| 04013422624 | 1.459 | 43.63 | 29.91 | 14.3% |
| County median | 2.584* | — | 13.37 | — |

The maximum tract is moderately small (area percentile 17.4, not in the smallest 5%), but its 48.8 km of clipped linework is substantial; 99.5% carries MTFCC S1400. Its area is only 0.07% different from Census ALAND. All 17 upper-tail tracts have geometry-vs-ALAND differences within 0.21%, and all tract polygons are valid. These checks weigh against an anomalous denominator as the main explanation.

Boundary accounting matters: linework coincident with tract edges is 16.3% of summed clipped length countywide. Half-allocating boundary-coincident length lowers the maximum to 35.02. Retaining one feature per exact duplicate geometry lowers it to 33.81; applying both sensitivities gives 31.34, still the county maximum and well above the adjusted median (11.75). Fourteen tracts remain above the recalculated 1.5-IQR fence. These are sensitivities, not proof duplicate records are errors or that half-allocation is uniquely correct.

*Median projected polygon area. Input vintage is unstated. Density describes mapped line concentration, not road access, connectivity, traffic, or speed. See `results.csv` for all tracts and sensitivity metrics; `analysis.py` reproduces the calculations.'''
(w/'decision_note.md').write_text(note)
print('words',len(note.split()),'bytes',len(note))
