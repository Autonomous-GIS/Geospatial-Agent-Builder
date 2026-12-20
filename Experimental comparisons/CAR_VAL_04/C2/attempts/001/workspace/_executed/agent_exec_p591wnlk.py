import os,json, rasterio, geopandas as gpd, numpy as np
from rasterio.mask import mask
from pyproj import Geod
from shapely.geometry import mapping
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; dem=os.path.join(D,'elevation_pa.tif')
c=gpd.read_file(os.path.join(D,'counties.geojson')); county=c[c.NAME.eq('Centre')].copy(); print('features',len(county),'crs',county.crs)
county=county.to_crs('EPSG:4269')
geom=county.geometry.iloc[0]
with rasterio.open(dem) as s:
 print('geom bounds',geom.bounds,'within dem bounds',s.bounds)
 arr, tr=mask(s,[mapping(geom)],crop=True,filled=False,all_touched=False)
 z=arr[0]; print('crop',z.shape,'valid',z.count(),'mask frac',z.count()/z.size,'minmax',z.min(),z.max())
 inside=~geometry_mask([mapping(geom)],out_shape=z.shape,transform=tr,invert=False,all_touched=False)
 valid=inside & ~np.ma.getmaskarray(z)
 vals=z.data[valid]
 print('inside pix',inside.sum(),'valid',valid.sum(),'coverage',valid.sum()/inside.sum(),'stats',np.percentile(vals,[0,1,5,25,50,75,95,99,100]),'mean sd',vals.mean(),vals.std())
 print('minmax coords rough')
# state record
state={'objective':'Create and validate a Centre County, Pennsylvania elevation map and geographic coverage/terrain statistics from supplied local data.', 'definitions':{'target_area':'Centre County polygon in counties.geojson, transformed to raster horizontal CRS EPSG:4269','terrain_values':'native elevation raster values; source vertical units, datum, surface type, and acquisition date undocumented; report values without claiming unit or absolute accuracy','coverage':'valid raster cell centers within county polygon; cell-area coverage approximate; raster mask honored'},'method':'Use native DEM grid and center-in-polygon mask for descriptive statistics; calculate geodesic pixel area for approximate valid area; warp only for map display into local UTM zone 18N using bilinear interpolation and clip to county.', 'inputs':[{'path':'input/elevation_pa.tif','date':None,'units':'vertical unit undocumented','provenance':'provided local input','crs':'EPSG:4269','grid':'1 arc-second nominal','surface/datum':'undocumented'}, {'path':'input/counties.geojson','date':None,'units':'not applicable','provenance':'provided local input','crs':'EPSG:4326'}], 'verified_evidence':{'raster_metadata':'single-band float32 GeoTIFF, EPSG:4269, 0.0002777778 degree pixels, nodata -9999, AREA_OR_POINT=Area, no explicit vertical units/tags','county':'one Centre county polygon GEOID 42027'},'completed_operations':['inspected metadata, mask flags and county feature'], 'unresolved_assumptions':['vertical units/datum, bare-earth vs surface semantics, acquisition date and absolute accuracy unknown','county geometry/raster alignment boundary approximation'], 'validation_gates':{'mask':'explicit nodata mask used','absolute_accuracy':'blocked: no independent reference','requirements':'no accuracy threshold supplied'},'next_action':'compute retained statistics and make deliverables, verify outputs'}
json.dump(state,open(os.path.join(W,'skill_task_state.json'),'w'),indent=2)
