import os, rasterio, numpy as np, fiona
from collections import Counter
D=os.environ['AGENT_DATA_DIR']
with rasterio.open(D+'/landcover_pa.tif') as r:
 a=r.read(1)
 print('unique', sorted(zip(*np.unique(a,return_counts=True))))
with fiona.open(D+'/tracts_pa.gpkg') as s:
 fs=[f for f in s if f['properties']['STATEFP']=='42' and f['properties']['COUNTYFP']=='027']
 print('tract count',len(fs))
 print([(f['properties']['GEOID'],f['properties']['NAMELSAD']) for f in fs[:5]])
