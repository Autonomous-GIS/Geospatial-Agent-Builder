import os,json,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); state=json.loads((w/'skill_task_state.json').read_text())
d=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); diag=json.loads((w/'diagnostics.json').read_text())
state.update({
 'verified_evidence':{
  'tract_count':1009,'road_features_intersecting_county_bbox':156303,'road_features_tagged_04013_in_bbox':124908,
  'crs_source':'EPSG:4326','analysis_crs':'EPSG:26912','n_invalid_tract_geometries':0,
  'median_density_km_per_km2':13.372971426460607,'iqr_upper_fence_km_per_km2':23.038098840084817,
  'raw_upper_fence_tract_count':17,'maximum_tract':'04013420213','maximum_density_km_per_km2':37.49515514643547,
  'maximum_area_km2':float(d.iloc[0].area_km2),'maximum_road_length_km':float(d.iloc[0].road_length_m/1000),
  'maximum_boundary_share_pct':float(d.iloc[0].boundary_share_pct),'maximum_exact_duplicate_reduction_pct':float(d.iloc[0].exact_duplicate_reduction_pct),
  'maximum_density_unique_half_boundary_km_per_km2':float(d.iloc[0].density_unique_half_boundary_km_per_km2),
  'summed_boundary_coincident_share_pct':diag['boundary_share_total_pct'],
  'exact_duplicate_feature_extras':diag['n_duplicate_geom_features'],
  'maximum_tract_area_vs_Census_ALAND_pct':float(d.loc[d.GEOID=='04013420213','area_vs_aland_pct'].iloc[0]),
  'output_rows_unique_GEOID':int(d.GEOID.nunique()),'decision_note_words':len((w/'decision_note.md').read_text().split())
 },
 'artifacts':['results.csv','decision_note.md','analysis.py','diagnostics.json','skill_task_state.json'],
 'completed_operations':['Projected tract polygons and mapped road linework to EPSG:26912.','Clipped mapped line features to each tract; computed centerline length, polygon-area density, ALAND sensitivity, boundary-overlap sensitivity, exact-duplicate-geometry sensitivity, and noncounty-tagged intersection diagnostics.','Reconciled tract areas to Census ALAND; checked geometry validity, upper-tail tract numerator and denominator, robust outliers, and sensitivity outputs.','Generated reproducible analysis.py, sorted tract results.csv, and decision_note.md.'],
 'unresolved_assumptions':['Input dataset vintage and road inclusion criteria are not specified.','Half allocation of exactly boundary-coincident linework is a sensitivity rule, not a uniquely correct attribution.','Exact-coincident geometry groups may represent semantically distinct mapped features; deduplication is sensitivity only.','Centerline density does not measure access, network connectivity, traffic, or speed.'],
 'validation_gates':['Passed: projected metric measurements; unique GEOID and 1,009 result rows; projected areas compared to ALAND; all tract geometries valid.','Passed: extreme numerator/denominator checked and robust upper tail flagged.','Passed: boundary overlap and exact geometry duplicate sensitivities quantified, not silently removed.','Passed: analysis.py rerun completed successfully and regenerated result artifacts.'],
 'next_action':'Deliver requested artifacts; no further analysis required.'
})
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('note_words',state['verified_evidence']['decision_note_words'])
print('csv',len(d),d.density_rank.is_monotonic_increasing,d.GEOID.iloc[0],d.GEOID.iloc[-1])
for n in ['results.csv','decision_note.md','analysis.py']:
 print(n,(w/n).stat().st_size)
