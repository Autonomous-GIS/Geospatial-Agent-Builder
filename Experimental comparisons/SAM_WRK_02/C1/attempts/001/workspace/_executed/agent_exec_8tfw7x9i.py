import os, numpy as np, rasterio, geopandas as gpd
from rasterio.windows import from_bounds, Window
from rasterio.features import rasterize
from rasterio.warp import transform_bounds, reproject, Resampling
from affine import Affine
from scipy.stats import describe
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
county=gpd.read_file(os.path.join(root,'counties.geojson'))
county=county[(county.NAME=='King')&(county.STATEFP=='53')].to_crs('EPSG:5070')
geom=county.geometry.iloc[0]
with rasterio.open(os.path.join(root,'landcover_wa.tif')) as lc:
    bounds=geom.bounds
    win=from_bounds(*bounds, transform=lc.transform)
    # pad 2 cells for terrain gradient and ensure ceil/floor pixel window bounds
    col0=max(0,int(np.floor(win.col_off))-2); row0=max(0,int(np.floor(win.row_off))-2)
    col1=min(lc.width,int(np.ceil(win.col_off+win.width))+2); row1=min(lc.height,int(np.ceil(win.row_off+win.height))+2)
    w=Window(col0,row0,col1-col0,row1-row0)
    lc_arr=lc.read(1,window=w)
    trans=lc.window_transform(w)
    crs=lc.crs
    print('window',lc_arr.shape,'transform',trans,'county bbox',bounds)
    mask_county=rasterize([(geom,1)],out_shape=lc_arr.shape,transform=trans,fill=0,dtype='uint8',all_touched=False).astype(bool)
    print('county pixels',mask_county.sum(),'lc values',np.unique(lc_arr[mask_county],return_counts=True))
    dem_path=os.path.join(root,'elevation_wa.tif')
    dem=np.full(lc_arr.shape,np.nan,dtype='float32')
    with rasterio.open(dem_path) as elev:
        reproject(source=rasterio.band(elev,1), destination=dem,
                  src_transform=elev.transform,src_crs=elev.crs,src_nodata=elev.nodata,
                  dst_transform=trans,dst_crs=crs,dst_nodata=np.nan,
                  resampling=Resampling.bilinear,init_dest_nodata=True)
print('DEM range',np.nanmin(dem),np.nanmax(dem),'valid',np.isfinite(dem).sum())
# central difference gradients; only cells with both neighbors valid along both axes
valid=np.isfinite(dem)
good=valid.copy()
good[1:-1,1:-1] &= valid[1:-1, :-2]&valid[1:-1,2:]&valid[:-2,1:-1]&valid[2:,1:-1]
good[[0,-1],:]=False;good[:,[0,-1]]=False
# x east: col increment +30; y north is row decrement, derivative north = (z[row-1]-z[row+1])/60
dzdx=(dem[1:-1,2:]-dem[1:-1,:-2])/60.0
dzdy=(dem[:-2,1:-1]-dem[2:,1:-1])/60.0
slope=np.full(dem.shape,np.nan,dtype='float32')
slope[1:-1,1:-1]=np.degrees(np.arctan(np.hypot(dzdx,dzdy))).astype('float32')
# masked valid, LC and county
mask=mask_county & (lc_arr!=0) & good & np.isfinite(slope)
forest=np.isin(lc_arr,[41,42,43])
print('valid sample',mask.sum(),'forest', (mask&forest).sum(),'other',(mask&~forest).sum(),'slope range',np.nanmin(slope[mask]),np.nanmax(slope[mask]))
for label,m in [('Forested',mask&forest),('Other land cover',mask&~forest)]:
 v=slope[m]
 print(label,'n',len(v),'area km2',len(v)*900/1e6,'mean',v.mean(),'median',np.median(v),'std',v.std(),'p90',np.percentile(v,90),'p95',np.percentile(v,95),'min/max',v.min(),v.max())