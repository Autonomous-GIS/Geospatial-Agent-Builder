import importlib.util
for x in ['geopandas','shapely','rasterio','pyogrio','scipy','pandas']:
 m=__import__(x); print(x,getattr(m,'__version__','?'))
import fiona
with fiona.open(__import__('pathlib').Path(__import__('os').environ['AGENT_DATA_DIR'])/'roads_pa.gpkg') as s:
 print(s.bounds)
