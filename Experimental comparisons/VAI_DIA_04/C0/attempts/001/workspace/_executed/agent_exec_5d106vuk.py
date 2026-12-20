import geopandas as gpd, os, pandas as pd
root=os.environ['AGENT_DATA_DIR']; p=os.path.join(root,'roads_pa.gpkg'); r=gpd.read_file(p,where="county_geoid = '42027'"); c=gpd.read_file(os.path.join(root,'counties.geojson')); poly=c[c.GEOID=='42027'].to_crs(26918).geometry.iloc[0]; rp=r.to_crs(26918); ix=rp.geometry.intersection(poly)
out=rp.loc[ix.length==0].copy(); out['distkm']=out.distance(poly)/1000
print(out[['LINEARID','FULLNAME','RTTYP','MTFCC','distkm']].sort_values('distkm',ascending=False).head(10).to_string(index=False))
print(out.distkm.describe())
# types of other-county rows that intersect clipped polygon
near=gpd.read_file(p,bbox=tuple(c[c.GEOID=='42027'].total_bounds)); oth=near[near.county_geoid!='42027'].to_crs(26918); il=oth.geometry.intersection(poly); print('other intersect rows',sum(il.length>0),'line km',il.length.sum()/1000)
print(oth.loc[il.length>0,['county_geoid','LINEARID','FULLNAME','RTTYP','MTFCC']].assign(km=il[il.length>0]/1000).head(20).to_string(index=False))