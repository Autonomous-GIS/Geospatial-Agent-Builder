import os,pathlib,json,numpy as np,rasterio
from shapely.geometry import shape, box
from shapely.ops import transform as shp_transform
from pyproj import Transformer
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
gj=json.load(open(root/'counties.geojson')); feature=next(f for f in gj['features'] if f['properties'].get('GEOID')=='12086')
county=shape(feature['geometry']); county5070=shp_transform(Transformer.from_crs('OGC:CRS84','EPSG:5070',always_xy=True).transform,county)
with rasterio.open(ws/'miami_elevation.tif') as e, rasterio.open(ws/'miami_landcover.tif') as l:
 em=e.read_masks(1)>0; lm=l.read_masks(1)>0
 assert np.array_equal(em,lm), 'valid masks do not match'
 assert box(*e.bounds).covers(county5070.envelope), 'grid bounds fail to cover county bounds'
 assert e.width*e.height==em.size and int(em.sum())==5797128
 classes=np.unique(l.read(1)[lm]).tolist()
 assert 0 not in classes and set(classes).issubset({11,21,22,23,24,31,42,43,52,71,81,82,90,95})
 metadata={
  'title':'Miami-Dade County, Florida: aligned elevation and land-cover rasters',
  'created_from_inputs':['elevation_fl.tif','landcover_fl.tif','counties.geojson'],
  'area_of_interest':{'name':'Miami-Dade County, Florida','GEOID':'12086','geometry_source':'counties.geojson','geometry_crs':'OGC:CRS84','clip_rule':'pixel center inside projected county polygon'},
  'grid':{'crs':'EPSG:5070','crs_name':'NAD83 / Conus Albers','width':e.width,'height':e.height,'transform':[e.transform.a,e.transform.b,e.transform.c,e.transform.d,e.transform.e,e.transform.f,e.transform.g,e.transform.h,e.transform.i],'pixel_size_crs_units':[30.0,30.0],'units':'metres','bounds':[e.bounds.left,e.bounds.bottom,e.bounds.right,e.bounds.top],'bounds_order':'left,bottom,right,top','extent_rule':'county bounding box snapped outward to the native land-cover 30 m grid; pixels outside county and source-valid coverage are nodata','reference_grid':'landcover_fl.tif native EPSG:5070 30 m grid'},
  'rasters':{
   'miami_elevation.tif':{'source':'elevation_fl.tif','source_crs':'EPSG:4269','source_resolution_degrees':[1/3600,1/3600],'dtype':'float32','bands':1,'units':'not supplied in source metadata','nodata':-9999.0,'resampling':'bilinear','valid_pixels':int(em.sum()),'valid_min':float(e.read(1,masked=True).compressed().min()),'valid_max':float(e.read(1,masked=True).compressed().max())},
   'miami_landcover.tif':{'source':'landcover_fl.tif','source_crs':'EPSG:5070','source_resolution_metres':[30.0,30.0],'dtype':'uint8','bands':1,'nodata':0,'resampling':'nearest / direct source-grid crop (no value interpolation)','valid_pixels':int(lm.sum()),'observed_class_codes':classes}
  },
  'joint_valid_pixels':int((em&lm).sum()),
  'assumptions_and_limits':['Inputs provide no acquisition dates, elevation units, vertical datum, land-cover class dictionary, or detailed product provenance in available TIFF tags; no temporal or semantic comparability is asserted.','Elevation grid was reprojected and bilinearly resampled from EPSG:4269 to the land-cover template grid. Bilinear interpolation changes values and cannot add source detail.','Land-cover values were retained on their native 30 m grid; nearest is appropriate for discrete codes. Class meanings are intentionally not inferred.','The shared grid and common valid mask establish raster geometry compatibility only, not measurement accuracy or suitability for every joint analysis. Source georeferencing accuracy was not independently assessed.','Zero is treated as land-cover nodata because that is the source TIFF nodata metadata; elevation -9999 is the source nodata value.'],
  'validation':{'both_outputs_reopened':True,'matching_crs_transform_dimensions_bounds':True,'same_valid_data_mask':True,'valid_pixel_count_each':int(em.sum()),'county_polygon_envelope_covered':True,'landcover_codes_observed':classes,'independent_control_points_or_visual_overlay':False}
 }
(ws/'grid_metadata.json').write_text(json.dumps(metadata,indent=2))
print('artifacts',[(p.name,p.stat().st_size) for p in [ws/'miami_elevation.tif',ws/'miami_landcover.tif',ws/'grid_metadata.json']])
print('verified equal valid masks; county projected area intersection and class codes checked')
