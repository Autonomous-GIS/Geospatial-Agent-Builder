import os,sys,subprocess,pandas as pd,json,pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);D=os.environ['AGENT_DATA_DIR']
p=subprocess.run([sys.executable,str(W/'analysis.py'),'--tracts',os.path.join(D,'tracts_wa.gpkg'),'--roads',os.path.join(D,'roads_wa.gpkg'),'--output',str(W/'results.csv')],capture_output=True,text=True,timeout=300)
print('run',p.returncode,p.stdout,p.stderr[:500])
t=subprocess.run([sys.executable,'-m','pytest','-q',str(W/'test_analysis.py')],cwd=W,capture_output=True,text=True,timeout=120)
print('test',t.returncode,t.stdout,t.stderr[:500])
df=pd.read_csv(W/'results.csv');print('shape',df.shape,'columns',df.columns.tolist(),'unique',df.GEOID.nunique(),'nulls',df.isna().sum().to_dict());print(df[['distance_m','distance_km','nearest_tie_count']].describe().to_dict())
