import pandas as pd, geopandas as gpd, os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(b/'hospitals.csv'); p=pd.read_csv(b/'county_population.csv'); c=gpd.read_file(b/'counties.geojson')
azc=c[c.STATEFP.astype(str).str.zfill(2)=='04']; azp=p[p.state_fips==4]
print('county Arizona',len(azc),azc[['GEOID','NAME','COUNTYFP']].sort_values('NAME').to_string(index=False))
print('population rows AZ',len(azp),'sum',azp.population_2024.sum())
print('hospital status',h.status.value_counts(dropna=False).to_dict(),'state counts top',h.state.value_counts().head(8).to_dict())
print('AZ facility records', (h.state=='AZ').sum(), 'open', ((h.state=='AZ')&(h.status=='OPEN')).sum())
print('id duplicates',h.hospital_id.duplicated().sum(),'coords missing',h[['latitude','longitude']].isna().any(axis=1).sum(),'bed missing',h.beds.isna().sum())
print('AZ status/type',h[h.state=='AZ'].groupby(['status','type'],dropna=False).size().to_string())
