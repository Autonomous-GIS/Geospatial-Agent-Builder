import os, geopandas as gpd, pandas as pd
base=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(base+'/hospitals.csv'); h=h[(h.state=='TX')&(h.county.str.upper()=='TRAVIS')&(h.status.str.upper()=='OPEN')]
minx,maxx=h.longitude.min(),h.longitude.max(); miny,maxy=h.latitude.min(),h.latitude.max(); bbox=(minx-.08,miny-.08,maxx+.08,maxy+.08)
print('bbox',bbox)
r=gpd.read_file(base+'/roads_tx.gpkg',layer='roads',bbox=bbox,engine='pyogrio')
print('roads nearby',r.shape,'county codes',r.county_geoid.value_counts().head(10).to_dict(), 'geom',r.geom_type.value_counts().to_dict())
print('MTFCC',r.MTFCC.value_counts(dropna=False).to_dict())