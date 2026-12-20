# Recompute and write deliverables, retaining auditable values
import os, csv, json, numpy as np, rasterio, geopandas as gpd
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling
from pyproj import Geod
from shapely.geometry import mapping
from datetime import date
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
dem_path=os.path.join(D,'elevation_tx.tif'); lc_path=os.path.join(D,'landcover_tx.tif'); vec_path=os.path.join(D,'counties.geojson')
g=gpd.read_file(vec_path); county4326=g[g.GEOID=='48453'].iloc[0].geometry
with rasterio.open(dem_path) as dem, rasterio.open(lc_path) as lc:
 county_dem=g[g.GEOID=='48453'].to_crs(dem.crs).geometry.iloc[0]
 dw=from_bounds(*county_dem.bounds,transform=dem.transform).round_offsets().round_lengths()
 e=dem.read(1,window=dw); et=dem.window_transform(dw)
 dm=rasterize([(mapping(county_dem),1)],out_shape=e.shape,transform=et,fill=0,all_touched=False,dtype='uint8').astype(bool)
 dv=dm & np.isfinite(e) & (e!=dem.nodata)
 q=float(np.quantile(e[dv],.25,method='linear'))
 # Equal-area land-cover grid method
 county_lc=g[g.GEOID=='48453'].to_crs(lc.crs).geometry.iloc[0]
 lw=from_bounds(*county_lc.bounds,transform=lc.transform).round_offsets().round_lengths()
 l=lc.read(1,window=lw); lt=lc.window_transform(lw)
 cm=rasterize([(mapping(county_lc),1)],out_shape=l.shape,transform=lt,fill=0,all_touched=False,dtype='uint8').astype(bool)
 dz=np.full(l.shape,-9999,dtype=np.float32)
 reproject(source=rasterio.band(dem,1),destination=dz,src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,dst_transform=lt,dst_crs=lc.crs,dst_nodata=-9999,resampling=Resampling.bilinear,init_dest_nodata=True)
 # categorical class values 21-24 = developed (NLCD conventional legend; verify beyond file metadata not present)
 developed=np.isin(l,[21,22,23,24]); valid_lc=cm & (l!=lc.nodata)
 low1=valid_lc & (dz!=-9999) & (dz<=q)
 pixarea1=abs(lt.a*lt.e-lt.b*lt.d)
 ndev1=int(np.count_nonzero(valid_lc&developed)); nlow1=int(np.count_nonzero(low1&developed)); nzone1=int(low1.sum())
 area1=ndev1*pixarea1; lowarea1=nzone1*pixarea1; a1=nlow1*pixarea1
 # Native DEM grid method: nearest-neighbor LC sampled to DEM grid; cell areas geodesic
 ldem=np.zeros(e.shape,dtype=np.uint8)
 reproject(source=rasterio.band(lc,1),destination=ldem,src_transform=lc.transform,src_crs=lc.crs,src_nodata=lc.nodata,dst_transform=et,dst_crs=dem.crs,dst_nodata=0,resampling=Resampling.nearest,init_dest_nodata=True)
 v2=dv & (ldem!=0); low2=v2 & (e<=q); d2=np.isin(ldem,[21,22,23,24])
 gd=Geod(ellps='GRS80'); rowareas=np.empty(e.shape[0])
 for r in range(e.shape[0]):
  yt=et.f+r*et.e; yb=yt+et.e; xl=et.c; xr=xl+et.a
  area,_=gd.polygon_area_perimeter([xl,xr,xr,xl],[yt,yt,yb,yb]); rowareas[r]=abs(area)
 ndev2=int((v2&d2).sum()); nlow2=int((low2&d2).sum()); nzone2=int(low2.sum())
 area2=float(np.sum(rowareas[:,None]*(v2&d2))); lowarea2=float(np.sum(rowareas[:,None]*low2)); a2=float(np.sum(rowareas[:,None]*(low2&d2)))
 # county geodesic area
 county_area,_=gd.geometry_area_perimeter(county4326); county_area=abs(county_area)
# Common values
rows=[]
for mid,desc,ncells,area_m2, lowcells,zonecells,zonearea in [
 ('LC_equal_area_30m','Land-cover grid; bilinear DEM warp; 30 m equal-area cell area',nlow1,a1,nlow1,nzone1,lowarea1),
 ('DEM_native_geodesic','Native DEM grid; nearest-neighbor land-cover warp; geodesic cell-area sum',nlow2,a2,nlow2,nzone2,lowarea2)]:
 all_area=area1 if mid.startswith('LC_') else area2
 all_cells=ndev1 if mid.startswith('LC_') else ndev2
 rows.append({'method_id':mid,'method':desc,'county_geoid':'48453','elevation_q25_raster_units':q,'developed_area_m2':area_m2,'developed_area_km2':area_m2/1e6,'developed_area_acres':area_m2/4046.8564224,'developed_cells':ncells,'all_developed_area_m2':all_area,'all_developed_area_km2':all_area/1e6,'share_of_developed_area_below_q25_pct':100*area_m2/all_area if all_area else None,'low_quartile_valid_area_km2':zonearea/1e6,'developed_cells_in_low_quartile':lowcells,'valid_low_quartile_cells':zonecells})
with open(os.path.join(W,'low_elevation_development.csv'),'w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
# diagnostics comparisons, with units represented in field naming
pct=(a2-a1)/a1*100
comp=[
 {'diagnostic':'lower_elevation_quartile_threshold','method_1':q,'method_2':q,'difference_method2_minus_method1':0,'unit':'DEM raster units','interpretation':'Shared threshold derived by linear 25th percentile of valid county-center DEM cells.'},
 {'diagnostic':'developed_area_below_q25','method_1':a1/1e6,'method_2':a2/1e6,'difference_method2_minus_method1':(a2-a1)/1e6,'unit':'km2','interpretation':'Primary area comparison; relative difference %.4f%% of method 1.'%pct},
 {'diagnostic':'developed_area_below_q25','method_1':a1/4046.8564224,'method_2':a2/4046.8564224,'difference_method2_minus_method1':(a2-a1)/4046.8564224,'unit':'acres','interpretation':'Same estimates converted to acres.'},
 {'diagnostic':'developed_cells_below_q25','method_1':nlow1,'method_2':nlow2,'difference_method2_minus_method1':nlow2-nlow1,'unit':'cells','interpretation':'Not directly comparable because the two grids have different cell sizes and shapes.'},
 {'diagnostic':'all_developed_area_in_county','method_1':area1/1e6,'method_2':area2/1e6,'difference_method2_minus_method1':(area2-area1)/1e6,'unit':'km2','interpretation':'Check on developed class totals across the two grid/area methods.'},
 {'diagnostic':'valid_area_in_low_q25_zone','method_1':lowarea1/1e6,'method_2':lowarea2/1e6,'difference_method2_minus_method1':(lowarea2-lowarea1)/1e6,'unit':'km2','interpretation':'Different center-rasterized zone areas and warp validity contribute to grid sensitivity.'},
 {'diagnostic':'developed_share_below_q25_of_all_developed','method_1':100*a1/area1,'method_2':100*a2/area2,'difference_method2_minus_method1':100*a2/area2-100*a1/area1,'unit':'percent','interpretation':'Share of county developed-area estimate.'},
]
with open(os.path.join(W,'diagnostic_comparison.csv'),'w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=comp[0].keys());w.writeheader();w.writerows(comp)
print(json.dumps({'q':q,'area1':a1,'area2':a2,'diff_pct':pct,'count1':nlow1,'count2':nlow2,'total_dev1':area1,'total_dev2':area2,'lowarea1':lowarea1,'lowarea2':lowarea2,'rows':rows},indent=2))