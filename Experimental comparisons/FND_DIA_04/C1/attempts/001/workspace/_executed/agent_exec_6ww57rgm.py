import os, numpy as np, rasterio, geopandas as gpd
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling
from rasterio.enums import Resampling as R
from pyproj import Geod
from shapely.geometry import mapping
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
g=gpd.read_file(os.path.join(D,'counties.geojson')); county=g[g.GEOID=='48453'].to_crs('EPSG:4269').geometry.iloc[0]
with rasterio.open(os.path.join(D,'elevation_tx.tif')) as dem, rasterio.open(os.path.join(D,'landcover_tx.tif')) as lc:
 # DEM native crop
 win=from_bounds(*county.bounds, transform=dem.transform).round_offsets().round_lengths()
 elev=dem.read(1,window=win,masked=False); tr=dem.window_transform(win)
 inside=rasterize([(mapping(county),1)],out_shape=elev.shape,transform=tr,fill=0,all_touched=False,dtype='uint8').astype(bool)
 valid=inside & np.isfinite(elev) & (elev != dem.nodata)
 vals=elev[valid]
 q=float(np.quantile(vals,0.25,method='linear'))
 print('DEM crop',elev.shape,'nvalid',len(vals),'q25',q,'range',float(vals.min()),float(vals.max()))
 # LC window around county in equal-area CRS
 c5070=g[g.GEOID=='48453'].to_crs(lc.crs).geometry.iloc[0]
 lw=from_bounds(*c5070.bounds,transform=lc.transform).round_offsets().round_lengths()
 land=lc.read(1,window=lw); ltr=lc.window_transform(lw)
 county_lc=rasterize([(mapping(c5070),1)],out_shape=land.shape,transform=ltr,fill=0,all_touched=False,dtype='uint8').astype(bool)
 # warp DEM to cropped LC grid, bilinear
 dem_on_lc=np.full(land.shape,-9999,dtype='float32')
 reproject(source=rasterio.band(dem,1),destination=dem_on_lc,src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,dst_transform=ltr,dst_crs=lc.crs,dst_nodata=-9999,resampling=Resampling.bilinear,init_dest_nodata=True)
 # method1 equal area LC grid
 good1=county_lc & (land!=lc.nodata) & (dem_on_lc!=-9999) & (dem_on_lc<=q)
 dev=np.isin(land,[21,22,23,24])
 n1=int(np.count_nonzero(good1&dev)); a1=n1*abs(ltr.a*ltr.e-ltr.b*ltr.d)
 print('LC codes county',dict(zip(*np.unique(land[county_lc & (land!=lc.nodata)],return_counts=True))))
 print('method1',n1,a1,'sq m, low cells',int(good1.sum()),'valid county LC',int((county_lc&(land!=lc.nodata)).sum()))
 # method2: warp LC categorical onto DEM crop grid, nearest
 land_on_dem=np.zeros(elev.shape,dtype='uint8')
 reproject(source=rasterio.band(lc,1),destination=land_on_dem,src_transform=lc.transform,src_crs=lc.crs,src_nodata=lc.nodata,dst_transform=tr,dst_crs=dem.crs,dst_nodata=0,resampling=Resampling.nearest,init_dest_nodata=True)
 good2=valid & (elev<=q) & (land_on_dem!=0)
 dev2=np.isin(land_on_dem,[21,22,23,24])
 # geodesic cell area by row
 geod=Geod(ellps='GRS80')
 areas=np.empty(elev.shape[0])
 for i in range(elev.shape[0]):
  ytop=tr.f+i*tr.e; ybot=ytop+tr.e
  xleft=tr.c; xright=xleft+tr.a
  ar,_=geod.polygon_area_perimeter([xleft,xright,xright,xleft],[ytop,ytop,ybot,ybot])
  areas[i]=abs(ar)
 n2=int(np.count_nonzero(good2&dev2)); a2=float(np.sum(areas[:,None]*(good2&dev2)))
 print('method2',n2,a2,'sq m, low valid',int(good2.sum()),'valid county',int(valid.sum()),'cell area row',areas[0],areas[-1])
 print('percent diff rel M1', (a2-a1)/a1*100)
