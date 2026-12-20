import os,geopandas as gpd
from shapely import normalize
D=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(D,'tracts_wa.gpkg'),layer='tracts'); k=t[(t.STATEFP=='53')&(t.COUNTYFP=='033')]; b=k.total_bounds
r=gpd.read_file(os.path.join(D,'roads_wa.gpkg'),layer='roads',bbox=(b[0]-.06,b[1]-.06,b[2]+.06,b[3]+.06),columns=['LINEARID','geometry'])
print('features',len(r),'invalid',int((~r.geometry.is_valid).sum()),'empty',int(r.geometry.is_empty.sum()))
print('exact geom dup',int(r.geometry.to_wkb().duplicated().sum()),'linearid dups',int(r.LINEARID.duplicated().sum()))
