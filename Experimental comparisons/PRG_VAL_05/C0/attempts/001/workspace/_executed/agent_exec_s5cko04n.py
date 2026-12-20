import os, geopandas as gpd, numpy as np, shapely,pandas as pd
from pyproj import Geod
D=os.environ['AGENT_DATA_DIR'];r=gpd.read_file(os.path.join(D,'roads_wa.gpkg')); c=gpd.read_file(os.path.join(D,'counties.geojson')); c=c[c.STATEFP=='53'].reset_index(drop=True)
g=np.array(r.geometry.array,dtype=object); p=np.array(c.geometry.array,dtype=object); pairs=shapely.STRtree(p).query(g,predicate='intersects'); ix=shapely.intersection(g[pairs[0]],p[pairs[1]]); geod=Geod(ellps='WGS84'); lens=np.fromiter((geod.geometry_length(x) for x in ix),dtype=float,count=len(ix)); positive=lens>1e-5
cnt=np.bincount(pairs[0][positive],minlength=len(r)); print('roads with >1 county positive pieces',sum(cnt>1)); print('roads with 1+',sum(cnt>0));print('pieces outside assigned county km',lens[positive & (c.GEOID.to_numpy()[pairs[1]] != r.county_geoid.to_numpy()[pairs[0]])].sum()/1000)
out=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'))
print('low/high differences:');print(out.nsmallest(3,'difference_km')[['county_name','reported_length_km','independent_reconciled_km','difference_km','difference_pct']].to_string(index=False));print(out.nlargest(3,'difference_km')[['county_name','reported_length_km','independent_reconciled_km','difference_km','difference_pct']].to_string(index=False))
print('WKB duplicate rows',pd.Series([shapely.to_wkb(x,hex=True) for x in g]).duplicated().sum())
