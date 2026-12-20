import os, numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from shapely.geometry import mapping
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(D+'/tracts_pa.gpkg'); county=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].copy(); ac=pd.read_csv(D+'/acs_pa.csv',dtype={'GEOID':str}); a=ac[ac.GEOID.str.startswith('42027')].copy()
print('keys',len(county),len(a),county.GEOID.nunique(),a.GEOID.nunique(),'missing',set(county.GEOID)-set(a.GEOID),set(a.GEOID)-set(county.GEOID))
county=county.merge(a[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',validate='one_to_one'); county['poverty_pct']=county.below_poverty_est/county.poverty_universe_est*100
with rasterio.open(D+'/landcover_pa.tif') as src:
 c=county.to_crs(src.crs); bounds=c.total_bounds; win=from_bounds(*bounds,transform=src.transform).round_offsets().round_lengths(); arr=src.read(1,window=win); tr=src.window_transform(win)
 print('win',arr.shape,win)
 shapes=[(mapping(geom),i+1) for i,geom in enumerate(c.geometry)]
 ids=rasterize(shapes,out_shape=arr.shape,transform=tr,fill=0,dtype='int16',all_touched=False)
 print('pixels covered',np.count_nonzero(ids), 'class counts',dict(zip(*[x.tolist() for x in np.unique(arr[ids>0],return_counts=True)])))
 rec=[]
 for i,row in enumerate(c.itertuples(index=False),1):
  pix=arr[ids==i]; land=(pix!=0)&(pix!=11); devel=np.isin(pix,[21,22,23,24]); rec.append((i,len(pix),land.sum(),devel.sum(),devel[land].sum()/land.sum()*100 if land.sum() else np.nan))
 county['developed_land_pct']=[x[-1] for x in rec]
print('poverty',county.poverty_pct.describe().to_dict()); print('developed',county.developed_land_pct.describe().to_dict()); print('missing land',county.developed_land_pct.isna().sum()); print(county[['GEOID','NAMELSAD','poverty_pct','developed_land_pct']].sort_values('NAMELSAD').head(10).to_string(index=False))