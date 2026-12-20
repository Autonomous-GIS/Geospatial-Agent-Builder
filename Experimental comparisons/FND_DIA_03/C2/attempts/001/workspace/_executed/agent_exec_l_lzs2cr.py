from pathlib import Path
import os, pandas as pd, json, math
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
x=pd.read_csv(w/'aggregation_comparison.csv')
print('files',[(f.name,f.stat().st_size) for f in w.iterdir() if f.is_file() and f.name in ['aggregation_comparison.csv','recovery_note.md','skill_task_state.json']])
print(x.to_string(index=False,max_colwidth=110))
st=json.loads((w/'skill_task_state.json').read_text())
print('state artifacts',st['artifacts'])
print('note first/last')
print((w/'recovery_note.md').read_text()[:500]); print('---END---'); print((w/'recovery_note.md').read_text()[-350:])
# Independent recomputation
raw=pd.read_csv(d/'acs_fl.csv',dtype={'state':str,'county':str,'GEOID':str})
md=raw.loc[(raw.state=='12')&(raw.county=='086')].copy()
for k in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 md[k]=pd.to_numeric(md[k],errors='coerce')
y=md.loc[md.median_household_income_usd_est.notna()]
vals={
 'mean':y.median_household_income_usd_est.mean(),
 'median':y.median_household_income_usd_est.median(),
 'popweighted':(y.median_household_income_usd_est*y.total_population_est).sum()/y.total_population_est.sum(),
 'povweighted':(y.median_household_income_usd_est*y.poverty_universe_est).sum()/y.poverty_universe_est.sum(),
 'population':md.total_population_est.sum(), 'povertyden':md.poverty_universe_est.sum(), 'below':md.below_poverty_est.sum(),
 'rate_pct':md.below_poverty_est.sum()/md.poverty_universe_est.sum()*100
}
print('independent',vals)
print('comparisons',x[['alternative','value']].to_dict('records'))