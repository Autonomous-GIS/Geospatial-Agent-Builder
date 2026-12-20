import os, pandas as pd, json, numpy as np, hashlib
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(w/'income_ranking.csv',dtype={'GEOID':str})
s=pd.read_csv(d/'acs_fl.csv',dtype={'GEOID':str,'state':str,'county':str})
mi=s[(s.state=='12')&(s.county=='086')].copy(); mi['median_household_income_usd_est']=pd.to_numeric(mi['median_household_income_usd_est'],errors='coerce')
valid=r['rank'].notna()
checks={
'csv rows 707':len(r)==707,
'input Miami rows 707':len(mi)==707,
'GEOID exact set':set(r.GEOID)==set(mi.GEOID),
'GEOID unique':r.GEOID.is_unique,
'income exactly source match':r[['GEOID','median_household_income_usd_est']].merge(mi[['GEOID','median_household_income_usd_est']],on='GEOID',suffixes=('_out','_in'),validate='one_to_one').eval('median_household_income_usd_est_out == median_household_income_usd_est_in').all(),
'690 ranked':valid.sum()==690,
'17 unranked missing':(~valid).sum()==17,
'descending values':r.loc[valid,'median_household_income_usd_est'].is_monotonic_decreasing,
'competition rank verified':np.array_equal(r.loc[valid,'rank'].astype(int).values,r.loc[valid,'median_household_income_usd_est'].rank(method='min',ascending=False).astype(int).values),
'no estimate MOE columns':not any('moe' in c.lower() or 'margin' in c.lower() for c in s.columns),
'audit exists':(w/'ranking_audit.md').exists(),
'state exists':(w/'skill_task_state.json').exists()
}
print(checks)
print('CSV columns',r.columns.tolist())
print('top 6',r.loc[valid,['rank','GEOID','median_household_income_usd_est']].head(6).to_dict('records'))
print('last ranked',r.loc[valid,['rank','GEOID','median_household_income_usd_est']].tail(3).to_dict('records'))
print('unranked count by population',r.loc[~valid,'total_population_est'].value_counts(dropna=False).to_dict())
print('audit statements')
print((w/'ranking_audit.md').read_text()[:5000])
print('state paths/artifacts',json.loads((w/'skill_task_state.json').read_text())['artifacts'])
