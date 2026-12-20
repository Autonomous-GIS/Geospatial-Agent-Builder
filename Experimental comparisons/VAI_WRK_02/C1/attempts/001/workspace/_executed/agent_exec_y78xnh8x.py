import os, json, math
import numpy as np, rasterio, geopandas as gpd
from rasterio.features import geometry_mask, geometry_window
from rasterio.errors import WindowError
from rasterio.warp import reproject, Resampling
from rasterio.windows import transform as window_transform
from shapely.geometry import mapping
from pyproj import Geod
base=os.environ['AGENT_DATA_DIR']; work=os.environ['AGENT_WORKSPACE']
elev=os.path.join(base,'elevation_az.tif'); lc=os.path.join(base,'landcover_az.tif')
aoi=gpd.read_file(os.path.join(base,'counties.geojson'))
aoi=aoi[(aoi['GEOID']=='04005') & (aoi['NAME']=='Coconino')]
if len(aoi)!=1: raise ValueError(f'Expected one Coconino county, got {len(aoi)}')
if aoi.crs is None or not aoi.geometry.iloc[0].is_valid: raise ValueError('AOI missing CRS or invalid geometry')
geom=aoi.geometry.iloc[0]
with rasterio.open(lc) as lsrc, rasterio.open(elev) as esrc:
    aoi_lc=aoi.to_crs(lsrc.crs); g_lc=aoi_lc.geometry.iloc[0]
    shapes=[mapping(g_lc)]
    win=geometry_window(lsrc,shapes,boundless=False)
    # window as integer cell offsets; geometry_window returns integer-like window
    win=win.round_offsets().round_lengths()
    tr=window_transform(win,lsrc.transform); h=int(win.height); w=int(win.width)
    print('target',w,h,'window',win,'grid crs',lsrc.crs)
    inside=geometry_mask(shapes,(h,w),tr,invert=True,all_touched=False)
    lcvals=lsrc.read(1,window=win)
    lvalid=lsrc.read_masks(1,window=win)>0
    if np.issubdtype(lcvals.dtype,np.floating): lvalid &= np.isfinite(lcvals)
    # elevation validity source window around AOI in elevation CRS
    g_el=aoi.to_crs(esrc.crs).geometry.iloc[0]
    try: ew=geometry_window(esrc,[mapping(g_el)],boundless=False).round_offsets().round_lengths()
    except WindowError: ew=None
    if ew is None: ev=np.zeros((h,w),dtype=np.uint8)
    else:
      em=esrc.read_masks(1,window=ew)>0
      vals=esrc.read(1,window=ew)
      if np.issubdtype(vals.dtype,np.floating): em &= np.isfinite(vals)
      evalid_src=em.astype(np.uint8)
      ev=np.zeros((h,w),dtype=np.uint8)
      reproject(source=evalid_src,destination=ev,src_transform=window_transform(ew,esrc.transform),src_crs=esrc.crs,
                dst_transform=tr,dst_crs=lsrc.crs,resampling=Resampling.nearest,init_dest_nodata=True,dst_nodata=0)
    joint=inside & lvalid & (ev>0)
    total=int(inside.sum()); lc_count=int((inside & lvalid).sum()); elev_count=int((inside & (ev>0)).sum()); joint_count=int(joint.sum())
    # Counts and invariants
    assert 0<=joint_count<=min(total,lc_count,elev_count)
    pixel_area=abs(lsrc.transform.a*lsrc.transform.e-lsrc.transform.b*lsrc.transform.d)
    geom_area=float(g_lc.area)
    # create output: 1 = both valid, 0 = within county but not both; 255 outside county (nodata)
    out=np.full((h,w),255,dtype=np.uint8); out[inside]=0; out[joint]=1
    profile=lsrc.profile.copy(); profile.update(driver='GTiff',height=h,width=w,count=1,dtype='uint8',nodata=255,transform=tr,compress='deflate', predictor=2)
    outpath=os.path.join(work,'joint_coverage.tif')
    with rasterio.open(outpath,'w',**profile) as dst:
      dst.write(out,1)
      dst.set_band_description(1,'Joint valid coverage: 1=elevation and land-cover valid; 0=AOI pixel not jointly valid; 255=outside AOI')
      dst.update_tags(AREA_OR_POINT='Area', coverage_definition='Valid-data intersection of elevation band 1 and land-cover band 1', target_grid='landcover_az.tif native grid; EPSG:5070; nearest-neighbor warped elevation validity mask', aoi='Coconino County, Arizona (GEOID 04005)', pixel_rule='pixel center inside AOI (all_touched=False)')

# AOI area equal area projection EPSG:5070 (Albers equal-area)
area_km2=geom_area/1e6
covered_km2=joint_count*pixel_area/1e6
rasterized_aoi_km2=total*pixel_area/1e6
result={
 'title':'Joint raster coverage assessment: Coconino County, Arizona',
 'aoi':{'name':'Coconino County','state':'Arizona','geoid':'04005','source':'counties.geojson','source_crs':str(aoi.crs),'measurement_crs':'EPSG:5070','geometry_valid':bool(geom.is_valid),'area_km2_equal_area_projection':area_km2},
 'coverage_definition':'Area represented by valid pixels in both elevation band 1 and land-cover band 1 (union/intersection assessed on land-cover native grid). This is valid-data coverage, not nominal footprint overlap or thematic quality-filtered coverage.',
 'inputs':[
   {'file':'elevation_az.tif','band':1,'crs':'EPSG:4269','resolution_degrees':[1/3600,1/3600],'nodata':-9999.0,'validity':'band mask plus finite-value check'},
   {'file':'landcover_az.tif','band':1,'crs':'EPSG:5070','resolution_m':[30,30],'nodata':0.0,'validity':'band mask plus finite-value check'}
 ],
 'method':{'target_grid':'Native land-cover raster grid, cropped to county rasterized window','mask_resampling':'Elevation validity mask warped to target grid using nearest-neighbor; raster values were not resampled','aoi_pixel_inclusion':'pixel center (rasterio all_touched=False)','area_method':'Target grid is EPSG:5070 equal-area; pixel-count estimate multiplied by 900 m² per pixel. AOI rasterized consistently for numerator and denominator. Boundary pixel area is approximate.'},
 'counts':{'aoi_pixels':total,'landcover_valid_aoi_pixels':lc_count,'elevation_valid_aoi_pixels_on_target_grid':elev_count,'joint_valid_aoi_pixels':joint_count,'target_pixel_area_m2':pixel_area},
 'areas_km2':{'county_polygon_equal_area':area_km2,'rasterized_aoi_pixel_area_estimate':rasterized_aoi_km2,'joint_coverage_pixel_area_estimate':covered_km2,'not_jointly_covered_rasterized_area_estimate':(total-joint_count)*pixel_area/1e6},
 'fractions':{'joint_valid_fraction_of_rasterized_aoi_pixels':joint_count/total if total else None,'joint_covered_pixel_area_divided_by_projected_county_polygon_area':covered_km2/area_km2 if area_km2 else None},
 'output_raster':{'file':'joint_coverage.tif','values':{'1':'both raster bands valid','0':'inside rasterized AOI but not jointly valid','255':'outside AOI (NoData)'},'crs':'EPSG:5070','pixel_size_m':[30,30],'dimensions':[w,h]},
 'limitations':['Land-cover zero is treated as NoData because that is its declared raster NoData value; legitimate class-zero values, if any, would be excluded.','Nearest-neighbor reprojection assigns elevation validity from the source pixel nearest each target pixel location; it is a grid-based approximation to spatial support overlap.','No product-specific QA/cloud/class filtering was applied beyond source masks/NoData and finite-value checks.','The coverage fraction is based on pixel-center rasterization; boundary cells are not exact polygon-pixel intersections.']
}
jsonpath=os.path.join(work,'coconino_joint_coverage.json')
with open(jsonpath,'w') as f: json.dump(result,f,indent=2)
print('result',json.dumps({'count':result['counts'],'areas':result['areas_km2'],'fractions':result['fractions'],'out':outpath},indent=2))