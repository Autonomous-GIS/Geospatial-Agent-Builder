import os,subprocess,json,time
w=os.environ['AGENT_WORKSPACE']; st=time.time(); r=subprocess.run(['python',w+'/analysis.py'],capture_output=True,text=True,timeout=600)
print('exit',r.returncode,'elapsed',round(time.time()-st,1),'stderr',r.stderr[:1500]);
s=json.load(open(w+'/diagnostic_summary.json')); print('proj',s['projection_sensitivity']); print('tracts',s['tract_count'],'max',s['clipped_density']['max'],'boundary excess',s['tract_sum_excess_vs_union_km'],s['tract_sum_excess_vs_union_pct']); print('wordcount',len(open(w+'/decision_note.md').read().split()))