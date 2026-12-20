import pandas as pd, geopandas as gpd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(D/'hospitals.csv'); h['cf']=h.county_fips.astype(str).str.zfill(5)
t=h[(h.state=='AZ')&(h.status=='OPEN')&h.cf.isin(['04013','04021','04019'])]
print('beds negative',int((t.beds<0).sum()),'zero',int((t.beds==0).sum()),'noninteger',int(((t.beds.dropna()%1)!=0).sum()),'missing',int(t.beds.isna().sum()),'IDs duplicate',int(t.hospital_id.duplicated().sum()))
print('types/status uniques',t.type.value_counts(dropna=False).to_dict())
c=gpd.read_file(D/'counties.geojson'); c['GEOID']=c.GEOID.astype(str).str.zfill(5); c=c[c.GEOID.isin(['04013','04021','04019'])]
print('poly valid',c.geometry.is_valid.all(),'empty',c.geometry.is_empty.sum())