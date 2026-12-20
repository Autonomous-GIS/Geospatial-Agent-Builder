import os,pandas as pd,numpy as np,json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);W=Path(os.environ['AGENT_WORKSPACE'])
r=pd.read_csv(W/'income_ranking.csv',dtype={'GEOID':str});s=pd.read_csv(D/'acs_fl.csv',dtype={'GEOID':str,'state':str,'county':str})
m=s[(s.state=='12')&(s.county=='086')].copy();m['median_household_income_usd_est']=pd.to_numeric(m.median_household_income_usd_est,errors='coerce')
x=r[['GEOID','median_household_income_usd_est']].merge(m[['GEOID','median_household_income_usd_est']],on='GEOID',suffixes=('_out','_in'),validate='one_to_one')
a=x.median_household_income_usd_est_out;b=x.median_household_income_usd_est_in
print('mismatch finite',((a.notna()&b.notna())&(a!=b)).sum(),'null flags differ',(a.isna()!=b.isna()).sum())
print('csv rank status mismatch',r['rank_status'].value_counts().to_dict())
print('hashes output',[(f.name,f.stat().st_size) for f in [W/'income_ranking.csv',W/'ranking_audit.md',W/'skill_task_state.json']])
print('missing rows subset all',r.loc[r.rank.isna(),['GEOID','median_household_income_usd_est','exclusion_reason']].head(3).to_dict('records'))
