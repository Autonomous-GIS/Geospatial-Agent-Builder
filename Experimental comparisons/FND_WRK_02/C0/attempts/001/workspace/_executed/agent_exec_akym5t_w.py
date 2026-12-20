import os, geopandas as gpd, pandas as pd, numpy as np, rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds, Window
from shapely.geometry import mapping
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str})
acs['GEOID']=acs.GEOID.str.zfill(11)
acs['county']=acs.county.astype(str).str.zfill(3)
c=acs[(acs.state.astype(str).str.zfill(2)=='42') & (acs.county=='027')].copy()
c['poverty_rate']=np.where(c.poverty_universe_est>0,c.below_poverty_est/c.poverty_universe_est,np.nan)
tracts=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'))
tracts['GEOID']=tracts.GEOID.astype(str).str.zfill(11)
t=tracts[tracts.GEOID.str.startswith('42027')].copy()
print('tract count',len(t),'acs',len(c),'missing',set(t.GEOID)-set(c.GEOID),'extra',set(c.GEOID)-set(t.GEOID))
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as r:
 tp=t.to_crs(r.crs)
 out=[]
 for _, row in tp.iterrows():
  geom=row.geometry
  win=from_bounds(*geom.bounds, transform=r.transform).round_offsets().round_lengths()
  # clip to raster dimensions
  col0=max(0,int(win.col_off)); row0=max(0,int(win.row_off)); col1=min(r.width,int(win.col_off+win.width)); row1=min(r.height,int(win.row_off+win.height))
  if col1<=col0 or row1<=row0: vals=np.array([])
  else:
   win=Window(col0,row0,col1-col0,row1-row0)
   arr=r.read(1,window=win)
   inside=geometry_mask([mapping(geom)],out_shape=arr.shape,transform=r.window_transform(win),invert=True,all_touched=False)
   vals=arr[inside]
  valid=(vals!=0)&(vals!=11) # exclude nodata and open water from land denominator
  developed=np.isin(vals,[21,22,23,24])
  denom=int(valid.sum()); num=int((developed & valid).sum())
  out.append((row.GEOID,num,denom,num/denom if denom else np.nan))
land=pd.DataFrame(out,columns=['GEOID','developed_pixels','land_pixels','developed_share'])
print(land.describe().to_string())
d=c.merge(land,on='GEOID',how='left').merge(t[['GEOID','NAME','NAMELSAD','ALAND','AWATER','geometry']],on='GEOID',how='left')
med_p=d.poverty_rate.median(); med_l=d.developed_share.median()
d['poverty_above_median']=d.poverty_rate>med_p
d['developed_share_above_median']=d.developed_share>med_l
d['joint_screen']=d.poverty_above_median & d.developed_share_above_median
print('median',med_p,med_l,'selected',d.joint_screen.sum())
print(d.loc[d.joint_screen,['GEOID','NAME','poverty_rate','developed_share']].to_string(index=False))