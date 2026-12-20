import os,json,hashlib,platform
from pathlib import Path
import pandas as pd, geopandas as gpd
r=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
inputs={}
for name in ['hospitals.csv','county_population.csv','counties.geojson']:
 p=r/name; inputs[name]={'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
state={
 'objective':'Create one row and one county polygon for each Texas county, combining source-recorded hospital inventory/service attributes with 2024 county population estimates.',
 'definitions':{
  'target_population':'Texas county populations from county_population.csv where state_name=Texas and state_fips=48; population unit is persons, source field population_2024.',
  'service_population':'Rows in hospitals.csv where state=TX; each unique hospital_id is treated as one recorded facility record, including all supplied facility types/statuses. County assignment uses source county_fips, not a recalculated spatial assignment.',
  'time_and_geography':'Population vintage is 2024. Hospital inventory reference date is not supplied in the inputs. County boundaries are GeoJSON features filtered to STATEFP=48; coordinates use CRS84 / WGS 84 (EPSG:4326).',
  'measure':'Descriptive county inventory counts of all/open/closed facility records, facility type counts, recorded bed totals, bed-reporting counts, open trauma/helipad indicators, and recorded open beds per 10,000 population. Not an access, utilization, staffing adequacy, or health outcome measure.',
  'aggregation_rules':'Counts include all source rows, with no facility deduplication other than checking hospital_id uniqueness. beds_reported_all_hospitals sums known beds across open and closed records; beds_reported_open_hospitals sums known beds for status OPEN. For a county with no corresponding facility rows, these totals are 0; when facility records exist but all relevant bed values are missing, the total is null. Staff total is null if facilities exist but staff values are all missing. Category values are normalized by trim+uppercase only.'
 },
 'inputs':inputs,
 'selected_method':'Stable-key aggregation by 5-character county FIPS. Read local inputs, filter Texas, group hospital rows on source county_fips, validate 1:1 population/boundary GEOID keys, and left-join aggregate statistics to all Texas county geometries and population records. No routing, geocoding, point-in-polygon operation, or areal interpolation is needed for this county-level descriptive inventory question.',
 'operations_completed':[
  'Profiled input schemas, nulls, category values, state coverage and key uniqueness.',
  'Confirmed 254 Texas county population records and 254 Texas county polygons; FIPS key sets agree.',
  'Confirmed 798 Texas hospital records, unique hospital_id, all county_fips match Texas county population keys, status labels OPEN/CLOSED.',
  'Created build_services.py and ran it against the read-only inputs.',
  'Built 254 county rows; checked aggregate counts reconcile to 798 source rows, including 739 open and 59 closed records; total population reconciles to 31,290,831.',
  'Checked one row per GEOID in CSV and GPKG, all output geometries are county MultiPolygons, GPKG CRS EPSG:4326, and output GPKG attributes match CSV values.',
  'Re-ran builder and verified CSV values are deterministic.'
 ],
 'verified_evidence':{
  'source_profile':{'Texas_hospital_rows':798,'unique_hospital_ids':798,'open':739,'closed':59,'beds_missing_hospital_records':27,'staff_nonmissing_hospital_records':0,'trauma_missing_hospital_records':500,'hospital_county_keys':191,'hospital_counties_unmatched_to_population':0,'population_rows_Texas':254,'boundary_rows_Texas':254,'population_total_2024':31290831},
  'output_summary':{'county_rows':254,'counties_with_at_least_one_hospital_record':191,'counties_with_no_hospital_record':63,'recorded_beds_all_status_sum_known':91310,'recorded_open_beds_sum_known':87559,'counties_with_all_hospital_bed_values_missing':2,'open_trauma_level_known_records':298},
  'artifacts':{'csv':'tx_county_services.csv','gpkg':'tx_county_services.gpkg','gpkg_layer':'tx_county_services','builder':'build_services.py'},
  'environment':{'python':platform.python_version(),'pandas':pd.__version__,'geopandas':gpd.__version__}
 },
 'unresolved_assumptions_and_limits':[
  'Hospital inventory reference date/benchmark is absent; cannot claim that it is current or temporally aligned to 2024 population.',
  'Source field/record definitions do not establish actual operating availability, eligibility, capacity, or whether every listed record represents a comparable hospital service. All supplied types (including long-term care, military, and other specialized classes) are retained rather than silently excluded.',
  'Staff is missing for all 798 Texas hospital records, so staff_reporting_hospital_count is 0 and staff_reported_total is null wherever facilities are recorded; no staffing capacity is inferred.',
  'Beds are missing on 27 source records; county bed totals are sums of reported values and can understate actual capacity. Bed-per-population is descriptive and does not capture demand, catchments, neighboring counties, travel barriers, affordability, appointments, or utilization.',
  'Trauma level is missing for many records; trauma and helipad fields are descriptive source labels only. Facility coordinates were not used or validated because the stable source county FIPS was the chosen geographic support.',
  'The provided population/boundary files contain 442 multistate county entries; this build filters to Texas only. No independent external validation or fresh source updates were possible/offline.'
 ],
 'validation_gates':{
  'key_uniqueness_and_join_cardinality':'PASS: 254 unique Texas population GEOIDs, 254 unique boundary GEOIDs, output 254 distinct GEOIDs; all keys match.',
  'source_and_aggregate_reconciliation':'PASS: hospital count 798=739 open+59 closed; sum population preserved at 31,290,831.',
  'geometry_and_crs':'PASS: Texas polygons valid/nonempty on build, output 254 county MultiPolygons, EPSG:4326.',
  'csv_gpkg_attribute_consistency':'PASS: all output columns/values agree after normalizing missing-value representations.',
  'reproducibility':'PASS: repeated build yielded identical CSV values.',
  'temporal_and_service_semantics':'CONDITIONAL: date and detailed service availability/capacity semantics not available; interpret as a source-recorded inventory only.'
 },
 'next_action':'Deliver the three requested files; retain the caveats above when interpreting or reusing the inventory.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print(w/'skill_task_state.json', (w/'skill_task_state.json').stat().st_size)