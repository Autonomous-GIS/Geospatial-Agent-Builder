import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True,env=os.environ.copy(),timeout=180)
print(r.stdout); print(r.stderr[:2000]); print('exit',r.returncode)
import pandas as pd
out=pd.read_csv(ws/'tract_results.csv',dtype={'GEOID':str})
print('missing',out[['poverty_rate_est_pct','developed_share_valid_land_pct']].isna().sum().to_dict())
print('extreme poverty rows\n',out.loc[(out.poverty_rate_est_pct.isin([0,100]))|out.poverty_rate_est_pct.isna(), ['GEOID','poverty_universe_est','below_poverty_est','poverty_rate_est_pct','developed_share_valid_land_pct']].to_string(index=False))
print('share exceeds 100',int((out.developed_share_valid_land_pct>100).sum()), 'bounds',out.developed_share_valid_land_pct.min(),out.developed_share_valid_land_pct.max())