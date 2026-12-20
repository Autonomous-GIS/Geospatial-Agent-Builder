import os, numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
out=pd.read_csv(ws/'tract_results.csv',dtype={'GEOID':str}); g=gpd.read_file(root/'tracts_pa.gpkg'); g['GEOID']=g.GEOID.astype(str); feat=g[g.GEOID=='42027010100'].to_crs(5070).iloc[0]
with rasterio.open(root/'landcover_pa.tif') as src:
 geom=g[g.GEOID=='42027010100'].to_crs(src.crs).geometry.iloc[0]
 win=from_bounds(*geom.bounds,transform=src.transform).round_offsets().round_lengths()
 data=src.read(1,window=win,masked=True); transform=src.window_transform(win)
 inside=geometry_mask([geom.__geo_interface__],out_shape=data.shape,transform=transform,invert=True,all_touched=False)
 vals=data[inside & ~np.ma.getmaskarray(data)]
 valid=len(vals); water=np.count_nonzero(vals==11); dev=np.count_nonzero(np.isin(vals,[21,22,23,24])); land=valid-water
 rec=out[out.GEOID=='42027010100'].iloc[0]
 print('spotcheck tract',rec.GEOID,'pixels independently valid/land/dev',valid,land,dev,'out',int(rec.valid_pixel_count),int(rec.valid_land_pixel_count_excl_water),int(rec.developed_pixel_count),'share',100*dev/land,rec.developed_share_valid_land_pct)
 print('mismatches output pixel share arithmetic',int((np.abs(out.developed_share_valid_land_pct-100*out.developed_pixel_count/out.valid_land_pixel_count_excl_water)>1e-9).sum()))
print('files',[(p.name,p.stat().st_size) for p in [ws/'analysis.py',ws/'tract_results.csv']])