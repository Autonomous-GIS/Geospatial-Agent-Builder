import os, geopandas as gpd, pandas as pd, json
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
print('layers',gpd.list_layers(r/'tracts_fl.gpkg').to_dict('records'))
t=gpd.read_file(r/'tracts_fl.gpkg')
mi=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].copy()
print('invalid mi geoms',(~mi.geometry.is_valid).sum(),'empty',mi.geometry.is_empty.sum())
# Internal point validity checks in source CRS
pts=gpd.GeoSeries(gpd.points_from_xy(pd.to_numeric(mi.INTPTLON),pd.to_numeric(mi.INTPTLAT)),crs='EPSG:4326')
print('internal point within tract',sum(p.within(poly) or p.intersects(poly) for p,poly in zip(pts,mi.geometry)), 'of',len(mi))
print('GEOID len unique',mi.GEOID.astype(str).str.len().value_counts().to_dict(),'intpt null',mi[['INTPTLAT','INTPTLON']].isna().any(axis=1).sum())
