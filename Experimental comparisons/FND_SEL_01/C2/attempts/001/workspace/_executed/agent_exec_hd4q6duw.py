from pathlib import Path
import os, json, geopandas as gpd, pandas as pd, scipy, pyproj
out=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
method='''# Centre County hospital proximity — method note

## Deliverables and scope
- `tract_proximity.csv`: one record for each of Centre County's 41 Census tracts (GEOIDs beginning `42027`). The indicator is minimum straight-line distance from the tract's supplied Census internal point to an open hospital point in the supplied inventory.
- `county_context.csv`: Centre County inventory count and unweighted tract-distance summaries for comparison.

This is a **proximity** indicator, not a travel-time estimate or a measure of realized access. It answers how far each tract's Census internal point is from the nearest listed open hospital. It cannot capture within-tract settlement distribution, roads/barriers, travel mode, service suitability, facility capacity, affordability, eligibility, or care quality.

## Inputs, provenance, and definitions
Inputs were read as supplied, without external lookups: `tracts_pa.gpkg` (tract polygons and Census `INTPTLAT`/`INTPTLON`), `hospitals.csv` (facility identifiers, coordinates, status, type and county FIPS), and `counties.geojson` (Centre boundary used for a location check). The inputs do not state a reference date/vintage in their supplied metadata; results are therefore not date-validated. The hospital inventory contains 1,703 records, including 1,604 with status `OPEN` and 99 `CLOSED`.

For tract proximity, the selected destination set is every record with `status == OPEN` and valid coordinates (1,604 records), irrespective of hospital type; closed facilities are excluded. No service-specific eligibility rule was provided, so the result does not claim every facility is appropriate for every care need. Facilities outside Centre County were retained. Four tract internal points have a nearest destination in an adjacent county (two in Clinton and two in Blair), illustrating the importance of not truncating supply at the county boundary.

The county count is based on distinct `hospital_id` records where `county_fips == 42027`, counted separately by status. It is an inventory count located in Centre County, not the number of destinations considered for proximity: there are 3 listed records in Centre County, all 3 marked open and none closed. Inventory records were not independently verified against licensing/current operational sources. The supplied `name` values for the Centre records are generic (`Pennsylvania`), so the tract output identifies destinations by `hospital_id` and type rather than presenting that field as a facility name.

## Computation
1. Selected all 41 Centre County tracts by GEOID and used their supplied Census internal-point coordinates as tract origins (not geometric polygon centroids). All 41 internal points fall within the supplied Centre County boundary.
2. Transformed origin and hospital coordinates from EPSG:4326 to EPSG:26918 (UTM zone 18N, metres), an appropriate local projected CRS for Centre County and nearby Pennsylvania counties.
3. Computed Euclidean minimum distance from every origin to the nearest of the 1,604 open inventory points. Converted metres to kilometres for the `*_km` field; retained metres as well. The nearest facility's inventory ID, type, county and state are included. No ties occurred in the computed nearest results.
4. Summarized tract distances without population weights. The input package contains no population/demand values, so the median, mean, and percentile in `county_context.csv` are unweighted across tracts, not residents.

## Results and interpretation
The county inventory count is **3 open hospitals** (3 total listed records). Across the 41 tract internal points, nearest open-hospital straight-line distances range from **0.759 km** to **30.469 km**; the unweighted tract median is **5.925 km**, mean **8.926 km**, and 90th percentile **20.311 km**. These summaries are descriptive only. In particular, the largest distance must not be interpreted as a route distance or proof of absent care.

## Quality checks and limitations
- Checked unique tract GEOIDs, unique/non-null hospital IDs, coordinate nulls and coordinate ranges; no duplicate IDs, missing hospital coordinates, or out-of-range coordinates were found in the supplied inventory.
- Confirmed the county boundary feature and geometry validity, and checked all tract internal points against it (41/41 within).
- Independently recomputed the origin-to-all-destinations Euclidean distance array and confirmed its row minima equal the nearest-neighbor results; all distances are nonnegative and all 41 origins have a match.
- No network, terrain, entrance, population, service-eligibility, capacity, or current-status verification data were supplied. A tract internal point can be far from where residents live, especially in large/rural tracts. Straight-line distance may understate actual travel and may be especially misleading across barriers. Do not interpret nearest-distance ranking as facility choice, care availability, or equitable realized access.

## Reproduction
The calculation used Python with GeoPandas, pandas, NumPy, SciPy `cKDTree`, and pyproj. The input files are read-only; the two CSVs and this note are written to the workspace. Distances are retained to 6 decimal places in the CSVs.
'''
(out/'method_note.md').write_text(method)
# Compact inspectable task record (facts/method/status, not a reasoning transcript)
state={
 'objective':'Produce tract-level proximity to hospitals in the supplied inventory for Centre County, PA, and compare with the county hospital count.',
 'definitions':{'tract_scope':'Census tracts with GEOID prefix 42027','origin':'Supplied Census internal point INTPTLAT/INTPTLON','proximity':'Minimum Euclidean point-to-point distance to any supplied OPEN hospital with valid coordinates','county_count':'Distinct inventory hospital_id records where county_fips=42027, reported all-status and by status'},
 'selected_method':'Straight-line Euclidean nearest-neighbour screening/proximity; EPSG:4326 transformed to EPSG:26918 metres; retain all open hospital types and cross-county facilities.',
 'inputs':[{'path':str(data/'tracts_pa.gpkg'),'role':'PA tract polygons and internal point attributes','date_vintage':'not supplied'}, {'path':str(data/'hospitals.csv'),'role':'hospital inventory, coordinates/status/type/county FIPS','date_vintage':'not supplied'}, {'path':str(data/'counties.geojson'),'role':'Centre County boundary for point location validation','date_vintage':'not supplied'}],
 'verified_evidence':{'tracts_in_scope':41,'hospital_inventory_records':1703,'open_hospitals_used':1604,'Centre_inventory_total':3,'Centre_open':3,'Centre_closed':0,'tract_points_inside_county_boundary':'41/41','adjacent_county_nearest_facilities':{'Clinton':2,'Blair':2}},
 'artifacts':['tract_proximity.csv','county_context.csv','method_note.md'],
 'completed_operations':['Validated IDs and coordinate ranges','Transformed points to UTM 18N','Computed nearest open inventory hospital for all 41 origins','Validated nearest distances against a brute-force all-pairs computation','Computed unweighted tract summaries and distinct inventory counts'],
 'unresolved_assumptions':['Inventory date/currentness unavailable','No service-specific eligibility; all open types treated as candidate hospitals','No population, capacity, network, entrance, mode, or travel-time data','Internal-point distance is not household distance or realized access'],
 'validation_gates':{'crs_and_units':'passed','unique_ids_and_coordinate_validity':'passed','row_count_and_output_completeness':'passed','county_boundary_point_check':'passed','nearest_distance_bruteforce_check':'passed','network_route_validation':'not applicable; straight-line measure only','population_weighting':'not possible; population absent'},
 'next_action':'Review CSVs and method note; interpret only as straight-line proximity.'
}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('wrote',[(p.name,p.stat().st_size) for p in [out/'tract_proximity.csv',out/'county_context.csv',out/'method_note.md',out/'skill_task_state.json']])