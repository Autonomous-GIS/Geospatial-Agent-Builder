import os, json, math
from pathlib import Path
import numpy as np, pandas as pd, rasterio, geopandas as gpd
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(W/'king_terrain_cover.csv')
g=df[df.record_type=='group'].set_index('cover_group')
f=g.loc['Forested (classes 41-43)']; o=g.loc['Other land cover (all other valid classes)']
print('derived deltas', {k:float(f[k]-o[k]) for k in ['slope_mean_deg','slope_median_deg','slope_p90_deg','slope_p95_deg']})
print('areas',f.area_km2,o.area_km2,'forest share',f.area_km2/(f.area_km2+o.area_km2))
print(df[df.record_type=='land_cover_class'][['class_code','class_name','n_cells','area_km2','slope_mean_deg','slope_median_deg','slope_p90_deg']].to_string(index=False))
# Synthetic Horn tests matching production stencil.
def horn(z,dx=30,dy=30,kx=1.,ky=1.):
 z=np.asarray(z,float)
 gx=((z[:-2,2:]+2*z[1:-1,2:]+z[2:,2:])-(z[:-2,:-2]+2*z[1:-1,:-2]+z[2:,:-2]))/(8*dx)*kx
 gy=((z[:-2,:-2]+2*z[:-2,1:-1]+z[:-2,2:])-(z[2:,:-2]+2*z[2:,1:-1]+z[2:,2:]))/(8*dy)*ky
 return np.degrees(np.arctan(np.hypot(gx,gy))),gx,gy
flat=np.full((7,7),123.4); sf,gxf,gyf=horn(flat)
rr,cc=np.mgrid[0:7,0:7]; plane=.1*cc*30+.2*(6-rr)*30
sp,gxp,gyp=horn(plane); expected=np.degrees(np.arctan(np.hypot(.1,.2)))
print('synthetic flat max',sf.max(),'plane gradients',gxp.mean(),gyp.mean(),'expected slope',expected,'calculated',sp.mean())
assert sf.max()<1e-12 and np.max(np.abs(gxp-.1))<1e-12 and np.max(np.abs(gyp-.2))<1e-12 and abs(sp.mean()-expected)<1e-12
# Verify saved output structure/numeric invariants.
assert len(df)==18 and df.n_cells.gt(0).all()
assert df.slope_min_deg.ge(0).all() and df.slope_max_deg.le(90).all()
assert int(f.n_cells+o.n_cells)==6358059
print('csv rows/invariants OK',len(df), 'count',int(df.n_cells.iloc[:2].sum()))
