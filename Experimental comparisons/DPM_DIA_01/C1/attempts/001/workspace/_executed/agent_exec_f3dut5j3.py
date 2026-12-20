import geopandas as gpd, os, pandas as pd
from shapely.geometry import Point
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg'); r=gpd.read_file(p)
c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')); kc=c[c.GEOID.eq('53033')].to_crs('EPSG:26910'); km=r[r.county_geoid.eq('53033')].to_crs('EPSG:26910').copy(); poly=kc.geometry.union_all()
km['covers']=km.geometry.apply(poly.covers); km['inter']=km.geometry.apply(poly.intersects); km['dist']=km.geometry.apply(poly.distance)
out=km[~km.inter].copy()
print('noninter county-geoid records by MTFCC',out.MTFCC.value_counts().to_dict(),'RTTYP',out.RTTYP.value_counts(dropna=False).to_dict())
print(out[['LINEARID','FULLNAME','MTFCC','county_geoid','dist']].head(15).to_string(index=False))
print('outside closest coords',out.geometry.iloc[0].coords[0])
# all King polygon intersect candidates from indexed spatial search in transformed CRS
allm=r.to_crs('EPSG:26910')
idx=allm.sindex.query(poly,predicate='intersects')
s=allm.iloc[idx].copy()
print('all intersect feature n',len(s),'county geoid value counts',s.county_geoid.value_counts().head(20).to_dict(),'target geoid',int((s.county_geoid=='53033').sum()))
print('nonking intersect records',len(s[s.county_geoid!='53033']))
print(s[s.county_geoid!='53033'][['LINEARID','county_geoid','MTFCC','FULLNAME']].head(10).to_string(index=False))