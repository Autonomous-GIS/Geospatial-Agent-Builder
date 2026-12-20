import os, geopandas as gpd, pandas as pd, numpy as np, rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds, Window
from rasterio.warp import transform_geom
from scipy.stats import spearmanr
root=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(root,'tracts_pa.gpkg')); county=g[g.COUNTYFP.astype(str).str.zfill(3)=='027'].copy()
with rasterio.open(os.path.join(root,'landcover_pa.tif')) as src:
    county=county.to_crs(src.crs)
    out=[]
    for _,r in county.iterrows():
        geom=r.geometry
        win=from_bounds(*geom.bounds,transform=src.transform).round_offsets().round_lengths()
        win=win.intersection(Window(0,0,src.width,src.height))
        if win.width<=0 or win.height<=0: vals=np.array([],dtype='uint8')
        else:
            arr=src.read(1,window=win)
            tr=src.window_transform(win)
            inside=geometry_mask([geom.__geo_interface__],out_shape=arr.shape,transform=tr,invert=True,all_touched=False)
            vals=arr[inside]
        valid=vals>0; developed=np.isin(vals,[21,22,23,24])
        out.append((r.GEOID,len(vals),int(valid.sum()),int(developed.sum()), int((~valid).sum())))
land=pd.DataFrame(out,columns=['GEOID','pixels_in_tract','valid_lc_pixels','developed_pixels','unmapped_pixels'])
acs=pd.read_csv(os.path.join(root,'acs_pa.csv'),dtype={'GEOID':str}); acs=acs[(acs['state'].astype(str).str.zfill(2)=='42') & (acs['county'].astype(str).str.zfill(3)=='027')]
joined=county[['GEOID','NAME','ALAND','AWATER']].merge(acs,on='GEOID',how='left',suffixes=('','_acs')).merge(land,on='GEOID',how='left')
joined['poverty_rate_pct']=100*joined['below_poverty_est']/joined['poverty_universe_est']
joined['developed_share_pct']=100*joined.developed_pixels/joined.valid_lc_pixels
print('tracts',len(joined),'acs complete',joined.poverty_rate_pct.notna().sum(),'land pixels',joined.valid_lc_pixels.notna().sum(),'valid zero',joined.valid_lc_pixels.eq(0).sum())
print('missing acs',joined[ joined.poverty_rate_pct.isna()][['GEOID','NAME']].to_string(index=False))
print('correlation',spearmanr(joined.poverty_rate_pct,joined.developed_share_pct,nan_policy='omit'))
print(joined[['GEOID','NAME','poverty_rate_pct','developed_share_pct','pixels_in_tract','valid_lc_pixels','unmapped_pixels']].describe().to_string())
print(joined.sort_values('developed_share_pct').head(4)[['GEOID','poverty_rate_pct','developed_share_pct']].to_string(index=False)); print(joined.sort_values('developed_share_pct').tail(4)[['GEOID','poverty_rate_pct','developed_share_pct']].to_string(index=False))