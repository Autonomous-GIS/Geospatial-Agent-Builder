import os, geopandas as gpd, pandas as pd, numpy as np, rasterio, json
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from shapely.geometry import mapping
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']
r=gpd.read_file(D+'/roads_az.gpkg'); c=gpd.read_file(D+'/counties.geojson'); az=c[c.STATEFP=='04'].copy()
# project roads to raster-compatible area CRS
rp=r.to_crs('EPSG:5070')
# check midpoints against attribution via county polygons; spatial join
mids=rp[['county_geoid','geometry']].copy(); mids.geometry=rp.geometry.interpolate(0.5,normalized=True)
# assign midpoint location to county polygons and compare
j=gpd.sjoin(mids,az[['GEOID','geometry']],how='left',predicate='within')
print('midpoint unmatched',j.GEOID.isna().sum(),'multiple',j.index.value_counts().gt(1).sum(),'mismatch',((j.GEOID.notna())&(j.GEOID!=j.county_geoid)).sum())
print('mis examples',j.loc[(j.GEOID.notna())&(j.GEOID!=j.county_geoid),['county_geoid','GEOID']].head().to_dict('records'))
# lengths by class and geoid
rp['length_km']=rp.length/1000
lc=rp.groupby(['county_geoid','MTFCC']).length_km.sum().unstack(fill_value=0)
print('lengths class total',lc.sum().sort_values(ascending=False).round(1).to_dict())
print('overall km',round(rp.length_km.sum(),1))
# Rasterize counties in raster coordinate grid all raster. only bounded crop window around AZ
with rasterio.open(D+'/landcover_az.tif') as ds:
 win=from_bounds(*az.to_crs(ds.crs).total_bounds, transform=ds.transform).round_offsets().round_lengths()
 print('win',win)
 tr=ds.window_transform(win); arr=ds.read(1,window=win); sh=arr.shape
 geomlist=[(mapping(g),i+1) for i,g in enumerate(az.to_crs(ds.crs).geometry)]
 labels=rasterize(geomlist,out_shape=sh,transform=tr,fill=0,all_touched=False,dtype='uint8')
 rows=[]
 for i,(_,row) in enumerate(az.iterrows(),start=1):
  pix=arr[labels==i]; vals,counts=np.unique(pix,return_counts=True)
  d=dict(zip(vals.tolist(),counts.tolist()))
  rows.append({'GEOID':row.GEOID,'NAME':row.NAME,'pixels':len(pix),'zero':d.get(0,0),'water11':d.get(11,0),'developed':sum(d.get(x,0) for x in (21,22,23,24)),'valid_nonzero':sum(v for k,v in d.items() if k!=0),'codes':d})
 print('landcover',json.dumps(rows,indent=1)[:3000])
json.dump({'objective':'Identify Arizona counties with relatively limited mapped road provision using supplied roads, population, land cover and county geography; assess indicator-dependent priorities and recommend planning indicator.', 'definitions':{'population':'population_2024 from supplied county_population.csv','roads':'Census-style MTFCC centerline features; candidate primary includes vehicle-oriented codes, excluding pedestrian/bicycle-only S1710/S1720/S1820','spatial_support':'15 Arizona counties, GEOID','land_denominator':'county polygon area in EPSG:5070; land-cover raster used to estimate non-water and developed area context'},'selected_method':'Reproject centerlines to EPSG:5070, calculate line length by supplied county_geoid; compare all-feature total length, core vehicle-oriented length per county area (km/100 km2), and core km per 1,000 residents. Rasterize county polygons onto categorical land-cover grid for in-county pixel context. Validate road midpoint attribution.', 'required_inputs':{'roads_az.gpkg':{'feature_count':len(r),'crs':str(r.crs),'provenance':'local input; vintage unavailable'},'counties.geojson':{'feature_count':len(c),'crs':str(c.crs),'provenance':'local input; Arizona selected by STATEFP=04'},'landcover_az.tif':{'crs':'EPSG:5070','resolution_m':30,'categories':'NLCD-like codes, legend metadata absent'},'county_population.csv':{'field':'population_2024','vintage':2024}},'verified_evidence':{'input_QA':{'road_count':len(r),'road_class_counts':r.MTFCC.value_counts().to_dict(),'geometry_types':r.geom_type.value_counts().to_dict(),'roads_CRS':str(r.crs),'invalid_roads':int((~r.geometry.is_valid).sum()),'counties_selected':len(az),'invalid_counties':int((~az.geometry.is_valid).sum()),'raster':{'crs':'EPSG:5070','pixel_size_m':30}},'midpoint_test':{'unmatched':int(j.GEOID.isna().sum()),'mismatched':int(((j.GEOID.notna())&(j.GEOID!=j.county_geoid)).sum())}},'completed_operations':['input inventory and schema inspection','road class, CRS, geometry and county attribution QA','projected road length aggregation and county raster mask'], 'unresolved_assumptions':['local input source vintages for road and landcover unavailable','landcover raster legend not provided; NLCD code interpretation provisional','county_geoid attribution used for county length; midpoint test cannot detect every boundary crossing','vehicle-oriented code filter is proxy, not legal public access filter'],'validation_gates':['complete county metrics and ranks','verify county-key and population joins','check landcover valid pixel coverage and area consistency','independent calculations/range checks','write and inspect deliverables'],'next_action':'Finalize road eligibility and calculate ranked county indicators.'},open(W+'/skill_task_state.json','w'),indent=2)
