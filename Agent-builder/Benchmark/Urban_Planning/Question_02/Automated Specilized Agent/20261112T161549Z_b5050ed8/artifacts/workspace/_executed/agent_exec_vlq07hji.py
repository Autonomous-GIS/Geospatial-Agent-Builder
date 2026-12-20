import os, json, numpy as np, pandas as pd, geopandas as gpd
from pathlib import Path
from scipy.stats import spearmanr, pearsonr
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
p=gpd.read_file(D/'bronx_housing_population_allocated.gpkg')
e=gpd.read_file(D/'bronx_housing_equal_nta_allocated.gpkg')
g=gpd.read_file(D/'nta_bronx.gpkg')
key='nta2020'
print('row/unique',len(p),p[key].nunique(),len(e),e[key].nunique(),len(g),g[key].nunique())
print('key sets equal',set(p[key])==set(e[key])==set(g[key]))
print('rules',p.allocation_rule.value_counts().to_dict(),e.allocation_rule.value_counts().to_dict())
print('missing',p[['estimated_residents','hypothetical_new_units']].isna().sum().to_dict(),e.hypothetical_new_units.isna().sum())
print('totals',p.hypothetical_new_units.sum(),e.hypothetical_new_units.sum(),'population',p.estimated_residents.sum())
df=p[[key,'estimated_residents','hypothetical_new_units','older_adult_share_pct','school_record_count']].merge(e[[key,'hypothetical_new_units']],on=key,suffixes=('_pop','_equal')).merge(g[[key,'ntaname']],on=key,validate='one_to_one')
df['delta_equal_minus_pop']=df.hypothetical_new_units_equal-df.hypothetical_new_units_pop
df['pop_share_pct']=df.estimated_residents/df.estimated_residents.sum()*100
df['unit_share_pop_pct']=df.hypothetical_new_units_pop/12000*100
df['unit_share_equal_pct']=df.hypothetical_new_units_equal/12000*100
df['equal_units_per_1000']=df.hypothetical_new_units_equal/df.estimated_residents*1000
df['pop_units_per_1000']=df.hypothetical_new_units_pop/df.estimated_residents*1000
# metrics
def gini(x):
 x=np.sort(np.array(x,float)); n=len(x)
 return (2*np.sum((np.arange(1,n+1))*x)/(n*np.sum(x)))-(n+1)/n
for nm,x in [('pop',df.hypothetical_new_units_pop),('equal',df.hypothetical_new_units_equal)]:
 print(nm, 'mean',x.mean(),'sd',x.std(ddof=0),'cv',x.std(ddof=0)/x.mean(),'min',x.min(),'max',x.max(),'gini',gini(x),'top10 share',x.nlargest(10).sum()/x.sum()*100,'quantiles',x.quantile([0,.1,.25,.5,.75,.9,1]).round(3).to_dict())
print('same all equal approx',np.allclose(df.hypothetical_new_units_equal,240))
print('spearman',spearmanr(df.hypothetical_new_units_pop,df.hypothetical_new_units_equal))
print('pearson',pearsonr(df.hypothetical_new_units_pop,df.hypothetical_new_units_equal))
print('corr population and pop alloc',pearsonr(df.estimated_residents,df.hypothetical_new_units_pop))
print('sum abs shift',df.delta_equal_minus_pop.abs().sum(),'half shift',df.delta_equal_minus_pop.abs().sum()/2,'max abs',df.delta_equal_minus_pop.abs().max())
print('diffs positive count',sum(df.delta_equal_minus_pop>0),'negative',sum(df.delta_equal_minus_pop<0),'zero',sum(df.delta_equal_minus_pop==0))
print('largest equal gains')
print(df.nlargest(12,'delta_equal_minus_pop')[[key,'ntaname','estimated_residents','hypothetical_new_units_pop','hypothetical_new_units_equal','delta_equal_minus_pop','equal_units_per_1000','pop_share_pct']].round(2).to_string(index=False))
print('largest equal reductions')
print(df.nsmallest(12,'delta_equal_minus_pop')[[key,'ntaname','estimated_residents','hypothetical_new_units_pop','hypothetical_new_units_equal','delta_equal_minus_pop','equal_units_per_1000','pop_share_pct']].round(2).to_string(index=False))
print('population and equal per capita rate quantile',df.equal_units_per_1000.quantile([0,.25,.5,.75,1]).to_dict())
print('nearest ratio equal/pop', (df.hypothetical_new_units_equal/df.hypothetical_new_units_pop).describe(percentiles=[.1,.25,.5,.75,.9]).to_dict())
# Store table to workspace and state update
out=df[[key,'ntaname','estimated_residents','hypothetical_new_units_pop','hypothetical_new_units_equal','delta_equal_minus_pop','pop_share_pct','unit_share_pop_pct','unit_share_equal_pct','equal_units_per_1000']].sort_values('delta_equal_minus_pop')
out.to_csv(W/'bronx_allocation_comparison.csv',index=False)
state=json.loads((W/'skill_task_state.json').read_text())
state['verified_evidence'] += [{'observation':'Supplied CSV: both scenarios total 12,000 units; population-proportional rule uses area-weighted 2024 ACS estimated population; equal rule gives same allocation to each of 50 2020 Bronx NTAs. CSV labels both as illustrative policy scenarios, not forecast, zoning or parcel capacity.', 'source':'bronx_housing_allocation_scenarios.csv'}, {'observation':f'All three geopackages have 50 unique NTA2020 records and matching key sets; allocation layers are EPSG:4326 and both total {p.hypothetical_new_units.sum():.0f} and {e.hypothetical_new_units.sum():.0f}; equal scenario values are all 240; no missing population/allocation values.', 'source':'supplied GeoPackages'}]
state['completed_operations'] += ['Inspected scenario metadata, GeoPackage fields, CRS and NTA geography.', 'Joined scenarios one-to-one to NTA labels and computed allocation differences, per-capita rates, distribution/concentration measures, and largest neighborhood shifts.', 'Saved neighborhood-level comparison table.']
state['unresolved_assumptions'] += ['The files provide estimated residents and neighborhood allocation only; no parcel/building feasibility, housing need, infrastructure capacity, land-use constraints or exact allocation-date tract methodology beyond CSV description.']
state['validation_gates'] += ['Totals agree at 12,000 each; 50/50 unique IDs, equal scenario 240 each; conservation and join checks passed.']
state['next_action']='Synthesize sensitivity and geographic implications, carefully framing as allocation arithmetic rather than forecast or feasibility finding.'
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('saved table',W/'bronx_allocation_comparison.csv')