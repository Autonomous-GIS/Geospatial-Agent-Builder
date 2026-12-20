import geopandas as gpd,pandas as pd,os,pathlib
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv',dtype={'hospital_id':str,'county_fips':str}); h=h[(h.state=='TX')&(h.county=='Travis')&(h.county_fips=='48453')&(h.status=='OPEN')].copy();h['latitude']=pd.to_numeric(h.latitude);h['longitude']=pd.to_numeric(h.longitude)
bbox=(h.longitude.min()-.08,h.latitude.min()-.08,h.longitude.max()+.08,h.latitude.max()+.08)
roads=gpd.read_file(r/'roads_tx.gpkg',layer='roads',bbox=bbox)
print('hosp',len(h),'bbox',bbox,'roads local',len(roads),'bounds',roads.total_bounds,'crs',roads.crs)
for col in ['MTFCC','RTTYP','county_geoid']:
 print(col,roads[col].value_counts(dropna=False).head(20).to_dict())
print('geom issues',roads.geometry.isna().sum(),roads.geometry.is_empty.sum(),(~roads.geometry.is_valid).sum())
print('LINEARID null/dup',roads.LINEARID.isna().sum(),roads.LINEARID.duplicated().sum(),'geom exact dup',roads.geometry.to_wkb().duplicated().sum())
