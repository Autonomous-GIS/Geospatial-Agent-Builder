import os,pandas as pd,numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'fl_evidence_coverage.csv')
print('coverage 2023 block count',d.block24_sites_2023.gt(0).sum(),'2024',d.block24_sites_2024.gt(0).sum(),'any block',d.monitor_coverage_24hr_block_any.sum(),'monitor all years',d.monitor_coverage_any.sum())
print('population shares overall by block coverage',d.groupby('monitor_coverage_24hr_block_any').agg(n=('county_fips','size'),pop=('population_est','sum'),below=('below_poverty_est','sum'),univ=('poverty_universe_est','sum'),sites23=('block24_sites_2023','sum'),sites24=('block24_sites_2024','sum')).to_string())
print('poverty rates coverage group',d.groupby('monitor_coverage_24hr_block_any').apply(lambda x:x.below_poverty_est.sum()/x.poverty_universe_est.sum()*100,include_groups=False).to_dict())
for y in (2023,2024):
 col=f'block24_site_equal_mean_ug_m3_{y}'; sel=d[d[col].notna()]
 print(y,'n',len(sel),'PM min/max/mean',sel[col].min(),sel[col].max(),sel[col].mean(),'poverty min/max/mean',sel.poverty_rate_pct.min(),sel.poverty_rate_pct.max(),sel.poverty_rate_pct.mean())
 print('low PM',sel.nsmallest(3,col)[['county_name',col,'poverty_rate_pct',f'block24_sites_{y}']].to_dict('records'))
 print('high poverty',sel.nlargest(3,'poverty_rate_pct')[['county_name','poverty_rate_pct',col,f'block24_sites_{y}']].to_dict('records'))
print('CSV types/schema',d.dtypes.to_string())
print('null counts',d.isna().sum()[d.isna().sum()>0].to_dict())
print('records mismatch total',d.filter(like='county_code_mismatch').sum().sum())
print('all county aggregates sum',d[['population_est','poverty_universe_est','below_poverty_est']].sum().to_dict())
