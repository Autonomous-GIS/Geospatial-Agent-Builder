import os, geopandas as gpd, pandas as pd
D=os.environ['AGENT_DATA_DIR']; targets={'04013':'Maricopa','04021':'Pinal','04019':'Pima'}
cp=gpd.read_file(D+'/counties.geojson'); cp=cp[cp.GEOID.astype(str).str.zfill(5).isin(targets)].copy(); cp['county_geoid']=cp.GEOID.astype(str).str.zfill(5); cp['county']=cp.county_geoid.map(targets)
# load roads subset via geopandas then select
roads=gpd.read_file(D+'/roads_az.gpkg',where="county_geoid IN ('04013','04021','04019')")
print(roads.shape,roads.county_geoid.value_counts().to_dict())
# project to UTM 12N
cp=cp.to_crs('EPSG:26912'); roads=roads.to_crs('EPSG:26912')
for _,c in cp.iterrows():
 rr=roads[roads.county_geoid==c.county_geoid]
 # lengths before clipping and clipped length (overlay intersection)
 cl=rr.geometry.intersection(c.geometry)
 print(c['county'], 'area km2',c.geometry.area/1e6,'road length km',rr.length.sum()/1000,'intersect length',cl.length.sum()/1000,'features',len(rr),'outside', (rr.length.sum()-cl.length.sum())/1000)
