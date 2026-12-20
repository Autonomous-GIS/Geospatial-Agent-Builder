import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('result = tracts[["GEOID", "NAME", "ALAND", "AWATER"]].copy()', 'result = tracts[["GEOID", "NAMELSAD", "ALAND", "AWATER"]].copy()').replace('"NAME": "tract_name", "ALAND": "land_area_m2",', '"NAMELSAD": "tract_name", "ALAND": "land_area_m2",')
open(p,'w').write(s)
import subprocess, pandas as pd
r=subprocess.run(['python',p],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr[:500]); d=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'tract_results.csv')); print(d[['GEOID','tract_name']].head(2).to_string(index=False))