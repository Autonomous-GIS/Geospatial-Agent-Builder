import os,json
W=os.environ['AGENT_WORKSPACE']
note='''# Decision note: King vs Pierce County

## Finding
The contrast is **directionally consistent only when road provision means mapped road length per land area**. Clipped mapped centerlines total 24,183 km in King and 11,667 km in Pierce; land-area density is 4.41 versus 2.70 km/km². Tract internal-point distance to the nearest recorded OPEN hospital is also lower in King: population-weighted tract mean 4.22 km versus 6.58 km in Pierce (unweighted medians 3.21 and 5.14 km). Estimated population within 10 km is 94.9% versus 81.9%. But the per-capita road indicator reverses the county ranking: 10.33 versus 12.40 road km per 1,000 residents (2024 county population). Thus the answer depends on the road denominator; these parallel descriptive measures do not show that roads cause hospital proximity.

## Local variation hidden by county summaries
Neither county mean describes all its tracts. In King, tract-origin distances range to 37.6 km (tract 53033032800); in Pierce they reach 33.5 km (53053073200). Three tracts in each county exceed 25 km, even though more than 98% of each county's estimated population is within 25 km. The county indicator also hides cross-border options: 22 tract points (8 King, 14 Pierce) have their nearest recorded hospital in another county (mostly Snohomish for King and King for Pierce). County hospital counts (29 and 11) are inventory counts, not service capacity.

## Method and limits
All mapped road centerlines were deduplicated by exact repeated LINEARID geometry and clipped to county polygons; density uses Census land area. Facility proximity is WGS84 straight-line geodesic distance from Census tract internal points to the nearest recorded OPEN location, allowing cross-county candidates. It is not routed distance or travel time, and tract population weights the tract summaries—not facility location within tracts. The hospital file contains records for only AZ, FL, PA, TX and WA, so missing nearby sites elsewhere (including Oregon/Canada) may change nearest-site results; facility types, capacity, services, closures/vintage, barriers and network conditions are not evaluated. Road/tract source vintages are not supplied; tract ACS population sums (2.287m King; 0.930m Pierce) differ from the separate 2024 county counts used for per-capita rates. Interpret as a screening comparison, not an access or causal assessment.
'''
open(W+'/decision_note.md','w').write(note)
print('wordcount',len(note.split()))
# Task state compact factual provenance and validation record
state={
 'objective':'Compare King and Pierce County mapped road provision with tract-level proximity to recorded OPEN hospitals; identify ecological masking and limits.',
 'definitions':{'road_stock':'All mapped road-centerline geometries, exact duplicate LINEARID copies removed, clipped to target county polygons; road density divided by Census land area.', 'service_proxy':'WGS84 ellipsoidal straight-line distance from Census tract INTPT point to nearest recorded OPEN hospital point across county boundaries; not network access.', 'population_weighting':'ACS supplied tract total_population_est estimates weight tract distance summaries; supplied 2024 county population is denominator for road km per 1,000.'},
 'method':'GeoPandas EPSG:32610 county clip and length; scipy unit-sphere nearest neighbor then pyproj Geod distance; pandas tract and county summaries.',
 'inputs':{'directory':'AGENT_DATA_DIR','files':['roads_wa.gpkg','counties.geojson','tracts_wa.gpkg','hospitals.csv','acs_wa.csv','county_population.csv'],'input vintages':'Road, tract and hospital vintages not stated in available files; county population file explicitly population_2024.'},
 'evidence_artifacts':['analysis.py','results.csv','analysis_qc.json','decision_note.md'],
 'completed':['Inspected schemas and geographic coverage','Deduplicated identical road LINEARIDs and clipped to target counties','Computed land-area road densities and county-population per-capita rates','Computed tract-level geodesic distance to nearest recorded OPEN hospital and county/population-weighted distributions','Checked county tract/hospital coverage, nearest-state coverage, cross-county nearest facilities, and output row counts'],
 'key_results':{'King road_km_per_km2':4.413612,'Pierce road_km_per_km2':2.698270,'King tract_population_weighted_distance_km':4.220018,'Pierce tract_population_weighted_distance_km':6.581690,'King road_km_per_1000_2024_pop':10.333882,'Pierce road_km_per_1000_2024_pop':12.396629},
 'unresolved_assumptions':['Recorded hospital inventory may omit nearby facilities outside its five represented states.','Tract internal points are not population-weighted origins; straigh-line distances do not model road routing or travel time.','Input vintage/service capacity and within-tract population distribution are unavailable.'],
 'validation':{'tracts':{'King':495,'Pierce':193},'open_valid_hospital_points':1604,'hospital_states':['AZ','FL','PA','TX','WA'],'all nearest target facilities returned WA records':True,'target county hospital point-in-polygon counts verified':{'King':29,'Pierce':11},'result_rows':690,'road duplicate geometry checked identical':True,'shared_boundary_overlap_road_km':0.0},
 'next_action':'Deliver CSV, <=400-word decision note and executable analysis script; interpret association as screening only.'}
open(W+'/skill_task_state.json','w').write(json.dumps(state,indent=2))
print('created',os.listdir(W))