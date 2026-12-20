import geopandas as gpd, pandas as pd, numpy as np, os, time
p=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(p,'tracts_az.gpkg')); t=t[(t.STATEFP=='04')&(t.COUNTYFP=='013')].copy()
r=gpd.read_file(os.path.join(p,'roads_az.gpkg'),where="county_geoid = '04013'")
print('features',len(t),len(r),'bounds',r.total_bounds)
tm=t.to_crs(26912); rm=r.to_crs(26912)
print('tract areas discrepancy', ((tm.geometry.area-t.ALAND).abs()/t.ALAND).describe(percentiles=[.5,.9,.99]))
print('road length km',rm.length.sum()/1000,'types', rm.MTFCC.value_counts().to_dict())
st=time.time(); j=gpd.sjoin(rm[['geometry','MTFCC','RTTYP']], tm[['GEOID','geometry']], how='inner', predicate='intersects'); print('join',len(j),time.time()-st,j.index.nunique())
