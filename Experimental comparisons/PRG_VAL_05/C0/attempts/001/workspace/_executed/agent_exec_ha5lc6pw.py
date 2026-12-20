import geopandas as gpd, os, numpy as np, shapely, pandas as pd
from pyproj import Geod
D=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(os.path.join(D,'roads_wa.gpkg')); c=gpd.read_file(os.path.join(D,'counties.geojson')); c=c[c.STATEFP=='53'].reset_index(drop=True)
geoms=np.array(r.geometry.array); polys=np.array(c.geometry.array)
tree=shapely.STRtree(polys)
pairs=tree.query(geoms,predicate='intersects')
print('candidate pairs',pairs.shape)
rg=geoms[pairs[0]]; pg=polys[pairs[1]]
ix=shapely.intersection(rg,pg)
# geometry lengths geodesic via vector? pyproj Geod.geometry_length individual
geod=Geod(ellps='WGS84')
lens=np.array([geod.geometry_length(g) for g in ix])
print('nonzero',np.count_nonzero(lens),'sum km',lens.sum()/1000,'multi?',pd.Series([g.geom_type for g in ix]).value_counts().to_dict())
# aggregate distinct county and assigned
ind=pd.DataFrame({'county':c.GEOID.to_numpy()[pairs[1]],'m':lens}).groupby('county').m.sum()
orig=np.array([geod.geometry_length(g) for g in geoms])
rep=pd.DataFrame({'county':r.county_geoid,'m':orig}).groupby('county').m.sum()
diff=(ind-rep).fillna(0)
print('all lengths km',orig.sum()/1000, ind.sum()/1000,'delta m',ind.sum()-orig.sum(),'max county diff m',diff.abs().max())
print(pd.DataFrame({'indkm':ind/1000,'reportkm':rep/1000,'delta_m':diff}).assign(name=c.set_index('GEOID').NAME).sort_values('delta_m',key=abs).tail(10).to_string())
