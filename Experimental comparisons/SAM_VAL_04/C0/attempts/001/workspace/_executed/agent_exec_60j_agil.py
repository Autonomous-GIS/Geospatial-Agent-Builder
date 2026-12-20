import os
W=os.environ['AGENT_WORKSPACE']
note='''# Decision note: projected vs. geodesic hospital distance

**Decision:** For Pima County tract-level nearest-hospital screening, the local-projection method is consistent with geodesic distance in this dataset. Either method selects the same recorded OPEN hospital in every tract; use projected distances when convenient for local GIS work, but use geodesic distances when ellipsoidal straight-line distance is the required measure.

**Findings (270 tracts):** Each tract was represented by its Census internal point (INTPTLAT/INTPTLON). Distances were calculated to each recorded hospital with status OPEN, selecting the nearest independently by method. The input list contains 1,604 OPEN hospitals; all selected nearest facilities are in Arizona. The projected calculation used NAD83 / UTM zone 12N (EPSG:26912), appropriate to Pima County. The comparison used WGS84 ellipsoidal inverse geodesic distances. Distances and differences in `results.csv` are in kilometers; difference is projected minus geodesic.

Nearest-hospital identity agreed for **270/270 tracts (100%)**. Projected distances were shorter in every case, consistent with UTM's local scale factor. Absolute difference had a median of **1.716 m** and a maximum of **17.642 m**; relative absolute difference had a median of **0.0400%** and maximum of **0.0400%**. No tract had a relative difference above 1%.

These are straight-line distances from tract internal points to the recorded facility coordinates, not road-network or travel-time distances. Results depend on the supplied hospital records and OPEN status; they do not establish current operating status or clinical service availability. The comparison assesses projection choice, not coordinate accuracy or completeness.

`analysis.py` reproduces the comparison from the read-only inputs using `AGENT_DATA_DIR` and writes `results.csv` to `AGENT_WORKSPACE`.
'''
open(os.path.join(W,'decision_note.md'),'w').write(note)
print('words',len(note.split()),'files',[(f,os.path.getsize(os.path.join(W,f))) for f in ['results.csv','decision_note.md','analysis.py']])