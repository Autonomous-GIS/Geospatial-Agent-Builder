import geopandas as gpd,pandas as pd,os,pathlib
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv',dtype=str); h=h[(h.state=='TX')&(h.county=='Travis')&(h.county_fips=='48453')&(h.status=='OPEN')].copy();h[['latitude','longitude']]=h[['latitude','longitude']].astype(float); bbox=(h.longitude.min()-.08,h.latitude.min()-.08,h.longitude.max()+.08,h.latitude.max()+.08); x=gpd.read_file(r/'roads_tx.gpkg',layer='roads',bbox=bbox)
x['_wkb']=x.geometry.to_wkb(); d=x[x.duplicated('_wkb',keep=False)].sort_values('_wkb')
print('duplicate geometries features',len(d),'distinct duplicate keys',d._wkb.nunique())
print(d.groupby('_wkb').size().value_counts().to_dict())
print(d[['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']].head(30).to_string(index=False))
print('same LINEARID duplicates rows',x[x.LINEARID.duplicated(False)][['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid']].head(30).to_string(index=False))
