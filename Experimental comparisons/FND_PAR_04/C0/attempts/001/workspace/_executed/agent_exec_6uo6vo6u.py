import os, geopandas as gpd, rasterio, numpy as np, pandas as pd, shapely
from rasterio.features import geometry_window, geometry_mask
from rasterio.windows import transform as win_transform
from shapely import get_coordinates
from scipy.stats import spearmanr
base=os.environ['AGENT_DATA_DIR']; work=os.environ['AGENT_WORKSPACE']; os.makedirs(work,exist_ok=True)
c=gpd.read_file(os.path.join(base,'counties.geojson')); c=c[c.GEOID.isin(['04013','04005'])].to_crs(5070).set_index('GEOID')
roads=gpd.read_file(os.path.join(base,'roads_az.gpkg'),where="county_geoid IN ('04013','04005')").to_crs(5070)
r=rasterio.open(os.path.join(base,'landcover_az.tif'))
rasters={}; road_segments={}
for geoid, county in c.iterrows():
 win=geometry_window(r,[county.geometry.__geo_interface__]); arr=r.read(1,window=win); tr=win_transform(win,r.transform)
 inside=geometry_mask([county.geometry.__geo_interface__],out_shape=arr.shape,transform=tr,invert=True,all_touched=False)
 valid=inside&(arr!=0); rr,cc=np.nonzero(valid); x=tr.c+(cc+.5)*tr.a; y=tr.f+(rr+.5)*tr.e
 dev=np.isin(arr[rr,cc],[21,22,23,24]); dct={}
 for size in [2000,10000]:
  agg=pd.DataFrame({'gx':np.floor(x/size).astype(np.int32),'gy':np.floor(y/size).astype(np.int32),'dev':dev.astype(np.int8)}).groupby(['gx','gy'],sort=False).agg(pixels=('dev','size'),developed_pixels=('dev','sum')).reset_index()
  dct[size]=agg
 rasters[geoid]=(int(valid.sum()),int(dev.sum()),dct)
 # roads segmented at 100m and allocated by each segment midpoint to grid
 geom=shapely.segmentize(roads.loc[roads.county_geoid==geoid,'geometry'].values,max_segment_length=100.)
 coords,idx=get_coordinates(geom,return_index=True); same=idx[:-1]==idx[1:]; a=coords[:-1][same]; b=coords[1:][same]
 lengths=np.hypot(b[:,0]-a[:,0],b[:,1]-a[:,1]); mids=(a+b)/2
 totals={}
 for size in [2000,10000]:
  agg=pd.DataFrame({'gx':np.floor(mids[:,0]/size).astype(np.int32),'gy':np.floor(mids[:,1]/size).astype(np.int32),'road_m':lengths}).groupby(['gx','gy'],sort=False).road_m.sum().reset_index()
  totals[size]=agg
 road_segments[geoid]=(roads.loc[roads.county_geoid==geoid].geometry.length.sum()/1000,totals)
 print(geoid,'done',len(geom), 'total road km',round(road_segments[geoid][0],1))
rows=[]
for geoid,county in c.iterrows():
 name=county.NAME; validpix,devpix,ras=rasters[geoid]; km=road_segments[geoid][0]
 area=validpix*.0009; devarea=devpix*.0009
 rows.append(dict(county=name,county_geoid=geoid,scale='county',grid_size_m=0,grid_cells=1,developed_grid_cells=1,land_area_km2=area,developed_area_km2=devarea,developed_share_pct=100*devarea/area,road_length_km=km,road_density_km_per_100km2=km/area*100,road_km_per_developed_km2=km/devarea,median_grid_road_km_per_developed_km2=np.nan,spearman_rho_road_density_vs_dev_share=np.nan))
 for size in [10000,2000]:
  cells=ras[size].merge(road_segments[geoid][1][size],on=['gx','gy'],how='left').fillna({'road_m':0})
  cells['area_km2']=cells.pixels*.0009; cells['dev_km2']=cells.developed_pixels*.0009; cells['road_km']=cells.road_m/1000
  cells['dev_share']=cells.developed_pixels/cells.pixels; cells['road_density']=cells.road_km/cells.area_km2
  dv=cells[cells.dev_km2>0]; rho=spearmanr(cells.dev_share,cells.road_density).statistic
  rows.append(dict(county=name,county_geoid=geoid,scale=f'{size//1000}km_grid',grid_size_m=size,grid_cells=len(cells),developed_grid_cells=len(dv),land_area_km2=cells.area_km2.sum(),developed_area_km2=cells.dev_km2.sum(),developed_share_pct=100*cells.dev_km2.sum()/cells.area_km2.sum(),road_length_km=cells.road_km.sum(),road_density_km_per_100km2=cells.road_km.sum()/cells.area_km2.sum()*100,road_km_per_developed_km2=cells.road_km.sum()/cells.dev_km2.sum(),median_grid_road_km_per_developed_km2=dv.road_km.div(dv.dev_km2).median(),spearman_rho_road_density_vs_dev_share=rho))
out=pd.DataFrame(rows)
out.to_csv(os.path.join(work,'road_development_sensitivity.csv'),index=False,float_format='%.6f')
print(out[['county','scale','grid_cells','developed_share_pct','road_length_km','road_km_per_developed_km2','median_grid_road_km_per_developed_km2','spearman_rho_road_density_vs_dev_share']].to_string(index=False))
