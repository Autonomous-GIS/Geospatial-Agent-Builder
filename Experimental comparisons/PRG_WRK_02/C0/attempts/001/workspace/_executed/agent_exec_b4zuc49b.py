import rasterio, numpy as np, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'elevation_tx.tif')
with rasterio.open(p) as d:
 w=d.read(1,window=((19000,19005),(15000,15005)))
 print(w)
