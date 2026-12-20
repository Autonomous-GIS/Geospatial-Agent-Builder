import geopandas as gpd,pandas as pd, numpy as np, os, pathlib, shapely
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c=c[c.STATEFP=='53'].to_crs(5070).reset_index(drop=True)
r=gpd.read_file(D/'roads_wa.gpkg',where="state_code = 'WA'",engine='fiona').to_crs(5070)
print('versions',gpd.__version__,shapely.__version__)
print('county valid',c.geometry.is_valid.all(),'county duplicate geoid',c.GEOID.duplicated().sum())
# county pair overlapping areas
sidx=c.sindex; overlaps=[]
for i,row in c.iterrows():
 for j in sidx.intersection(row.geometry.bounds):
  if j>i:
   inter=row.geometry.intersection(c.geometry.iloc[j])
   if inter.area>1: overlaps.append((row.GEOID,c.GEOID.iloc[j],inter.area))
print('overlaps >1sqm',len(overlaps),overlaps[:3])
# clip each county and compare total
parts=[]
for i,row in c.iterrows():
 ids=list(r.sindex.intersection(row.geometry.bounds)); cand=r.iloc[ids]
 ints=cand.geometry.intersection(row.geometry)
 lens=gpd.GeoSeries(ints,crs=5070).length
 parts.append(float(lens.sum()))
union=c.geometry.union_all()
tot=float(r.geometry.intersection(union).length.sum())
print('summed county km',sum(parts)/1000,'roads in county union km',tot/1000,'difference m',sum(parts)-tot)
print('county sums range',min(parts)/1000,max(parts)/1000)
