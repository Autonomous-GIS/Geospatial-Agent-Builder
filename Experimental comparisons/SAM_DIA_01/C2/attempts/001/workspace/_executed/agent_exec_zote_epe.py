import geopandas as gpd,pathlib,os,pandas as pd
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); crs='EPSG:26918'
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads');r=r[r.county_geoid=='42027'].reset_index(drop=True).to_crs(crs); c=gpd.read_file(root/'counties.geojson');c=c[c.GEOID.astype(str)=='42027'].to_crs(crs).geometry.iloc[0]
r['g']=r.geometry.map(lambda x:x.intersection(c)); q=r[r.g.map(lambda g:not g.is_empty & (g.length>1e-8))]
print('types',q.g.geom_type.value_counts().to_dict(),'features',len(q),'multipart count',sum(q.g.geom_type=='MultiLineString'),'max parts',max((len(g.geoms) if g.geom_type=='MultiLineString' else 1 for g in q.g)))
# test interpolate on geom
for g in q.g.iloc[:3]:
 try: print(g.geom_type,g.interpolate(0.5,normalized=True).geom_type)
 except Exception as e:print(type(e).__name__,e)
