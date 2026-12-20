import os,subprocess,pandas as pd
W=os.environ['AGENT_WORKSPACE']; p=subprocess.run(['python',os.path.join(W,'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,p.stdout,p.stderr)
df=pd.read_csv(os.path.join(W,'results.csv')); print(df.shape,df.columns.tolist());print(df.head(8).to_string(index=False));print('ID/dist unique');print(df[df.hospital_id.notna()][['hospital_id','hospital_name','hospital_type','distance_m']].drop_duplicates().to_string(index=False)); print('tract totals',df.groupby('GEOID').size().value_counts().sort_index().to_dict())