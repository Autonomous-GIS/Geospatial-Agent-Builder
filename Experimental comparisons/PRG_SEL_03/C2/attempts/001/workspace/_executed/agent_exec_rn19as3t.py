import os,pathlib,geopandas as gpd, shapely, numpy as np
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c=c[c.GEOID=='42027']; r=gpd.read_file(D/'roads_pa.gpkg',layer='roads',bbox=tuple(c.total_bounds)); a=c.geometry.union_all(); s=r[r.geometry.intersects(a)]; z=shapely.intersection(s.geometry.array,a)
zg=gpd.GeoSeries(z,crs=r.crs).to_crs('EPSG:26918'); ag=c.to_crs('EPSG:26918').geometry.union_all()
outs=[g.difference(ag) for g in zg]
dist=[o.length if o.geom_type in ('LineString','MultiLineString') else 0 for o in outs]
print('projected not covered',sum(not ag.covers(g) for g in zg),'max outside linear m',max(dist),'nonzero outside',sum(x>1e-9 for x in dist),'length outside max',max(dist))
print('native diff total len degrees',sum(g.difference(a).length for g in z))
