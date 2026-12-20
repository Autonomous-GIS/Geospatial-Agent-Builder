import geopandas as gpd, shapely, pandas as pd, pyproj, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
t=gpd.read_file(root/'tracts_wa.gpkg',layer='tracts')
r=gpd.read_file(root/'roads_wa.gpkg',layer='roads')
print('versions',gpd.__version__,shapely.__version__,'pyproj',pyproj.__version__)
print('tract rows',len(t),'King',sum(t.GEOID.str.startswith('53033')),'roads',len(r),'countyKing',sum(r.county_geoid=='53033'))
print('road null',r.geometry.isna().sum(),'empty',r.geometry.is_empty.sum(),'types',r.geom_type.value_counts().to_dict())
print('King tracts ranges',t.loc[t.GEOID.str.startswith('53033'),'INTPTLAT'].astype(float).min(),t.loc[t.GEOID.str.startswith('53033'),'INTPTLAT'].astype(float).max(),t.loc[t.GEOID.str.startswith('53033'),'INTPTLON'].astype(float).min(),t.loc[t.GEOID.str.startswith('53033'),'INTPTLON'].astype(float).max())
print('Road counties top',r.county_geoid.value_counts().head().to_dict())