import pandas as pd, geopandas as gpd, os
from shapely.geometry import Point
base=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(os.path.join(base,'facilities_brooklyn.csv'),low_memory=False); g=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg'))
polys=list(g.geometry); codes=list(g.nta2020)
out=[]
for i,r in d.iterrows():
 p=Point(r.longitude,r.latitude)
 if r.longitude!=0 and not any(poly.covers(p) for poly in polys): out.append(i)
print('outside valid count',len(out))
print(d.loc[out,['uid','facname','address','city','boro','zipcode','latitude','longitude','nta2010','nta2020','facgroup','datasource']].to_string(index=False,max_rows=60))
print('\nnonBrooklyn code rows')
print(d[d.nta2020.isin(['MN0101','MN0191','MN0303','QN1003'])][['facname','address','city','boro','zipcode','latitude','longitude','nta2020','datasource']].to_string(index=False))
print('\nnta null valid coord',d[d.nta2020.isna() & (d.longitude!=0)][['facname','address','latitude','longitude','datasource']].to_string(index=False))
