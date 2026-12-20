import os, pandas as pd, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
a=pd.read_csv(ws/'tract_road_accounts.csv'); r=pd.read_csv(ws/'length_reconciliation.csv')
county=24194.639039722395
account_sum=float(a.road_length_km.sum()); raw_sum=float(a.raw_tract_intersection_km.sum())
for name,val,delta in [('Tract intersections — raw, double-counting shared borders',raw_sum,raw_sum-county),('Tract accounts — exclusive boundary allocation',account_sum,account_sum-county)]:
 i=r.index[r.estimate==name][0]; r.loc[i,'length_km']=val; r.loc[i,'delta_from_county_spatial_km']=delta; r.loc[i,'delta_pct']=delta/county*100
r.to_csv(ws/'length_reconciliation.csv',index=False,float_format='%.9f')
p=ws/'validation.md'; text=p.read_text()
text=text.replace('Sum of CSV `road_length_km` equals **24,120.420616454 km**; it matches direct road length in the tract union to numerical tolerance.',f'Sum of CSV `road_length_km` is **{account_sum:,.9f} km** (the direct tract-union calculation before per-row CSV rounding is **24,120.420616454 km**; the difference is {abs(account_sum-24120.42061645384):.2g} km). It matches direct road length in the tract union to numerical tolerance.')
p.write_text(text)
print({'csv_tract_sum':account_sum,'raw_tract_sum':raw_sum,'updated_rows':r[r.estimate.str.startswith('Tract')][['estimate','length_km','delta_from_county_spatial_km']].to_dict('records')})