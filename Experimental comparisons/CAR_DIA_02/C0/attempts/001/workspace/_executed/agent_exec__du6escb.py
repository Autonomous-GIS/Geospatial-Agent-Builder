import os, geopandas as gpd, pyogrio, pandas as pd, numpy as np
from pathlib import Path
from shapely.geometry import Polygon
R=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(exist_ok=True)
t=pyogrio.read_dataframe(R/'tracts_az.gpkg',where="COUNTYFP = '005'")
r=pyogrio.read_dataframe(R/'roads_az.gpkg',where="county_geoid = '04005'",columns=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid'])
t=t.to_crs(26912); r=r.to_crs(26912)
# Spatially match candidate road lines to tract polygons, then clip lengths within each tract.
pairs=gpd.sjoin(r[['geometry']],t[['GEOID','geometry']],how='inner',predicate='intersects')
print('pairs',len(pairs),'roads',len(r),'candidate unique',pairs.index.nunique())
# calculate line overlap (each tract receives its in-tract portion)
tract_by_idx=t.geometry
vals=[]
for ridx, row in pairs.iterrows():
    inter=row.geometry.intersection(tract_by_idx.loc[row['index_right']])
    vals.append((row['index_right'], inter.length))
agg=pd.DataFrame(vals,columns=['idx','length_m']).groupby('idx').length_m.sum()
t['road_km']=agg.reindex(t.index).fillna(0)/1000
t['land_km2']=t.ALAND/1e6
t['road_km_per_land_km2']=t.road_km/t.land_km2
t['road_km_per_100_land_km2']=t.road_km_per_land_km2*100
print('road km total',t.road_km.sum(),'tract km2',t.land_km2.sum())
print(t[['GEOID','NAME','road_km','land_km2','road_km_per_100_land_km2']].sort_values('road_km_per_100_land_km2',ascending=False).to_string(index=False))
