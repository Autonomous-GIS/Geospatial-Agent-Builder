import geopandas as gpd, shapely, pandas as pd, os
print('gpd',gpd.__version__,'shapely',shapely.__version__)
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg')
g=gpd.read_file(p,layer='roads')
print(g.shape,g.crs,g.geom_type.value_counts().to_dict())
print(g.head().to_string())
print(g[['state_code','county_geoid','RTTYP','MTFCC']].nunique(dropna=False))
print(g['county_geoid'].value_counts().head(10).to_dict())