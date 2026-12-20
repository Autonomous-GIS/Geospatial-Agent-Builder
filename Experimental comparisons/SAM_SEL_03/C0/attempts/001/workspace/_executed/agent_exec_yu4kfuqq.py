import os
w=os.environ['AGENT_WORKSPACE']
note='''# Pinal County hospital proximity — decision note

## Findings

The analysis covers **95 Pinal County census tracts** and **135 hospital records** marked `OPEN` in Arizona. Six tracts contain at least one recorded open hospital (five contain one, one contains two); **89 have none inside their boundary**. Of those 89, **50 (52.6% of all Pinal tracts)** have a nearest recorded open Arizona hospital within 10 km; **39** are more than 10 km away. Across all tracts the median nearest-hospital distance is **8.44 km** (range **0.83–44.223 km**).

The highlighted condition is explicitly represented by `no_internal_hospital_within_10km` in `results.csv`: true when the internal-hospital count is zero and nearest-hospital distance is at most 10 km. These tracts have no facility recorded inside their boundaries, but a recorded open facility is geographically near. That is a proximity signal—not evidence of adequate capacity, travel time, access, or quality. Tracts over 10 km merit separate review, but the threshold alone does not establish unmet need.

## Method and caveats

Tracts were selected by Census FIPS `04`/`021` from the supplied Arizona tract GeoPackage. Internal counts use hospital point records whose coordinates fall strictly within a tract; records are counted, not deduplicated. Nearest distance is the WGS84 ellipsoidal (geodesic) distance from each tract's Census internal point (`INTPTLAT`/`INTPTLON`) to the closest supplied hospital record with state `AZ`, status `OPEN`, and usable coordinates. The 10 km cutoff is inclusive. Distances are straight-line, not road-network distances. The results inherit the supplied data's coverage, coordinate, status, and classification limitations; `OPEN` is treated as recorded, not independently verified.

`analysis.py` reproduces `results.csv` from the read-only inputs. It requires GeoPandas, pandas, NumPy, and pyproj.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))