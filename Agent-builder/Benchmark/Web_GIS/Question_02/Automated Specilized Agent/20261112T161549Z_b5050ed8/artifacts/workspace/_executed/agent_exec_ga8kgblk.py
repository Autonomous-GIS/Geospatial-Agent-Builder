import geopandas as gpd, os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR'])
p=gpd.read_file(b/'park_property_footprints_nyc.gpkg'); p=p[p.borough=='B']
print('gisobjid unique',p.gisobjid.nunique(),'globalid',p.globalid.nunique(),'invalid',(~p.geometry.is_valid).sum(),'empty',p.geometry.is_empty.sum())
s=gpd.read_file(b/'schools_brooklyn.gpkg')
print('schools invalid',(~s.geometry.is_valid).sum(),'empty',s.geometry.is_empty.sum())
n=gpd.read_file(b/'nta_brooklyn.gpkg')
print('NTA invalid',(~n.geometry.is_valid).sum())
