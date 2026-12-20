import json, os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'
record={
'objective':'Aggregate mapped road length by Washington county, reconcile boundary-aware county totals to an independent regional calculation, and report inventory discrepancies.',
'definitions':{'target':'Length of road linework physically inside each supplied Washington county polygon, in kilometers. County boundary-coincident line portions counted once, assigned to source county_geoid where possible; duplicate source records remain counted.' ,'comparison':'Published/source attribution proxy: sum full length of each road feature by county_geoid; compare against boundary-aware geometric allocation.'},
'method':'Reproject roads and county polygons from EPSG:4326 to EPSG:5070; spatially intersect each line with WA counties; deterministically prevent duplicate counting of boundary-coincident portions; independently intersect all roads with dissolved WA county geometry and reconcile.',
'required_inputs':[{'path':'counties.geojson','observed':'442 county features across 5 state codes; 39 Washington counties; EPSG:4326; no null or invalid county geometries.'},{'path':'roads_wa.gpkg','layer':'roads','observed':'374,761 LineString features; EPSG:4326; Washington extent; fields include LINEARID, state_code, county_geoid.'}],
'verified_evidence':[], 'completed_operations':['Inspected input inventory, schema, CRS, WA county coverage, geometry validity and available Python geospatial libraries.'],
'unresolved_assumptions':['No separate official published table was supplied; county_geoid whole-feature aggregation is treated as the source inventory figure/proxy.','Polygon coverage and boundaries are only as authoritative/current as the supplied input.'],
'validation_gates':['39 WA counties in results','lengths calculated in projected metric CRS','boundary crossing line test','boundary-aligned line counted once','multipart and duplicate-feature test','county allocation reconciles to independent dissolved-region line intersection within tolerance'],
'next_action':'Implement aggregation and tests; inspect computed discrepancies and reconciliation.'}
p.write_text(json.dumps(record,indent=2))
print(p)