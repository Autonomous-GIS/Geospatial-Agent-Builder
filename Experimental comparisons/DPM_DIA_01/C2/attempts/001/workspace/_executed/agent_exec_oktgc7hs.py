import geopandas as gpd, pandas as pd, os, pathlib
import pyogrio, shapely
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
print('versions',gpd.__version__,pd.__version__,pyogrio.__version__,shapely.__version__)
for f in ['roads_wa.gpkg','counties.geojson']:
 p=root/f
 try: print(f,pyogrio.list_layers(p))
 except Exception as e: print(type(e).__name__,e)
c=gpd.read_file(root/'counties.geojson')
print('counties',c.shape,c.crs,c.geom_type.value_counts().to_dict(),c.columns.tolist())
print(c.head().to_string(index=False))
print(c.total_bounds)
