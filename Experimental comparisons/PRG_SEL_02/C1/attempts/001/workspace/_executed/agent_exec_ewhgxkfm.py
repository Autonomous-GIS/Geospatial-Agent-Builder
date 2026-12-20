import os, numpy as np, rasterio, fiona
from pathlib import Path
from collections import Counter
D=Path(os.environ['AGENT_DATA_DIR'])
counts=Counter()
with rasterio.open(D/'landcover_az.tif') as r:
 for _,w in r.block_windows(1):
  a=r.read(1,window=w)
  counts.update(dict(zip(*np.unique(a,return_counts=True))))
print('value counts',sorted(counts.items()))
with fiona.open(D/'tracts_az.gpkg',layer='tracts') as v:
 fs=[f for f in v if f['properties']['STATEFP']=='04' and f['properties']['COUNTYFP']=='013']
 print('Maricopa count',len(fs),'sample',[(f['properties']['GEOID'],f['properties']['NAMELSAD']) for f in fs[:3]])
