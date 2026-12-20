import geopandas as gpd,pandas as pd,numpy as np,os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']);
g=gpd.read_file(ws/'maricopa_developed.gpkg',layer='developed_share'); c=pd.read_csv(ws/'validation.csv')
print('gpkg',len(g),g.crs, g.columns.tolist())
print('county',g.STATEFP.unique(),g.COUNTYFP.unique(),'unique ids',g.GEOID.nunique())
print('csv statuses',c.validation_status.value_counts().to_dict(),'share range',c.developed_share.min(),c.developed_share.max(),'null',c.developed_share.isna().sum())
print('csv/gpkg geoid consistent',set(c.GEOID.astype(str))==set(g.GEOID.astype(str)))
print('aggregate valid km2',g.valid_area_m2.sum()/1e6,'developed km2',g.developed_area_m2.sum()/1e6,'share',g.developed_area_m2.sum()/g.valid_area_m2.sum())
print('bad pixel counts',int((g.developed_pixel_count>g.valid_pixel_count).sum()),'zero coverage',int((g.valid_pixel_count==0).sum()))
print('columns head csv',c.head(2).to_string(index=False))
