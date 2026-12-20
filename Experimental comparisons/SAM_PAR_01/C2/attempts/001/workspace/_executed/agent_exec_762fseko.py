import os,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); out=pd.read_csv(w/'miami_access_sensitivity.csv',dtype={'GEOID':str,'nearest_hospital_id':str})
# Compute again independent and compare properly
import geopandas as gpd,numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
r=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(r/'tracts_fl.gpkg'); mi=t[(t.STATEFP.astype(str).str.zfill(2)=='12')&(t.COUNTYFP.astype(str).str.zfill(3)=='086')].copy(); mi.GEOID=mi.GEOID.astype(str).str.zfill(11)
h=pd.read_csv(r/'hospitals.csv',low_memory=False); hos=h[(h.state=='FL')&(h.status=='OPEN')&(h.type=='GENERAL ACUTE CARE')].dropna(subset=['latitude','longitude']).copy(); hos['hospital_id']=hos.hospital_id.astype(str)
tr=Transformer.from_crs('EPSG:4326','EPSG:26917',always_xy=True); ox,oy=tr.transform(pd.to_numeric(mi.INTPTLON).to_numpy(),pd.to_numeric(mi.INTPTLAT).to_numpy()); hx,hy=tr.transform(hos.longitude.to_numpy(),hos.latitude.to_numpy()); tree=cKDTree(np.c_[hx,hy]); d,ix=tree.query(np.c_[ox,oy]); idx=hos.hospital_id.iloc[ix].to_numpy()
print('ID mismatches',int((out.nearest_hospital_id.to_numpy()!=idx).sum()),'first',out.nearest_hospital_id.iloc[0],idx[0]); print('nearest diff due output rounding m',float(np.abs(out.nearest_distance_mi*1609.344-d).max()))