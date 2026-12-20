import pandas as pd, numpy as np, re, os, json
from pathlib import Path
from pyproj import Transformer
D=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False)
# parse WKT manually POINT(x y); coordinate values numerically
pat=re.compile(r'^POINT\s*\(\s*([-+\d.eE]+)\s+([-+\d.eE]+)\s*\)$',re.I)
xy=df.geometry.fillna('').map(lambda s: pat.match(str(s)))
df['gx']=xy.map(lambda m: float(m.group(1)) if m else np.nan); df['gy']=xy.map(lambda m: float(m.group(2)) if m else np.nan)
print('geometry nonnull',df.geometry.notna().sum(),'parse_fail_nonnull',((df.geometry.notna()) & df.gx.isna()).sum())
print('geom zeros',((df.gx==0)|(df.gy==0)).sum(),'lat lon zeros',((df.latitude==0)|(df.longitude==0)).sum())
print('geometry missing plus latlon zeros',((df.gx.isna())&((df.latitude==0)|(df.longitude==0))).sum())
print('valid range geom',df[['gx','gy']].agg(['min','max']).to_dict())
print('bad samples geometry',df.loc[df.gx.isna() | df.gy.isna(), ['uid','facname','latitude','longitude','xcoord','ycoord','geometry']].head(8).to_string(index=False))
print('zero lat/lon samples',df.loc[(df.latitude==0)|(df.longitude==0),['uid','facname','latitude','longitude','xcoord','ycoord','geometry']].head(10).to_string(index=False))
# compare transforms for regular points where all coordinates available
tr=Transformer.from_crs(2263,4326,always_xy=True)
sel=df.dropna(subset=['gx','gy','latitude','longitude']).query('latitude != 0 and longitude != 0')
lon,lat=tr.transform(sel.gx.to_numpy(),sel.gy.to_numpy())
dlon=np.abs(lon-sel.longitude.to_numpy()); dlat=np.abs(lat-sel.latitude.to_numpy())
print('n compare',len(sel),'median/max diff degrees',np.median(dlon),np.median(dlat),np.max(dlon),np.max(dlat),'max meters approx',np.max(np.hypot(dlon*np.cos(np.radians(sel.latitude))*111320,dlat*111320)))
# check xcoord/ycoord parse commas
for c in ['xcoord','ycoord']:
 val=pd.to_numeric(df[c].astype(str).str.replace(',','',regex=False),errors='coerce')
 print(c,'bad',val.isna().sum(),'zero',int((val==0).sum()),'range',val.min(),val.max(),'geometry correlation max diff',np.nanmax(np.abs(val-df['g'+('x' if c=='xcoord' else 'y')])))
