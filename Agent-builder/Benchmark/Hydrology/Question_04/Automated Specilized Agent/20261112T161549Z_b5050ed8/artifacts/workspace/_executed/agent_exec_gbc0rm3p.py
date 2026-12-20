import os, rasterio, numpy as np, geopandas as gpd, pandas as pd, pyproj
from rasterio.features import shapes
from shapely.geometry import shape
from shapely.ops import unary_union
ws=os.environ['AGENT_WORKSPACE']; base=os.environ['AGENT_DATA_DIR']
with rasterio.open(ws+'/dem_basin.tif') as ds:
 x=ds.read(1); print('basin raster',ds.crs,ds.shape,ds.transform,ds.nodata,np.unique(x,return_counts=True)[:])
 mask=(x!=ds.nodata) if ds.nodata is not None else (x>0)
 print('positive count',int((x>0).sum()),'nonzero unique',np.unique(x[x>0])[:20], 'area sqkm',int((x>0).sum())*abs(ds.transform.a*ds.transform.e)/1e6)
 print('bounds of pos',np.where(x>0)[1].min(),np.where(x>0)[1].max(),np.where(x>0)[0].min(),np.where(x>0)[0].max())
basin= gpd.GeoDataFrame(geometry=[shape(g) for g,v in shapes(x.astype('int16'),mask=x>0,transform=ds.transform) if v>0],crs=ds.crs)
print('polygon count',len(basin),'area km2',basin.geometry.area.sum()/1e6,'area mi2',basin.geometry.area.sum()/2_589_988.110336)
# output basin polygon via dissolving
bas=unary_union(basin.geometry)
# compare overlays each file targeted row containing outlet + shape areas and intersections
p=gpd.read_file(base+'/conestoga_outlet.gpkg').to_crs(ds.crs).geometry.iloc[0]
print('outlet transformed',p.wkt,'point in basin',bas.covers(p))
for fn in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 x=gpd.read_file(base+'/'+fn).to_crs(ds.crs)
 candidates=x[x.geometry.covers(p)]
 print('\n',fn,'cover names',candidates[['objectid','name','areaacres','areasqkm','source_layer']].to_dict('records'))
 for idx,row in candidates.iterrows():
  g=row.geometry
  print(row['name'],'ref area km2',g.area/1e6,'DEM inside ref',bas.intersection(g).area/1e6,'DEM% covered',bas.intersection(g).area/bas.area*100,'ref covered by DEM',bas.intersection(g).area/g.area*100,'IoU',bas.intersection(g).area/bas.union(g).area)
 # candidate nearest listed polygon to candidate complete watershed? list overlapping by fraction and name
 vals=[]
 for idx,row in x.iterrows():
  inter=bas.intersection(row.geometry).area
  if inter>1e5: vals.append((inter/1e6,inter/bas.area*100,row.get('objectid'),row.get('name'),row.get('source_layer')))
 print('largest polygon overlaps (km2, basin overlap%, id,name,layer)',sorted(vals,reverse=True)[:12])
# outlet nearest raster cell in acc and basin raster
with rasterio.open(ws+'/dem_accumulation.tif') as ds:
 acc=ds.read(1); row,col=ds.index(p.x,p.y)
 print('grid outlet index',row,col,'acc at point',acc[row,col], 'basin at cell',x.geometry.iloc[0].bounds)
 for rad in [1,2,5,10,20]:
  sub=acc[max(0,row-rad):row+rad+1,max(0,col-rad):col+rad+1]; print('maxacc radius',rad,float(np.nanmax(sub)))
