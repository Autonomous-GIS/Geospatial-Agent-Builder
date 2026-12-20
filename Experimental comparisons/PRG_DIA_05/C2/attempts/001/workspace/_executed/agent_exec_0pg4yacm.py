import geopandas as gpd, numpy as np, os
from pathlib import Path
from pyproj import Geod
r=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(r/'tracts_az.gpkg'); c=t.to_crs(5070).geometry.centroid.to_crs(4326); g=Geod(ellps='WGS84'); vals=[]
for i,p in enumerate(c): vals.append(g.inv(float(t.INTPTLON.iloc[i]),float(t.INTPTLAT.iloc[i]),p.x,p.y)[2]/1000)
i=int(np.argmax(vals));print(max(vals),t.GEOID.iloc[i],np.percentile(vals,[50,95,99]))
