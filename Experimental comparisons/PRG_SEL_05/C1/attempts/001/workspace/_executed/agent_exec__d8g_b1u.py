import os,sys,subprocess,pathlib,pandas as pd
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(W/'analysis.py'),'--tracts',str(D/'tracts_wa.gpkg'),'--roads',str(D/'roads_wa.gpkg'),'--output',str(W/'results.csv')],capture_output=True,text=True,timeout=300)
t=subprocess.run([sys.executable,'-m','pytest','-q',str(W/'test_analysis.py')],cwd=W,capture_output=True,text=True,timeout=120)
print('run',r.returncode,r.stdout,r.stderr[:500]); print('test',t.returncode,t.stdout,t.stderr[:500]); df=pd.read_csv(W/'results.csv');print('rows',len(df),'unique',df.GEOID.nunique(),'dist null',df.distance_m.isna().sum(),'ID null',df.LINEARID.isna().sum(),'med',df.distance_m.median(),'minmax',(df.distance_m.min(),df.distance_m.max()))
