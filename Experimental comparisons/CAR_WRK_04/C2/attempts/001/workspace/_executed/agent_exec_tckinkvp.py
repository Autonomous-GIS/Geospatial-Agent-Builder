import os, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
state={
 'objective':'Map Centre County, Pennsylvania census-tract poverty rates alongside 5 km Euclidean neighborhoods of recorded OPEN hospitals, accounting for facilities outside the county.',
 'definitions':{'poverty_rate':'100 * ACS below_poverty_est / poverty_universe_est; denominator zero or missing => undefined','hospital_neighborhood':'planar 5,000 m buffer around valid-coordinate records with status exactly OPEN','tract_neighborhood_coverage':'area of tract intersecting union of relevant hospital buffers / projected tract area; overlapping buffers not double-counted','spatial_scope':'Centre County (county FIPS 42027), Pennsylvania; statewide tract geometries and nationwide hospital records screened spatially'},
 'selected_method':'County-only quantile choropleth for poverty with a distinct hatched overlay for union of 5 km hospital buffers; neutral surrounding tracts for context. Report tract-level covered area share and number of individual buffers intersecting each tract in CSV. Use EPSG:26918 metric operations.',
 'inputs':[{'path':'tracts_pa.gpkg','source':'AGENT_DATA_DIR','metadata':'PA tract polygons; supplied CRS EPSG:4326; vintage not encoded'}, {'path':'acs_pa.csv','source':'AGENT_DATA_DIR','metadata':'tract estimates and poverty universe; source/date not encoded'}, {'path':'hospitals.csv','source':'AGENT_DATA_DIR','metadata':'facility points/status; date/source completeness not established'}],
 'verified_evidence':{'tracts_total':3446,'centre_county_tracts':41,'matched_acs_records':41,'hospital_records':1703,'open_records':1604,'open_facilities_with_5km_neighborhood_intersecting_centre_county':3,'nearest_outside_county_open_hospital_boundary_distance_m':7011.05,'poverty_zero_denominator_tracts':1},
 'artifacts':{},'completed_operations':['Inspected schemas, coordinate systems, counts, and local package versions.','Validated unique tract join and identified a zero poverty denominator.','Measured hospital-to-county distances in EPSG:26918; no outside-county 5 km buffer reaches the county.'],
 'unresolved_assumptions':['ACS estimate vintage and hospital inventory date/source completeness are not supplied.','Straight-line 5 km buffers are geometric proximity neighborhoods, not road travel time or proof of service availability.','Area coverage is polygon overlap, not tract population coverage; tract aggregation does not identify individuals.'],
 'validation_gates':['one-to-one join and feature counts','geometry/CRS validity','zero denominators remain missing','class assignments and overlay coverage calculations checked','rendered map visually inspected','CSV and deliverables exist'],
 'next_action':'Generate analysis.py, map.png, map_data.csv, and a <=400-word decision note; execute the script and inspect the saved map.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(w)
