import os,subprocess,sys,pandas as pd
W=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,W+'/analysis.py'],capture_output=True,text=True)
print('run:',p.returncode,p.stdout.strip(),'stderr:',p.stderr.strip())
df=pd.read_csv(W+'/results.csv'); note=open(W+'/decision_note.md').read()
print('csv rows/cols/nulls',df.shape,df.isna().sum().sum(),'note words',len(note.split()))
for f in ['results.csv','decision_note.md','analysis.py']:
 print(f,os.path.getsize(W+'/'+f))
print(df[['hospital_id','road_length_500m_km','road_length_1000m_km','concentration_500m_km_per_km2','concentration_1000m_km_per_km2','road_length_rank_500m','road_length_rank_1000m']].to_string(index=False))