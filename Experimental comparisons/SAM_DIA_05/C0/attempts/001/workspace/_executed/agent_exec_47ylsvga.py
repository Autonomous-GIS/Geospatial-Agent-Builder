import geopandas as gpd, pandas as pd, numpy as np, os, shapely, time
p=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(p,'tracts_az.gpkg')); t=t[(t.STATEFP=='04')&(t.COUNTYFP=='013')].copy().reset_index(drop=True)
r=gpd.read_file(os.path.join(p,'roads_az.gpkg'),where="county_geoid = '04013'").reset_index(drop=True)
tm=t.to_crs(26912); rm=r.to_crs(26912)
j=gpd.sjoin(rm[['geometry','MTFCC','RTTYP']],tm[['GEOID','geometry']],how='inner',predicate='intersects')
# exact clip per intersection pair
roadgeoms=rm.geometry.to_numpy(); tractgeom=tm.geometry.to_numpy(); ri=j.index.to_numpy(); ti=j.index_right.to_numpy()
clips=shapely.intersection(roadgeoms[ri],tractgeom[ti]); clen=shapely.length(clips); full=shapely.length(roadgeoms[ri])
agg=pd.DataFrame({'ti':ti,'clip_m':clen,'full_m':full,'pair':1})
s=agg.groupby('ti').agg(road_km=('clip_m',lambda x:x.sum()/1000), intersect_full_km=('full_m',lambda x:x.sum()/1000), road_segments=('pair','sum'), clipped_nonzero=('clip_m',lambda x:(x>1e-6).sum()))
x=t[['GEOID','NAME','NAMELSAD','ALAND','AWATER']].copy().reset_index(drop=True).join(s)
x['area_km2']=x.ALAND/1e6;x['density']=x.road_km/x.area_km2;x['fullseg_density']=x.intersect_full_km/x.area_km2
x['area_geom_km2']=tm.geometry.area/1e6
x['geom_area_density']=x.road_km/x.area_geom_km2
x['inflation']=x.intersect_full_km/x.road_km
x=x.fillna({'road_km':0,'intersect_full_km':0,'road_segments':0,'clipped_nonzero':0})
print(x.nlargest(20,'density')[['GEOID','NAME','area_km2','road_km','density','fullseg_density','inflation','road_segments','area_geom_km2']].to_string(index=False))
print('\nrank differences tops fullsegment');print(x.nlargest(10,'fullseg_density')[['GEOID','NAME','area_km2','road_km','density','fullseg_density','inflation']].to_string(index=False))
print('\nsummary',x[['area_km2','road_km','density','fullseg_density','inflation']].describe(percentiles=[.5,.9,.95,.99]).to_string())
print('nonzero inflation >1.1', (x.inflation>1.1).sum(),'max',x.inflation.max())
