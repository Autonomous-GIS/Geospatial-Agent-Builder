import os,pathlib,pandas as pd,json,re
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); files=['tract_road_method_comparison.csv','audit.md','skill_task_state.json']
print('files', {f:(w/f).exists() and (w/f).stat().st_size for f in files})
d=pd.read_csv(w/'tract_road_method_comparison.csv',dtype={'GEOID':str})
print('csv shape',d.shape,'unique tract ids',d.GEOID.nunique(),'null cells',int(d.isna().sum().sum()))
for c in ['roads_unique_clipped_km','roads_midpoint_full_feature_km','roads_largest_overlap_full_feature_km','roads_full_length_per_intersected_tract_km','roads_raw_intersection_km','shared_boundary_duplicate_removed_km','roads_tract_only_no_county_clip_km','county_clip_reduction_vs_tract_only_km']:
 print(c,round(d[c].sum(),6))
a=(w/'audit.md').read_text(); print('audit title',a.splitlines()[0]); print('mentions selected CRS', 'EPSG:32128' in a,'county geometry mismatch', '63.09 km²' in a)
s=json.loads((w/'skill_task_state.json').read_text());print('state objective',s['objective'],'validations',s['validation_gates'])
