import os, pathlib, subprocess, pandas as pd, geopandas as gpd, json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr[:500])
o=pd.read_csv(w/'observations.csv',dtype={'county_source_geoid':str,'county_spatial_geoid':str,'county_for_comparison':str}); s=gpd.read_file(w/'sites.gpkg')
print('readback',len(o),len(s),o.comparison_usable.sum(),o.comparison_record_status.value_counts().to_dict(),s.crs)
assert len(o)==40693 and len(s)==50 and o.observation_id.is_unique and s.site_id.is_unique
assert o.comparison_usable.sum()==21110 and o.loc[o.comparison_usable].groupby(['site_id','poc','date_local']).size().max()==1
assert (s.county_assignment_status=='source_spatial_match').all() and (s.coordinate_status=='stable_within_2024').all()
state=json.loads((w/'skill_task_state.json').read_text()); state['selected_method'] += ' Records at sites with coordinate variation are also retained but excluded from county comparisons.'; state['completed_operations'].append('Added conservative exclusion for coordinate-conflict sites in reusable build script; reran outputs and readback validation.'); state['validation_gates']['coordinate_conflicts_excluded_by_rebuild_script']='passed; no conflicts in observed source'; state['verified_evidence']['alternate_and_excluded_rows']=o.comparison_record_status.value_counts().to_dict(); (w/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len((w/'decision_note.md').read_text().split()),'task-state updated')
