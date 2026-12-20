import os,subprocess,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
df=pd.read_csv(w/'results.csv')
print('shape',df.shape,'duplicate fips',df.county_fips.duplicated().sum(),'missing rates',df[['all_recorded_known_beds_per_1000','open_recorded_known_beds_per_1000']].isna().sum().to_dict())