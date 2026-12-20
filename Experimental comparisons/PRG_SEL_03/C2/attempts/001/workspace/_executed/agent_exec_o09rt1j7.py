import os,pathlib,geopandas as gpd,shapely,numpy as np
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); cc=gpd.read_file(D/'counties.geojson'); cc=cc[cc.GEOID=='42027']; r=gpd.read_file(D/'roads_pa.gpkg',layer='roads',bbox=tuple(cc.total_bounds)); a=cc.geometry.union_all(); s=r[r.geometry.intersects(a)]; geoms=shapely.intersection(s.geometry.array,a); bad=[i for i,g in enumerate(geoms) if not a.covers(g)]
print('bad',len(bad))
for i in bad[:5]:
 g=geoms[i]; print('idx',s.index[i],s.iloc[i].LINEARID,g.geom_type,'dist',a.distance(g),'length deg',g.length,'bounds',g.bounds,'valid',g.is_valid, 'diff area?',g.difference(a).length)
