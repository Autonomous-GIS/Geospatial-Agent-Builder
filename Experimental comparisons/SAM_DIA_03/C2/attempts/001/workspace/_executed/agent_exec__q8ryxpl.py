import os, pandas as pd, geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(p/'hospitals.csv')
print('rows',len(h),'status',h.status.value_counts(dropna=False).to_dict())
print('state records',h.state.value_counts().head(7).to_dict())
pa=h[(h.state=='PA') & (h.status=='OPEN')].copy()
print('PA open',len(pa),'counties',pa.county_fips.nunique(),'types',pa.type.value_counts(dropna=False).to_dict())
print('county fips 42027',len(pa[pa.county_fips==42027]))
print(pa[pa.county_fips==42027][['hospital_id','name','county','county_fips','latitude','longitude','type','beds']].to_string(index=False))
tract=gpd.read_file(p/'tracts_pa.gpkg')
c=gpd.read_file(p/'counties.geojson')
print('Centre county candidate',c[(c.STATEFP=='42') & (c.NAME.str.lower()=='centre')][['GEOID','NAME']].to_string(index=False))
print('tract geoids 42027',len(tract[tract.GEOID.str.startswith('42027')]))
