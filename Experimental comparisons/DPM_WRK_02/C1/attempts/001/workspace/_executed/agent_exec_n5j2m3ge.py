import os, geopandas as gpd, pandas as pd, numpy as np
w=os.environ['AGENT_WORKSPACE']; gp=os.path.join(w,'maricopa_roads_by_tract.gpkg')
g=gpd.read_file(gp,layer='roads_by_tract'); c=pd.read_csv(os.path.join(w,'tract_road_inventory.csv'))
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['maricopa_roads_by_tract.gpkg','tract_road_inventory.csv','preparation_notes.md']])
print('gpkg',len(g),g.crs.to_string(),g.geom_type.value_counts().to_dict(),'null/empty',int(g.geometry.isna().sum()),int(g.geometry.is_empty.sum()),'invalid',int((~g.geometry.is_valid).sum()),'id unique',g.road_piece_id.is_unique)
print('csv rows/geoid unique',len(c),c.tract_geoid.nunique(),'pieces sum',c.road_piece_count.sum(),'m sum',c.total_road_length_m.sum(),'mi sum',c.total_road_length_mi.sum(),'nulls',int(c.isna().sum().sum()))
print('gpkg length_m sum',g.length_m.sum(),'geometry length sum',g.geometry.length.sum(),'fields',g.columns.tolist())
