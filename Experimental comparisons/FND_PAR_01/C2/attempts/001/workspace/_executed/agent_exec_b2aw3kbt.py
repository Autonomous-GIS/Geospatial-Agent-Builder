import geopandas as gpd,pandas as pd,os,pathlib,json
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv',dtype={'hospital_id':str,'county_fips':str}); h=h[(h.state=='Texas') & (h.county=='Travis') & (h.county_fips=='48453') & (h.status.str.upper()=='OPEN')]
# verify actual state field and sample row; counties consistent? use bounds bbox around hosp coordinates + 0.08 degrees
h['latitude']=pd.to_numeric(h.latitude);h['longitude']=pd.to_numeric(h.longitude)
bbox=(h.longitude.min()-.08,h.latitude.min()-.08,h.longitude.max()+.08,h.latitude.max()+.08)
roads=gpd.read_file(r/'roads_tx.gpkg',layer='roads',bbox=bbox)
print('hosp',len(h),'bbox',bbox,'roads local',len(roads),'bounds',roads.total_bounds,'crs',roads.crs)
print('class MTFCC',roads.MTFCC.value_counts(dropna=False).to_dict())
print('RTTYP',roads.RTTYP.value_counts(dropna=False).to_dict())
print('county ids',roads.county_geoid.value_counts().head(15).to_dict())
print('null/invalid/empty',roads.geometry.isna().sum(),roads.geometry.is_empty.sum(),(~roads.geometry.is_valid).sum())
print('linearid null/dup',roads.LINEARID.isna().sum(),roads.LINEARID.duplicated().sum(), 'exact geom dup',roads.geometry.to_wkb().duplicated().sum())
print('hospital dtype/state distinct',pd.read_csv(r/'hospitals.csv',usecols=['state','county','status']).value_counts().head(10).to_dict())
