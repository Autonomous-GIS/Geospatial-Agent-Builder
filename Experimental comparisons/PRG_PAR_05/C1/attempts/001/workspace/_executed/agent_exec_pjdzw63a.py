import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: developed-land share by King County tract

**Recommendation:** use `center_developed_share_pct` for comparative tract reporting, with the center rule held constant across tracts and analyses. It assigns each valid 30 m raster cell to a tract only when its center falls inside. Use `all_touched_developed_share_pct` as a boundary-sensitivity alternative, not interchangeably with the primary series. The estimator also writes paired common-support diagnostics; those divide each rule’s developed-cell count by the same center/all-touched-union valid-cell denominator and are not conventional zonal shares.

The delivered analysis processes 495 King County (state FIPS 53, county FIPS 033) tracts from `tracts_wa.gpkg` against `landcover_wa.tif` (EPSG:5070, 30 m). Raster value 0 is declared NoData and excluded by one shared validity rule. Developed classes are assumed to be codes 21–24 (NLCD-style developed classes); input metadata provides no product, vintage, or class legend, so verify this assumption before substantive or temporal comparisons. The result is a valid-cell class frequency, not fractional developed area or an area-weighted footprint estimate.

All-touched includes 114,132 more valid tract-cell assignments across the county (6,754,282 vs 6,640,150). The unweighted tract mean is 82.88% center and 82.99% all-touched. The paired difference (all-touched minus center) has median 0 pp, median absolute difference 0.158 pp, 95th-percentile absolute difference 0.982 pp, and maximum absolute difference 3.333 pp; 24 tracts differ by more than 1 pp. Effects are not always positive because both numerator and denominator change.

For the smallest land-area quartile (124 tracts; median area 0.732 km²), median absolute difference is 0 pp and the 95th percentile is 0.632 pp (maximum 3.333 pp). For the least-compact quartile (compactness = 4π·area/perimeter²; 124 tracts), median absolute difference is 0.317 pp and the 95th percentile 1.047 pp. These are boundary-sensitivity diagnostics, not evidence that either rule is a ground-truth area measure. Tests cover hand-counted square cells, a sliver, NoData exclusion, and categorical class totals (3 passed).
'''
(w/'decision_note.md').write_text(note)
state={
 'objective':'Estimate developed-land share in King County, Washington census tracts; compare center and all-touched raster inclusion rules and recommend a comparative reporting output.',
 'definitions':{
  'population':'495 Census tracts selected from tract layer by STATEFP=53 and COUNTYFP=033.',
  'estimand':'Developed-class valid raster-cell frequency within each tract inclusion mask; not fractional polygon area.',
  'developed_class_codes':[21,22,23,24],
  'validity':'Single shared raster validity rule: exclude declared NoData (0); all other raster codes are valid categorical classes.',
  'center':'Raster cells whose centers lie within tract polygon.',
  'all_touched':'Raster cells touched by tract polygon.',
  'common_support_diagnostic':'Both developed counts divided by union of center/all-touched valid cells for same tract; paired diagnostic, not conventional share.'},
 'inputs':[
  {'path':'AGENT_DATA_DIR/tracts_wa.gpkg','read_only':True,'fields_used':['STATEFP','COUNTYFP','GEOID','NAMELSAD','ALAND'],'source_crs':'EPSG:4326','provenance':'Assigned local input; vintage/source metadata not established.'},
  {'path':'AGENT_DATA_DIR/landcover_wa.tif','read_only':True,'band':1,'crs':'EPSG:5070','resolution_m':[30,30],'nodata':0,'provenance':'Assigned local input; product/vintage/class legend not present in inspected metadata.'}],
 'method':'Reproject selected polygons into raster CRS; crop reads to each geometry bounding window; rasterize same geometry with center and all_touched=True rules; apply shared non-NoData mask; count developed categorical codes and calculate per-rule shares, plus common-support audit.',
 'verified_evidence':{'tract_count':495,'center_valid_cells_total':6640150,'all_touched_valid_cells_total':6754282,'result_rows':495,'missing_share_values':0,'median_abs_difference_pp':0.1578746365240846,'p95_abs_difference_pp':0.9815441996515244,'max_abs_difference_pp':3.333120955336909,'smallest_quartile_n':124,'smallest_quartile_median_area_km2':0.7323215701285324,'smallest_quartile_median_abs_difference_pp':0.0,'smallest_quartile_p95_abs_difference_pp':0.6317637640083392,'least_compact_quartile_n':124,'least_compact_quartile_median_abs_difference_pp':0.3167541207256406,'least_compact_quartile_p95_abs_difference_pp':1.0472880032338626},
 'artifacts':['analysis.py','test_analysis.py','results.csv','decision_note.md'],
 'completed_operations':['Inspected raster/vector metadata, values, and selected geography.','Implemented reusable per-tract estimator.','Generated results.csv for 495 tracts.','Ran test suite: 3 passed.','Summarized inclusion sensitivity and size/compactness subsets.'],
 'assumptions_unresolved':['Developed code interpretation 21-24 is NLCD-style and must be confirmed because source raster legend/vintage are absent.','Cell-count frequency is the requested proxy; true fractional area weighting is not computed.'],
 'validation_gates':{'crs_checked_and_transformed':True,'raster_grid_single_band':True,'nodata_excluded':True,'categorical_codes_not_averaged':True,'shared_validity_rule':True,'two_inclusion_rules':True,'common_support_diagnostic':True,'synthetic_square_sliver_and_class_total_tests':True,'tests_passed':3,'all_495_shares_nonmissing':True},
 'next_action':'Use center_developed_share_pct for comparative reporting; confirm source raster legend/vintage before interpreting the class meaning outside this delivered assumption.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('note words',len(note.split()))
