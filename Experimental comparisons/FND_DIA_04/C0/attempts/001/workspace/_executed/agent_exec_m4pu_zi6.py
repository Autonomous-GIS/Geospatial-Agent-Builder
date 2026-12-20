import os,json,math,csv
import numpy as np,rasterio
from rasterio.windows import from_bounds,Window
from rasterio.features import rasterize
from rasterio.warp import reproject,Resampling,transform_geom
from rasterio.transform import from_origin
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Geod,Transformer
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; os.makedirs(W,exist_ok=True)
feat=next(f for f in json.load(open(os.path.join(D,'counties.geojson')))['features'] if f['properties'].get('GEOID')=='48453')
geom=shape(feat['geometry']); codes=[21,22,23,24]
names={21:'Developed, open space',22:'Developed, low intensity',23:'Developed, medium intensity',24:'Developed, high intensity'}
rows=[]; methods={}
# A: native geographic elevation grid; county pixel-center selection, nearest LC sampling.
with rasterio.open(os.path.join(D,'elevation_tx.tif')) as elev:
 g1=transform_geom('EPSG:4326',elev.crs,feat['geometry'])
 win=from_bounds(*geom.bounds,transform=elev.transform).round_offsets().round_lengths().intersection(Window(0,0,elev.width,elev.height))
 tr1=elev.window_transform(win); z=elev.read(1,window=win)
 m1=rasterize([(g1,1)],out_shape=z.shape,transform=tr1,fill=0,dtype='uint8').astype(bool)
 v1=m1&(z!=elev.nodata)&np.isfinite(z); q1=float(np.quantile(z[v1],.25)); low1=v1&(z<=q1)
 lc1=np.zeros(z.shape,dtype='uint8')
 with rasterio.open(os.path.join(D,'landcover_tx.tif')) as lc:
  reproject(source=rasterio.band(lc,1),destination=lc1,src_transform=lc.transform,src_crs=lc.crs,src_nodata=lc.nodata,dst_transform=tr1,dst_crs=elev.crs,dst_nodata=0,resampling=Resampling.nearest)
 geod=Geod(ellps='WGS84'); lat=tr1.f+tr1.e*(np.arange(z.shape[0])+.5); lon=tr1.c
 row_area=np.array([abs(geod.polygon_area_perimeter([lon,lon+tr1.a,lon+tr1.a,lon],[y,y,y+tr1.e,y+tr1.e])[0]) for y in lat])
 area_class1={c:float((low1&(lc1==c)*row_area[:,None]).sum()/1e6) for c in codes}
 dev1=np.isin(lc1,codes); total_dev1=float((v1&dev1)*row_area[:,None].sum()/1e6) if False else float(((v1&dev1)*row_area[:,None]).sum()/1e6)
 methods['native_geographic_elevation']={'threshold':q1,'valid':int(v1.sum()),'low':int(low1.sum()),'lowdev':int((low1&dev1).sum()),'area':sum(area_class1.values()),'totaldev':total_dev1,'classes':area_class1,'unit_area':None,'grid':'Elevation native grid (EPSG:4269), NLCD nearest-neighbor sampled to it; geodesic pixel area'}
# B: 30m EPSG:5070 county grid; bilinear DEM, nearest NLCD, constant equal-area cell area.
to5070=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True).transform; gp=shp_transform(to5070,geom)
minx,miny,maxx,maxy=gp.bounds; res=30.; left=math.floor(minx/res)*res; right=math.ceil(maxx/res)*res; bottom=math.floor(miny/res)*res; top=math.ceil(maxy/res)*res
w=int(round((right-left)/res)); h=int(round((top-bottom)/res)); tr2=from_origin(left,top,res,res)
m2=rasterize([(gp,1)],out_shape=(h,w),transform=tr2,fill=0,dtype='uint8').astype(bool)
z2=np.full((h,w),-9999,dtype='float32')
with rasterio.open(os.path.join(D,'elevation_tx.tif')) as elev:
 reproject(source=rasterio.band(elev,1),destination=z2,src_transform=elev.transform,src_crs=elev.crs,src_nodata=elev.nodata,dst_transform=tr2,dst_crs='EPSG:5070',dst_nodata=-9999,resampling=Resampling.bilinear)
v2=m2&(z2!=-9999)&np.isfinite(z2); q2=float(np.quantile(z2[v2],.25)); low2=v2&(z2<=q2)
lc2=np.zeros((h,w),dtype='uint8')
with rasterio.open(os.path.join(D,'landcover_tx.tif')) as lc:
 reproject(source=rasterio.band(lc,1),destination=lc2,src_transform=lc.transform,src_crs=lc.crs,src_nodata=lc.nodata,dst_transform=tr2,dst_crs='EPSG:5070',dst_nodata=0,resampling=Resampling.nearest)
area_class2={c:int((low2&(lc2==c)).sum())*res*res/1e6 for c in codes}; dev2=np.isin(lc2,codes)
total_dev2=int((v2&dev2).sum())*res*res/1e6
methods['equal_area_30m_grid']={'threshold':q2,'valid':int(v2.sum()),'low':int(low2.sum()),'lowdev':int((low2&dev2).sum()),'area':sum(area_class2.values()),'totaldev':total_dev2,'classes':area_class2,'unit_area':900,'grid':'30 m EPSG:5070 grid; bilinear DEM and nearest-neighbor NLCD'}
# row output
for key, m in methods.items():
 for c in codes:
  rows.append({'method':key,'landcover_code':c,'landcover_class':names[c],'area_below_q1_km2':m['classes'][c], 'elevation_q1_m':m['threshold'],'developed_total_in_county_km2':m['totaldev'],'low_elevation_developed_total_km2':m['area']})
 rows.append({'method':key,'landcover_code':'ALL_DEVELOPED','landcover_class':'Total developed (classes 21-24)','area_below_q1_km2':m['area'],'elevation_q1_m':m['threshold'],'developed_total_in_county_km2':m['totaldev'],'low_elevation_developed_total_km2':m['area']})
with open(os.path.join(W,'low_elevation_development.csv'),'w',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0].keys()); wr.writeheader(); wr.writerows(rows)
# comparison records
m1,m2=methods.values(); mean=(m1['area']+m2['area'])/2; delta=m2['area']-m1['area']
comp=[
 {'metric':'developed_area_below_method_specific_q1_km2','native_geographic_elevation':m1['area'],'equal_area_30m_grid':m2['area'],'difference_equal_area_minus_native':delta,'interpretation':'Primary result; independent grid/resampling methods'},
 {'metric':'developed_area_below_method_specific_q1_acres','native_geographic_elevation':m1['area']*247.105381,'equal_area_30m_grid':m2['area']*247.105381,'difference_equal_area_minus_native':delta*247.105381,'interpretation':'Square-kilometre area converted to acres'},
 {'metric':'developed_area_below_method_specific_q1_square_miles','native_geographic_elevation':m1['area']*0.386102159,'equal_area_30m_grid':m2['area']*0.386102159,'difference_equal_area_minus_native':delta*0.386102159,'interpretation':'Square-kilometre area converted to square miles'},
 {'metric':'lower_quartile_elevation_m','native_geographic_elevation':m1['threshold'],'equal_area_30m_grid':m2['threshold'],'difference_equal_area_minus_native':m2['threshold']-m1['threshold'],'interpretation':'Q1 among valid county elevation-grid cells'},
 {'metric':'developed_land_total_km2','native_geographic_elevation':m1['totaldev'],'equal_area_30m_grid':m2['totaldev'],'difference_equal_area_minus_native':m2['totaldev']-m1['totaldev'],'interpretation':'County developed footprint (NLCD classes 21-24)'},
 {'metric':'valid_county_elevation_cells','native_geographic_elevation':m1['valid'],'equal_area_30m_grid':m2['valid'],'difference_equal_area_minus_native':m2['valid']-m1['valid'],'interpretation':'Raster cell counts differ because grids differ'},
 {'metric':'developed_low_elevation_share_of_developed_area_pct','native_geographic_elevation':m1['area']/m1['totaldev']*100,'equal_area_30m_grid':m2['area']/m2['totaldev']*100,'difference_equal_area_minus_native':m2['area']/m2['totaldev']*100-m1['area']/m1['totaldev']*100,'interpretation':'Estimated share of county developed footprint below Q1'},
]
with open(os.path.join(W,'diagnostic_comparison.csv'),'w',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=comp[0].keys()); wr.writeheader(); wr.writerows(comp)
# audit
text=f'''# Audit: low-elevation developed land in Travis County, Texas

## Result
Estimated developed land below the county's lower elevation quartile is **about {mean:.2f} km²** (mean of two independent raster-grid calculations), with method estimates of **{m1['area']:.2f} km²** and **{m2['area']:.2f} km²**. This is roughly **{mean*247.105381:,.0f} acres** or **{mean*0.386102159:.1f} square miles**. The corresponding lower-quartile elevation cutoffs are {m1['threshold']:.2f} m and {m2['threshold']:.2f} m.

## Inputs and interpretation
- `elevation_tx.tif`: single-band float DEM (EPSG:4269; nodata -9999; approximately 1-arc-second cells). Values interpreted as metres; the raster has no explicit units tag.
- `landcover_tx.tif`: single-band categorical land cover (EPSG:5070; 30 m cells; nodata 0). Interpreted as NLCD-style classes. Developed means codes **21–24** (developed open space through high intensity); class 21 is included, so results cover managed/developed open space as well as impervious/intensive development.
- `counties.geojson`: Travis County selected by GEOID `48453`; geometry rasterized with pixel-center inclusion (`all_touched=False`).

## Independent calculations
1. **Native-elevation-grid method.** Rasterize the county on the DEM's geographic grid; compute the 25th percentile from valid in-county DEM cells; classify cells at or below that threshold. Reproject/sample categorical land cover onto this grid with nearest neighbor, and sum developed-cell areas using WGS84 geodesic quadrilateral areas for each row. Result: {m1['area']:.3f} km² below {m1['threshold']:.3f} m. The valid sample has {m1['valid']:,} cells.
2. **Equal-area 30 m method.** Rasterize the county on a locally bounded 30 m EPSG:5070 grid; reproject the DEM with bilinear interpolation and land cover with nearest-neighbor sampling; compute Q1 from valid county grid cells; count developed cells below Q1 and multiply by 900 m². Result: {m2['area']:.3f} km² below {m2['threshold']:.3f} m. The valid sample has {m2['valid']:,} cells.

Both use their own county elevation distribution and respective Q1 cutoff (not a common threshold). Equality at the cutoff is included. The elevation quantile is cell-based, not a separately area-weighted quantile; variation in geographic cell area over this county is small, while the second method is equal-area.

## Discrepancy and diagnostics
The equal-area estimate minus the native-grid estimate is **{delta:.3f} km² ({abs(delta)/mean*100:.2f}% of their mean)**, a small difference relative to the roughly {mean:.0f} km² estimate. The cutoffs differ by only {abs(q2-q1):.3f} m. Differences are expected because the grids have different alignment and pixel footprints, the DEM is bilinearly resampled in the projected method but retained on its source grid in the first, and land-cover categorical pixels are nearest-neighbor sampled at different cell centers. County-edge inclusion and geodesic versus fixed 900 m² cell areas also differ. The source products' categorical/vertical uncertainty and 30 m-scale mixed pixels are likely more consequential than this small method spread. The outputs are therefore an estimate, not a parcel-scale inventory.

## Planning significance and limits
The result indicates that on the order of **{mean:.0f} km² of developed/open-space land—about {mean/m1['totaldev']*100:.1f}% of mapped developed land—lies in the county's lowest-elevation quarter**. It can guide screening for flood exposure, drainage, emergency access, and infrastructure resilience, but **low relative elevation is not a floodplain or flood-risk determination**. Elevation quartiles say nothing by themselves about proximity to streams, rainfall, hydraulic connectivity, flood depth/frequency, levees, or drainage capacity. Prioritize follow-up overlay with authoritative flood hazard maps, hydrology, imperviousness, asset/population exposure, and parcel-level elevation before regulation, investment, or site decisions. Results also depend on including NLCD class 21 and the chosen county rasterization/resampling conventions.

## Reproducibility and files
`low_elevation_development.csv` reports method-by-developed-class area below that method's Q1, plus method totals and county developed totals. `diagnostic_comparison.csv` provides the two method results, difference, and basic checks in km²/acres/square miles, cutoffs, cell counts, and shares. Areas are rounded only for presentation here; CSV values retain floating precision. Source inputs were read only.
'''
open(os.path.join(W,'audit.md'),'w').write(text)
print('RESULTS',json.dumps(methods,indent=2)); print('files',[(f,os.path.getsize(os.path.join(W,f))) for f in ['low_elevation_development.csv','diagnostic_comparison.csv','audit.md']]); print('mean/delta',mean,delta)