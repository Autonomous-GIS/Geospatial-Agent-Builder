import os,pandas as pd,geopandas as gpd
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR'])
t=gpd.read_file(b/'tracts_tx.gpkg')
print(t.columns.tolist(),len(t),t.crs)
for col in t.columns:
 if col!='geometry': print(col, t[col].dtype, t[col].head(2).tolist())
h=pd.read_csv(b/'hospitals.csv')
print('hospitals rows',len(h),'states',h.state.nunique(),'TX',int(h.state.eq('TX').sum()),'statuses',h.status.value_counts(dropna=False).to_dict())
ht=h[(h.state=='TX')&(h.county_fips==48453)]
print('Travis hospitals count',len(ht),'open',sum(ht.status=='OPEN'));print(ht[['hospital_id','name','county_fips','latitude','longitude','status','type']].head(10).to_string(index=False))
a=pd.read_csv(b/'acs_tx.csv',dtype={'GEOID':str})
x=a[a.GEOID.str.startswith('48453')]
print('target n',len(x),'sums pop',x.total_population_est.sum(),'poverty universe',x.poverty_universe_est.sum(),'below',x.below_poverty_est.sum())
print('target rows invalid poverty', ((x.below_poverty_est>x.poverty_universe_est)|(x.poverty_universe_est<0)).sum(),'missing',x[['total_population_est','poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
print('tract selected geoid range',t.iloc[:2].drop(columns='geometry').to_dict('records'))
