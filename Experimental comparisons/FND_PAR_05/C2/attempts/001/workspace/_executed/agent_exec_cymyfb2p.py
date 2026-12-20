import os,pathlib,rasterio,numpy as np
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(p/'elevation_wa.tif') as d:
 a=d.read(1,window=((6000,6100),(13000,13100)))
 print(np.nanpercentile(a[a!=-9999],[0,10,50,90,100]),d.units,d.descriptions)
