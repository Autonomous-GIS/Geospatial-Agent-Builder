import pandas as pd, numpy as np, os
from pathlib import Path
# independent check if any nearest distances tie at numerical precision in the source coordinates projected as before
# use output nearest dist only unavailable full input transform quick
import geopandas as gpd
from pyproj import Transformer
p=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(p/'hospitals.csv'); t=gpd.read_file(p/'tracts_pa.gpkg'); t=t[t.GEOID.astype(str).str.startswith('42027')]
h=h[h.status=='OPEN']; tr=Transformer.from_crs(4326,26918,always_xy=True)
ox,oy=tr.transform(pd.to_numeric(t.INTPTLON),pd.to_numeric(t.INTPTLAT)); hx,hy=tr.transform(h.longitude,h.latitude)
D=np.sqrt((np.asarray(ox)[:,None]-np.asarray(hx)[None,:])**2+(np.asarray(oy)[:,None]-np.asarray(hy)[None,:])**2)
s=np.sort(D,axis=1); print('min second gap metres',float((s[:,1]-s[:,0]).min()),'ties under 1e-6',int(((s[:,1]-s[:,0])<1e-6).sum()))