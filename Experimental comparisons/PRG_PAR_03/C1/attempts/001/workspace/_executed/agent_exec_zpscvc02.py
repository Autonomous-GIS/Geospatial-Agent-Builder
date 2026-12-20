import pandas as pd, geopandas as gpd, json, os
root=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(os.path.join(root,'hospitals.csv'))
print('rows',len(d),'status values',d.status.value_counts(dropna=False).to_dict())
print('TX Travis rows',len(d[(d.state=='TX')&(d.county.str.upper()=='TRAVIS')]), 'open',len(d[(d.state=='TX')&(d.county.str.upper()=='TRAVIS')&(d.status.str.upper()=='OPEN')]))
sub=d[(d.state=='TX')&(d.county.str.upper()=='TRAVIS')&(d.status.str.upper()=='OPEN')]
print(sub[['hospital_id','name','latitude','longitude','status','county_fips']].to_string(index=False))
print('fips values',d[(d.state=='TX')&(d.county.str.upper()=='TRAVIS')].county_fips.unique())
import geopandas, shapely
print('gpd',geopandas.__version__,'shapely',shapely.__version__)