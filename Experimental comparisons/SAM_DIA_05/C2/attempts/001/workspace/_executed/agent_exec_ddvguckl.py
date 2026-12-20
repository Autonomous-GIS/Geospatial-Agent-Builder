import os,subprocess,json
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run(['python',w+'/analysis.py'],capture_output=True,text=True,timeout=300)
print('exit',r.returncode,'err',r.stderr[:1500]); s=json.load(open(w+'/diagnostic_summary.json'))
for k in ['tract_sum_excess_vs_union_km','tract_sum_excess_vs_union_pct','road_km_in_dissolved_tract_union','exact_duplicate_excess_km_total','relevant_exact_duplicate_geometry_groups','duplicate_extra_features']:print(k,s[k])