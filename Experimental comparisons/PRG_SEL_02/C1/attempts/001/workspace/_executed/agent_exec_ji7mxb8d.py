import os, sys, time
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
sys.path.insert(0,str(w))
from developed_area import calculate_developed_share
t=time.time(); summary=calculate_developed_share(d/'landcover_az.tif',d/'tracts_az.gpkg',w/'maricopa_developed.gpkg',w/'validation.csv')
print(summary); print('seconds',round(time.time()-t,2))