import pandas as pd, numpy as np, re, os
from pathlib import Path
from pyproj import Transformer
D=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(D/'facilities_brooklyn.csv')
# WKT is POINT(x y), commas absent usually
pat=r'^POINT\s*\(\s*([-+0-9.eE]+)\s+([-+0-9.eE]+)\s*\)$'
xy=d.geometry.astype('string').str.extract(pat).astype(float)
tr=Transformer.from_crs('EPSG:2263','EPSG:4326',always_xy=True)
lon,lat=tr.transform(xy[0].to_numpy(),xy[1].to_numpy())
valid=d.latitude.gt(0)&d.longitude.lt(0)&xy[0].notna()
dlon=np.abs(lon[valid]-d.loc[valid,'longitude'].to_numpy()); dlat=np.abs(lat[valid]-d.loc[valid,'latitude'].to_numpy())
print('parse failures',int(xy[0].isna().sum()),'valid compare',int(valid.sum()))
print('abs delta lon/lat max',float(dlon.max()),float(dlat.max()),'p99',float(np.quantile(dlon,.99)),float(np.quantile(dlat,.99)))
print('within .00001 deg',int(((dlon<1e-5)&(dlat<1e-5)).sum()),'larger .001',int(((dlon>.001)|(dlat>.001)).sum()))
print('transformed range',float(np.nanmin(lat)),float(np.nanmax(lat)),float(np.nanmin(lon)),float(np.nanmax(lon)))
