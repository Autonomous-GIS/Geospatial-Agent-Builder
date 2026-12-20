import os
import geopandas as gpd, shapely, pyproj, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(p); print(g.shape,g.crs,g.geom_type.value_counts().to_dict()); print(g[g.STATEFP=='12'][['NAME','GEOID']].shape)
f=g[g.STATEFP=='12']; print('valid',f.geometry.is_valid.value_counts().to_dict(),'empty',f.geometry.is_empty.sum()); print(shapely.__version__,gpd.__version__)
print(f[['NAME','GEOID']].sort_values('NAME').to_string(index=False))