import geopandas as gpd, pandas as pd, numpy as np, os
p=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(p,'tracts_az.gpkg')); r=gpd.read_file(os.path.join(p,'roads_az.gpkg'))
t=t[(t.STATEFP=='04')&(t.COUNTYFP=='005')].copy()
r=r[r.county_geoid=='04005'].copy()
crs='EPSG:26912'
t=t.to_crs(crs); r=r.to_crs(crs)
print('versions',gpd.__version__,'tract area projected range km2', (t.geometry.area/1e6).min(),(t.geometry.area/1e6).max())
# spatial join candidate pairs and exact intersections
pairs=gpd.sjoin(r[['LINEARID','geometry']],t[['GEOID','geometry']],how='inner',predicate='intersects')
print('pairs',len(pairs),'roads with matches',pairs.index.nunique(),'out of',len(r),'tracts matched',pairs.GEOID.nunique())
# Intersection per pair, length
geom_t=t.set_index('GEOID').geometry
intr=[]
for rid, row in pairs.iterrows():
    inter=row.geometry.intersection(geom_t.loc[row.GEOID])
    if not inter.is_empty:
        intr.append((row.GEOID, inter.length))
vals=pd.DataFrame(intr,columns=['GEOID','m'])
s=vals.groupby('GEOID').m.sum().div(1000)
out=t[['GEOID','NAME','ALAND','AWATER']].copy().set_index('GEOID')
out['road_km']=s
out['road_km']=out.road_km.fillna(0)
out['land_km2']=out.ALAND/1e6
out['km_per_km2']=out.road_km/out.land_km2
out['geom_land_km2']=t.set_index('GEOID').geometry.area/1e6
print('unmatched mapped road features',len(r)-pairs.index.nunique())
print('all county raw line km',r.geometry.length.sum()/1000,'intersected km sum by tracts',out.road_km.sum())
print(out.sort_values('km_per_km2',ascending=False)[['NAME','road_km','land_km2','km_per_km2']].to_string())
print('Road km quantiles',out.road_km.quantile([0,.2,.4,.6,.8,1]).to_dict())
print('density quantiles',out.km_per_km2.quantile([0,.2,.4,.6,.8,1]).to_dict())
print('sum features clipped',len(intr),'pairs intersect zero',len(pairs)-len(intr))