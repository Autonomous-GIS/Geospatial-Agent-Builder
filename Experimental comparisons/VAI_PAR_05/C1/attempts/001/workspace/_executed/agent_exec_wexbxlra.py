from pathlib import Path
import os, pandas as pd, json, ast
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
script=(w/'analysis.py').read_text(); ast.parse(script)
h=pd.read_csv(d/'hospitals.csv'); pop=pd.read_csv(d/'county_population.csv'); r=pd.read_csv(w/'results.csv')
fl=h[h.state.eq('FL')].copy(); fl['county_fips']=fl.county_fips.astype(int)
print('datasets', h.shape, pop.shape, fl.shape, 'Florida population rows/sum',len(pop[pop.state_fips.eq(12)]),pop[pop.state_fips.eq(12)].population_2024.sum())
print('Florida status',fl.status.value_counts().to_dict(),'unknown beds',fl.beds.isna().sum(),'known open beds',fl.loc[fl.status.eq('OPEN'),'beds'].sum(),'all known beds',fl.beds.sum())
print('facility/pop FIPS mismatch',len(set(fl.county_fips)-set(pop.loc[pop.state_fips.eq(12),'GEOID'])))
print('rows/scenarios',len(r),r.scenario.nunique(),r.groupby('scenario').GEOID.nunique().to_dict())
for s,g in r.groupby('scenario'):
 print(s, 'beds',g.recorded_beds.sum(), 'rate',g.recorded_beds.sum()/g.population_2024.sum()*1000, 'eligible',g.eligible_facilities.sum(),'known',g.facilities_with_recorded_beds.sum(),'unknown',g.unknown_bed_facilities.sum())
base=r[r.scenario.eq('open_all_types_unknown_excluded')].set_index('GEOID').sort_index()
for s,g in r.groupby('scenario'):
 q=g.set_index('GEOID').sort_index()
 print('sensitivity',s,'rankcorr',base.rate_per_1000.corr(q.rate_per_1000,method='spearman'),'rank changes',int((base.rank_high_to_low!=q.rank_high_to_low).sum()))
print('note words',len((w/'decision_note.md').read_text().split()),'artifacts exist',[(n,(w/n).exists(),(w/n).stat().st_size if (w/n).exists() else None) for n in ['results.csv','decision_note.md','analysis.py']])
