import geopandas as gpd, pandas as pd, numpy as np, pathlib, os, time
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
tr=gpd.read_file(root/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'")
r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'")
r=r[r.MTFCC.str.startswith('S1') & r.MTFCC.ne('S1820')].copy()
# remove extraneous columns to lower overlay load
trp=tr[['GEOID','ALAND','NAME','geometry']].to_crs('EPSG:26912')
rp=r[['LINEARID','MTFCC','geometry']].to_crs('EPSG:26912')
print('n features included',len(rp),'codes',rp.MTFCC.value_counts().sort_index().to_dict(),'input line km',round(rp.length.sum()/1000,3))
t0=time.time()
clip=gpd.overlay(rp,trp[['GEOID','geometry']],how='intersection',keep_geom_type=True)
print('overlay time',round(time.time()-t0,1),'rows',len(clip),'types',clip.geom_type.value_counts().to_dict())
clip['length_km']=clip.length/1000
agg=clip.groupby('GEOID').agg(road_km=('length_km','sum'),segment_parts=('LINEARID','size'),unique_lines=('LINEARID','nunique')).reset_index()
out=tr.merge(agg,on='GEOID',how='left',validate='one_to_one')
out[['road_km','segment_parts','unique_lines']]=out[['road_km','segment_parts','unique_lines']].fillna(0)
out['land_km2']=out.ALAND/1e6
out['road_km_per_land_km2']=out.road_km/out.land_km2
print('covered sum km',out.road_km.sum(),'vs input',rp.length.sum()/1000,'difference',out.road_km.sum()-rp.length.sum()/1000)
print(out[['GEOID','NAME','land_km2','road_km','road_km_per_land_km2','unique_lines']].sort_values('road_km_per_land_km2',ascending=False).to_string(index=False))
print('summary density',out.road_km_per_land_km2.describe(percentiles=[.25,.5,.75]).to_dict())
print('summary total',out.road_km.describe(percentiles=[.25,.5,.75]).to_dict())
