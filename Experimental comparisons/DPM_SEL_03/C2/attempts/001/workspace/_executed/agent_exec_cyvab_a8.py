import geopandas as gpd, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(root/'roads_pa.gpkg'); c=gpd.read_file(root/'counties.geojson'); poly=c.loc[c.GEOID=='42027'].geometry.iloc[0]
ix0=set(r.index[r.geometry.intersects(poly)])
rp=r.to_crs(26918); pp=c.loc[c.GEOID=='42027'].to_crs(26918).geometry.iloc[0]
ix1=set(rp.index[rp.geometry.intersects(pp)])
print('counts',len(ix0),len(ix1),'source only',ix0-ix1,'project only',ix1-ix0)
for j in sorted(ix0^ix1):
 g=r.geometry.loc[j]; gp=rp.geometry.loc[j]
 print(j, r.loc[j,['LINEARID','FULLNAME','county_geoid']].to_dict(), 'source intersects',g.intersects(poly),'touches',g.touches(poly),'source int len deg',g.intersection(poly).length,'project int len',gp.intersection(pp).length,'project touches',gp.touches(pp))
 print('bounds src',g.bounds,'project',gp.bounds)
