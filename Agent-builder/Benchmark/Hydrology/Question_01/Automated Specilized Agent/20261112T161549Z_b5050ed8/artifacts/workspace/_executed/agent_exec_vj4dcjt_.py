import pyproj, rasterio, geopandas as gpd
from pathlib import Path
from shapely.ops import transform
D=Path(__import__('os').environ['AGENT_DATA_DIR'])
tr=pyproj.Transformer.from_crs('EPSG:26918','EPSG:4326',always_xy=True)
with rasterio.open(D/'H01_lancaster_dem.tif') as ds:
 b=ds.bounds
 print('dem geographic corners', [tr.transform(b.left,b.bottom),tr.transform(b.right,b.top)])
 g=gpd.read_file(D/'H02_regional.gpkg')
 pt=gpd.read_file(D/'conestoga_outlet.gpkg')
 print('pt in DEM px',ds.index(*pyproj.Transformer.from_crs('EPSG:4326','EPSG:26918',always_xy=True).transform(*pt.geometry.iloc[0].coords[0])))
 # reproject relevant huc union and compare DEM boundary
 h=g[g.huc12.notna()].copy()
 target='020503061107'; upstream={target}
 while True:
  new=set(h.loc[h.tohuc.isin(upstream),'huc12'])
  if new<=upstream:break
  upstream |= new
 u=h[h.huc12.isin(upstream)].to_crs('EPSG:26918')
 from shapely.geometry import box
 dembox=box(b.left,b.bottom,b.right,b.top)
 print('units',len(u),'union sqkm',u.geometry.union_all().area/1e6)
 print('outside DEM fraction area',u.geometry.union_all().difference(dembox).area/u.geometry.union_all().area)
 print('unit coverage by DEM bbox areas',u.geometry.intersection(dembox).area.sum()/u.geometry.area.sum())
 print('upstream bbox projected',u.total_bounds, 'dem',b)
