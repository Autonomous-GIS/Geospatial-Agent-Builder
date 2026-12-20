import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'preparation_notes.md')
s=open(p).read();s=s.replace('CSV numeric values are written to six decimal places.','CSV numeric values are written to six decimal places. `tract_geoid` is written as an 11-character text identifier, including its leading zero; import it as text in spreadsheet/database workflows.')
open(p,'w').write(s)
# final validations with identifier preserved
import geopandas as gpd,pandas as pd,numpy as np
w=os.environ['AGENT_WORKSPACE'];g=gpd.read_file(os.path.join(w,'maricopa_roads_by_tract.gpkg'),layer='roads_by_tract');c=pd.read_csv(os.path.join(w,'tract_road_inventory.csv'),dtype={'tract_geoid':'string'})
assert len(g)==132261 and len(c)==1009 and c.tract_geoid.nunique()==1009
assert c.tract_geoid.str.len().eq(11).all() and c.tract_geoid.str.startswith('04013').all()
assert c.road_piece_count.sum()==len(g) and abs(g.length_m.sum()-g.geometry.length.sum())<1e-6
assert g.geometry.notna().all() and (~g.geometry.is_empty).all() and g.geometry.is_valid.all()
assert g.road_piece_id.is_unique
print('PASS',len(g),len(c),c.tract_geoid.iloc[0],c.road_piece_count.sum(),g.length_m.sum(),g.crs.to_string(),[(f,os.path.getsize(os.path.join(w,f))) for f in ['maricopa_roads_by_tract.gpkg','tract_road_inventory.csv','preparation_notes.md']])