import os,subprocess,sys,pandas as pd
W=os.environ['AGENT_WORKSPACE']
p=subprocess.run([sys.executable,W+'/analysis.py'],capture_output=True,text=True)
print(p.returncode,p.stdout,p.stderr)
df=pd.read_csv(W+'/results.csv')
print('rows',len(df),'columns',len(df.columns),'nulls',int(df.isna().sum().sum()),'checks',df[['hospital_id','road_length_rank_500m','road_length_rank_1000m','concentration_rank_500m','concentration_rank_1000m']].to_dict('records'))