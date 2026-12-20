import os,pandas as pd,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); c=pd.read_csv(w/'county_service_accounts.csv'); r=pd.read_csv(w/'statewide_reconciliation.csv')
for k in (10,20):
 col=f'beds_per_1000_{k}km'; c[f'rank{k}']=c[col].rank(method='min',ascending=False).astype(int)
print('changed beds counties',c.loc[c.beds_change_20km_vs_10km.ne(0),'county_name'].tolist())
print('ranks')
print(c[['county_name','rank10','rank20','beds_per_1000_10km','beds_per_1000_20km']].sort_values('rank10').to_string(index=False))
print('same rate nonzero?', c.beds_per_1000_20km.corr(c.beds_per_1000_10km))
print('file list source states',pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv').state.value_counts().to_dict())
print('r rows relevant')
print(r[['distance_km','metric','value']].to_string(index=False))