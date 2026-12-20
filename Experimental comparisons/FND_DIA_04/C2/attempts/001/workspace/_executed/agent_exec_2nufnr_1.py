import os, json, math, platform
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from rasterio.windows import from_bounds, transform as window_transform
from rasterio.warp import transform_bounds, reproject
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from pyproj import Geod

base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
gdf=gpd.read_file(base/'counties.geojson'); row=gdf[(gdf['NAME']=='Travis') & (gdf['STATEFP']=='48')].iloc[0]
geom_wgs=row.geometry
geom_5070=gpd.GeoSeries([geom_wgs],crs=gdf.crs).to_crs('EPSG:5070').iloc[0]
DEVELOPED={21,22,23,24}

# Method A: equal-area 30m land-cover grid; bilinear elevation sampled to that grid.
with rasterio.open(base/'landcover_tx.tif') as lc_ds, rasterio.open(base/'elevation_tx.tif') as dem_ds:
    assert lc_ds.crs.to_epsg()==5070 and dem_ds.crs.to_epsg()==4269
    bb=transform_bounds('EPSG:5070',lc_ds.crs,*geom_5070.bounds)
    win=from_bounds(*bb,transform=lc_ds.transform).round_offsets().round_lengths()
    lc=lc_ds.read(1,window=win)
    lcmask=(lc_ds.read_masks(1,window=win)>0) & (lc!=lc_ds.nodata)
    tr=window_transform(win,lc_ds.transform)
    inside=geometry_mask([geom_5070.__geo_interface__],out_shape=lc.shape,transform=tr,invert=True,all_touched=False)
    elev=np.full(lc.shape,np.nan,dtype='float32')
    reproject(source=rasterio.band(dem_ds,1),destination=elev,
              src_transform=dem_ds.transform,src_crs=dem_ds.crs,src_nodata=dem_ds.nodata,
              dst_transform=tr,dst_crs=lc_ds.crs,dst_nodata=np.nan,
              resampling=Resampling.bilinear,init_dest_nodata=True)
    valid_elev=inside & np.isfinite(elev)
    elevvals=elev[valid_elev]
    k=max(0,math.ceil(0.25*len(elevvals))-1)
    qA=float(np.partition(elevvals,k)[k])
    valid_joint=inside & lcmask & np.isfinite(elev)
    dev=np.isin(lc,list(DEVELOPED)) & valid_joint
    count_inside=int(inside.sum()); count_dem=int(valid_elev.sum()); count_joint=int(valid_joint.sum())
    count_low=int((valid_joint & (elev<qA)).sum()); dev_low=int((dev & (elev<qA)).sum())
    areaA=dev_low*900.0
    dev_all=int((np.isin(lc,list(DEVELOPED)) & valid_joint).sum())
    clhist={str(int(c)):int(n) for c,n in zip(*np.unique(lc[inside & lcmask],return_counts=True))}
    qcountA=int((valid_elev & (elev<qA)).sum())
    methodA={'method':'A_equal_area_landcover_grid','grid':'NLCD-like source land-cover grid, EPSG:5070, 30 m','q1_m':qA,
             'county_cells':count_inside,'elevation_valid_cells':count_dem,'joint_valid_cells':count_joint,
             'cells_below_q1':qcountA,'developed_cells_below_q1':dev_low,'developed_area_m2':areaA,
             'developed_area_km2':areaA/1e6,'developed_area_acres':areaA/4046.8564224,
             'developed_cells_all_elevation':dev_all,'developed_area_total_km2':dev_all*900/1e6,
             'histogram':clhist,'grid_transform':tuple(tr)}
    del lc,lcmask,inside,elev,valid_elev,valid_joint,dev,elevvals

# Method B: source geographic DEM grid; geodesic cell-area weighting and nearest land-cover sampling.
with rasterio.open(base/'elevation_tx.tif') as dem_ds, rasterio.open(base/'landcover_tx.tif') as lc_ds:
    bb=transform_bounds(dem_ds.crs,dem_ds.crs,*geom_wgs.bounds)
    win=from_bounds(*bb,transform=dem_ds.transform).round_offsets().round_lengths()
    dem=dem_ds.read(1,window=win)
    dvalid=(dem_ds.read_masks(1,window=win)>0)&(dem!=dem_ds.nodata)
    tr=window_transform(win,dem_ds.transform)
    inside=geometry_mask([geom_wgs.__geo_interface__],out_shape=dem.shape,transform=tr,invert=True,all_touched=False)
    area_by_row=np.empty(dem.shape[0],dtype='float64')
    geod=Geod(ellps='GRS80')
    # Cell area via ellipsoidal polygon area, exact for the geographic grid cells.
    for r in range(dem.shape[0]):
        ytop=tr.f+r*tr.e; ybot=ytop+tr.e; xleft=tr.c; xright=xleft+tr.a
        ar,_=geod.polygon_area_perimeter([xleft,xright,xright,xleft],[ytop,ytop,ybot,ybot])
        area_by_row[r]=abs(ar)
    pixarea=np.broadcast_to(area_by_row[:,None],dem.shape)
    v=inside&dvalid
    dv=dem[v].astype('float64'); w=pixarea[v]
    order=np.argsort(dv,kind='stable'); dsort=dv[order]; wsort=w[order]
    idx=int(np.searchsorted(np.cumsum(wsort),0.25*wsort.sum(),side='left'))
    qB=float(dsort[min(idx,len(dsort)-1)])
    lc_on_dem=np.zeros(dem.shape,dtype='uint8')
    reproject(source=rasterio.band(lc_ds,1),destination=lc_on_dem,
              src_transform=lc_ds.transform,src_crs=lc_ds.crs,src_nodata=lc_ds.nodata,
              dst_transform=tr,dst_crs=dem_ds.crs,dst_nodata=0,
              resampling=Resampling.nearest,init_dest_nodata=True)
    # reproject a separate validity raster to avoid interpreting zero code as valid
    lcvalid_src=(lc_ds.read_masks(1)>0).astype('uint8')
    # Avoid full extra huge mask warp: LC nodata is documented as 0 and all valid codes are nonzero.
    valid_joint=inside&dvalid&(lc_on_dem!=0)
    developed=np.isin(lc_on_dem,list(DEVELOPED))&valid_joint
    low=(dem<qB)
    low_count=int((v&low).sum())
    dev_low=int((developed&low).sum())
    areaB=float(pixarea[developed&low].sum())
    dev_all=int(developed.sum()); totaldevarea=float(pixarea[developed].sum())
    methodB={'method':'B_native_geographic_elevation_grid','grid':'source elevation grid EPSG:4269, 1 arc-second; land cover nearest-neighbor sampled','q1_m':qB,
             'county_cells':int(inside.sum()),'elevation_valid_cells':int(v.sum()),'joint_valid_cells':int(valid_joint.sum()),
             'cells_below_q1':low_count,'developed_cells_below_q1':dev_low,'developed_area_m2':areaB,
             'developed_area_km2':areaB/1e6,'developed_area_acres':areaB/4046.8564224,
             'developed_cells_all_elevation':dev_all,'developed_area_total_km2':totaldevarea/1e6,
             'mean_pixel_area_m2':float(area_by_row.mean()),'min_pixel_area_m2':float(area_by_row.min()),'max_pixel_area_m2':float(area_by_row.max()),
             'grid_transform':tuple(tr)}
    # Summary of class counts in county under joint validity
    methodB['histogram']={str(int(c)):int(n) for c,n in zip(*np.unique(lc_on_dem[inside & dvalid],return_counts=True))}

print('A',json.dumps(methodA,default=str))
print('B',json.dumps(methodB,default=str))
