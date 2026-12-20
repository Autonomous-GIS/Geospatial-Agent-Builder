import geopandas as gpd, rasterio, os, numpy as np
from rasterio.windows import from_bounds
from rasterio.features import rasterize
p=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(p,'tracts_az.gpkg'));g=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy().sort_values('GEOID').reset_index(drop=True)
with rasterio.open(os.path.join(p,'landcover_az.tif')) as r:
 g=g.to_crs(r.crs);w=from_bounds(*g.total_bounds,transform=r.transform).round_offsets().round_lengths();a=r.read(1,window=w);t=r.window_transform(w)
 lab=rasterize(((geom,i+1) for i,geom in enumerate(g.geometry)),out_shape=a.shape,transform=t,fill=0,dtype='int32',all_touched=False)
 valid=(lab>0)&(a!=0); den=np.bincount(lab[valid],minlength=len(g)+1)[1:]; dev=np.bincount(lab[valid&np.isin(a,[21,22,23,24])],minlength=len(g)+1)[1:]
 shares=dev/den
 print('den sum',den.sum(),'devsum',dev.sum(),'weighted share',np.average(shares,weights=den),'mean',shares.mean())
 print('den shares extremes',sorted(zip(den,shares))[:5], sorted(zip(den,shares),reverse=True)[:5]); print('shares quantiles',np.quantile(shares,[0,.1,.25,.5,.75,.9,1])); print('sum ratio check', np.dot(den,shares))
