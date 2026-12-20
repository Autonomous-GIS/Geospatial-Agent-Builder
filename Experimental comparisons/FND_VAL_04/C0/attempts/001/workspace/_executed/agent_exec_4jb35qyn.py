# tract overlap diagnostics in lonlat-ish and projection
import geopandas as gpd,os,shapely,numpy as np,pandas as pd
tr=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/tracts_wa.gpkg'); t=tr[tr.GEOID.str.startswith('53033')].to_crs(32610).sort_values('GEOID').reset_index(drop=True); g=t.geometry.to_numpy(); tree=shapely.STRtree(g); pairs=tree.query(g,predicate='intersects'); keep=pairs[0]<pairs[1]; a=pairs[0][keep]; b=pairs[1][keep]; x=shapely.area(shapely.intersection(g[a],g[b])); print('tract candidate pairs',len(a),'positive overlap pairs',np.sum(x>1),'max overlap m2',x.max(),'sum',x.sum())
print('big overlaps',[(t.GEOID.iloc[a[i]],t.GEOID.iloc[b[i]],x[i]) for i in np.argsort(x)[-10:][::-1]])
print('tract geom n coords example')