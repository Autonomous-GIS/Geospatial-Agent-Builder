import geopandas as gpd,os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(D/'tracts_pa.gpkg'); t['GEOID']=t.GEOID.astype(str).str.zfill(11)
x=t[t.GEOID.str[:5]=='42049'];print('Erie AWATER sqkm',x.AWATER.sum()/1e6,'tract aland sqkm',x.ALAND.sum()/1e6,'tracts',len(x))