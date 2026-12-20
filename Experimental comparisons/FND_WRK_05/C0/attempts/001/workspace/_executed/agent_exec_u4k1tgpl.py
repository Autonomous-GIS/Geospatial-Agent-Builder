import os,pandas as pd
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); r=pd.read_csv(D+'/county_population.csv')
print(h.state.value_counts().head(10)); print(h.status.value_counts(dropna=False)); print(h[h.county.isin(['Maricopa','Pinal','Pima'])].groupby(['county','status'],dropna=False).size())
print(h[h.county.isin(['Maricopa','Pinal','Pima'])].groupby(['county','type'],dropna=False).size().to_string())
print(h[h.county.isin(['Maricopa','Pinal','Pima'])].groupby(['county','status']).beds.agg(['count','sum','mean']).to_string())
print(r[r.county_name.str.contains('Maricopa|Pinal|Pima')].to_string(index=False))
import fiona
with fiona.open(D+'/roads_az.gpkg') as x:
 from collections import Counter
 cnt=Counter(f['properties']['county_geoid'] for f in x if f['properties']['county_geoid'] in ['04013','04021','04019'])
 print(cnt)
