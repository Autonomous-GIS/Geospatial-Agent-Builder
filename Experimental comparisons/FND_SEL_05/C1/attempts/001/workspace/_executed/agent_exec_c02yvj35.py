import os,subprocess,sys,hashlib,pandas as pd
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'results.csv')
def sha(): return hashlib.sha256(open(p,'rb').read()).hexdigest()
before=sha(); q=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],cwd=w,capture_output=True,text=True); after=sha()
print('rerun status',q.returncode,'identical',before==after,'stderr',q.stderr[:200]); print(q.stdout[:250])
r=pd.read_csv(p,dtype={'GEOID':str}); print('zero-pop row',r.loc[r.total_population_est==0,['GEOID','open_hospitals_10km','facilities_with_beds_10km','facilities_missing_beds_10km','known_beds_per_10000_10km','capacity_screen_eligible_10km','low_known_bed_rate_bottom_quartile_10km']].to_dict('records'))