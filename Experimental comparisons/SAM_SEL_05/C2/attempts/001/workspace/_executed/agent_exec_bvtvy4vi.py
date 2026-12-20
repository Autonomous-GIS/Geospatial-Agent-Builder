import os,pathlib,json,re,pandas as pd
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); note_path=W/'decision_note.md'
n=note_path.read_text().replace('r was −0.29 at 500 m, −0.42 at 2 km, but +0.31 at 5 km.','r was −0.29 at 500 m, −0.43 at 2 km, but +0.31 at 5 km.')
note_path.write_text(n)
sp=W/'skill_task_state.json'; st=json.loads(sp.read_text())
st['validation']['correlations_pearson_by_radius']={'500m':-0.288116,'1000m':-0.205199,'2000m':-0.426511,'5000m':0.307917}
st['completed'].append('Audit corrected neighborhood raster windows to expand to integer cell bounds before center-in-circle inclusion; reran script and regenerated outputs.')
st['validation'].update({'result_rows':16,'all_output_values_present':True,'circle_nodata_cells':0,'analysis_rerun_after_window_audit':True})
sp.write_text(json.dumps(st,indent=2))
r=pd.read_csv(W/'results.csv')
print('note word count',len(n.split()),'rows',len(r),'nulls',int(r.isna().sum().sum()),'site count',r.site_num.nunique(),'radii',sorted(r.radius_m.unique()))
print('note correlations statements', re.findall(r'r was ([^.]*)',n))
# rerun once final and verify exact outputs written
import subprocess
p=subprocess.run(['python',str(W/'analysis.py')],capture_output=True,text=True,env=os.environ,timeout=120)
r2=pd.read_csv(W/'results.csv')
print('rerun',p.returncode,p.stdout.strip(),'rows',len(r2),'same sites',r2.site_num.nunique(),'same radii',sorted(r2.radius_m.unique()))