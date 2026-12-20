import os, pathlib, subprocess, json
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
note='''# Decision note: Centre County tract–hospital proximity

**Method.** For each of 41 Centre County (FIPS 42027) tracts, I used the supplied Census internal-point coordinates (not polygon centroids) as its representative location. I compared each point with every recorded hospital whose status is `OPEN` and whose coordinates are valid. WGS84 ellipsoidal geodesic distance (PyProj/Geod) was used; the 10 km threshold is inclusive. All qualifying tract–hospital pairs were retained. ACS `total_population_est` was joined one-to-one by 11-digit GEOID. The CSV has one row per tract, with facility IDs/types/distances, facility count, tract population, and explicit tract-unique versus relationship-level population fields.

**Findings.** All 41 tract points are covered by valid tract polygons, and all 41 have ACS population values. There are 37 qualifying links across 29 tracts and 3 recorded OPEN facilities, all in Centre County: hospital 22916803 (general acute care; 24 links), 19316823 (rehabilitation; 8), and 20116828 (psychiatric; 5). The source's facility-name field is simply “Pennsylvania”; IDs and types distinguish records. Twelve tracts (43,160 estimated residents) have no qualifying point-to-facility link. The 29 linked tracts contain 115,416 estimated residents counted once per tract.

Summing population once for each relationship gives 156,223 population-link units—40,807 (35.4%) above the linked-tract total. This is repeated attribution, not additional people: six tracts link to multiple facilities (four to two, two to three). Total estimated population across all Centre County tracts is 158,576.

**Limitations.** This is straight-line proximity from one representative point, not road travel/access, facility capacity, quality, or residents' actual locations. ACS estimate vintage and source snapshot dates are not identified in the supplied files. `OPEN` means the recorded status, not independently verified current operation; positional accuracy is also unknown.
'''
(W/'decision_note.md').write_text(note)
# Run final script and validation from saved artifact
p=subprocess.run(['python',str(W/'analysis.py')],capture_output=True,text=True,cwd=W)
print('run',p.returncode,p.stdout.strip(),p.stderr[:1000])
if p.returncode: raise SystemExit(p.returncode)
import pandas as pd, geopandas as gpd
r=pd.read_csv(W/'results.csv')
assert len(r)==41 and r.GEOID.nunique()==41
assert r.n_open_hospitals_within_10km.sum()==37
assert r.linked_tract_population_est.sum()==115416
assert r.relationship_population_est.sum()==156223
assert r.multiple_link_excess_population_est.sum()==40807
print('note words',len(note.split()),'outputs',[(f,(W/f).stat().st_size) for f in ['results.csv','decision_note.md','analysis.py']])