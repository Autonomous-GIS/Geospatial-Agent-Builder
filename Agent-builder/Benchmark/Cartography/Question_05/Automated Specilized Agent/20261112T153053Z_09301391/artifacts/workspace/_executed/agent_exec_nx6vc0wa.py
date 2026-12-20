import os, json, numpy as np, geopandas as gpd, pandas as pd
from pathlib import Path
from pyproj import Geod
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
s=gpd.read_file(D/'park_property_area_nta.gpkg'); d=gpd.read_file(D/'park_space_draft_map.gpkg')
merged=s[['nta2020','park_property_m2','park_property_fraction','geometry']].merge(d[['nta2020','mapped_park_area','geometry']],on='nta2020',suffixes=('_s','_d'),validate='one_to_one')
geom_eq=[a.equals(b) for a,b in zip(merged.geometry_s,merged.geometry_d)]
print('geometries equal',sum(geom_eq),'/',len(geom_eq))
geod=Geod(ellps='WGS84')
area=np.array([abs(geod.geometry_area_perimeter(x)[0]) for x in s.geometry])
calc=s.park_property_m2.to_numpy()/area
valid=s.park_property_fraction>0
rel=(s.loc[valid,'park_property_fraction'].to_numpy()-calc[valid.to_numpy()])/calc[valid.to_numpy()]
print('source share relative vs park m2/geod NTA polygon area: mean %.5f%% max abs %.5f%%'%(100*rel.mean(),100*np.abs(rel).max()))
# Validate exported layer and produce thumbnail metadata.
out=gpd.read_file(W/'park_property_coverage_final.gpkg',layer='nta_coverage')
print('export',len(out),out.crs.to_epsg(),out.nta2020.is_unique,out.coverage_class.value_counts().to_dict())
print('values match',np.allclose(out.park_property_fraction,s.park_property_fraction))
for fn in ['park_property_coverage_brooklyn_queens_bronx.png','park_property_coverage_brooklyn_queens_bronx.pdf','park_property_coverage_nta_values.csv']:
 p=W/fn; print(fn,p.stat().st_size)
from PIL import Image
im=Image.open(W/'park_property_coverage_brooklyn_queens_bronx.png'); print('png size',im.size)
# Update compact work state.
state=json.loads((W/'skill_task_state.json').read_text())
state['verified_evidence']=[
 {'observation':'Source contains exactly 201 unique, valid NTA geometries for Brooklyn (69), Queens (82), and Bronx (50); no nulls in IDs, names, borough, park area, or park share; no invalid/empty geometries; values nonnegative and share in [0,1].','artifact':'data/park_property_area_nta.gpkg'},
 {'observation':'Draft layer contains all 201 NTAs and its mapped_park_area matches park_property_m2 for every NTA; geometries also match all 201. Therefore the draft maps absolute property-area totals (m²), not neighborhood coverage share.','artifact':'data/park_space_draft_map.gpkg'},
 {'observation':'Supplied park_property_fraction agrees closely with park_property_m2 divided by WGS84 geodesic NTA polygon area; max absolute relative discrepancy is under 0.07%. This supports interpreting the fraction as share of total NTA polygon area, not land-only area.','artifact':'data/park_property_area_nta.gpkg'},
 {'observation':'Area-weighted borough shares based on summed supplied property area / summed geodesic polygon area: Bronx 20.99%, Queens 8.63%, Brooklyn 8.29%. Class totals for fixed bins 0, >0–2, >2–5, >5–10, >10–25, >25–50, >50–100% are 13, 60, 51, 35, 17, 2, 23 NTAs (201 total).','artifact':'workspace/park_property_coverage_borough_summary.csv'},
 {'observation':'Rendered final map visually reviewed; shared ordered sequential classes, NTA borders, borough labels, class counts, borough aggregate summaries, source/caveat notes; export data layer re-opened and verified 201 records, EPSG:2263, class/value consistency.','artifact':'workspace/park_property_coverage_brooklyn_queens_bronx.png; workspace/park_property_coverage_final.gpkg'}]
state['completed_operations']=['Inspected supplied draft image and both GPKGs.','Validated NTA keys, coverage, missing/negative values, geometry validity and source/draft value plus geometry correspondence.','Verified denominator interpretation by comparing supplied share with independent geodesic area quotient.','Designed and exported fixed-break, common-scale choropleth, geospatial output layer and CSV/borough summary; re-opened data output and visually inspected PNG.']
state['unresolved_assumptions']=['Whether mapped park property is publicly accessible, usable, or actual parkland is unverified; supplied semantics explicitly say not independently confirmed accessible park space.','Upstream source and reference date of park-property geometry/attributes are absent.','Denominator is total NTA polygon area, not confirmed land-only area.','Map does not label all 201 NTAs at this scale; exact neighborhood values are in the companion CSV/GPKG.']
state['validation_gates']=['Passed: all 201 NTA units are unique and geometry valid; no missing relevant attributes or out-of-range shares.','Passed: draft map joins 1:1 to source; draft raw area equals supplied park_property_m2 and geometry matches source.','Passed: source fraction corroborated by geodesic area denominator to <0.07% maximum absolute relative difference.','Passed: shared class counts sum to 201; projected map layer re-opened and PNG visually checked for extent/layout/legend.','Conditional limitation: upstream park source/date/accessibility remain undocumented; map is a park-property footprint screen, not park-access evidence.']
state['next_action']='Deliver the draft assessment, final map links, methods, interpretation, and explicit source limitations.'
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
