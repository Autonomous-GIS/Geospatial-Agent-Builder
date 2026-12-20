import geopandas as gpd, numpy as np, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(root/'roads_pa.gpkg',layer='roads'); c=gpd.read_file(root/'counties.geojson'); poly=c.loc[c.GEOID=='42027'].geometry.iloc[0]
idx=r.sindex.query(poly,predicate='intersects')
rp=r.iloc[idx].to_crs(26918); p=c.loc[c.GEOID=='42027'].to_crs(26918).geometry.iloc[0]
cl=rp.geometry.intersection(p).length
z=cl.index[cl==0]
print('zero IDs',r.loc[z,['LINEARID','county_geoid','FULLNAME']].to_dict('records'))
for j in z:
 g=r.geometry.loc[j]
 print('source touches boundary?',g.touches(poly),'intersection length native degrees',g.intersection(poly).length,'relate',g.relate(poly))