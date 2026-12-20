import pandas as pd, geopandas as gpd, os, numpy as np
r=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(os.path.join(r,'hospitals.csv'))
sub=d[(d.state=='AZ') & (d.county_fips==4019) & (d.status=='OPEN')].copy()
print('n',len(sub),'status values',d.status.value_counts(dropna=False).to_dict())
print(sub[['hospital_id','name','county','latitude','longitude','beds','type']].sort_values('name').to_string(index=False))
print('bed stats',sub.beds.describe().to_dict(),'null',sub.beds.isna().sum(),'zeros',(sub.beds==0).sum(),'neg',(sub.beds<0).sum(),'nonfinite',(~np.isfinite(sub.beds)).sum())
print('duplicate id',sub.hospital_id.duplicated().sum(), 'coords missing',sub[['latitude','longitude']].isna().any(axis=1).sum())
g=gpd.read_file(os.path.join(r,'counties.geojson'))
print(g[g.GEOID=='04019'][['GEOID','NAME','geometry']].to_string(index=False))