import rasterio, geopandas as gpd, os, numpy as np
from rasterio.mask import mask
from shapely.geometry import shape
from rasterio.warp import transform_geom
base=os.environ['AGENT_DATA_DIR']
r=rasterio.open(os.path.join(base,'landcover_pa.tif'))
gdf=gpd.read_file(os.path.join(base,'counties.geojson'))
ct=gdf[gdf.NAME=='Centre'].iloc[0]
geom=transform_geom('EPSG:4326',r.crs,ct.geometry.__geo_interface__)
a,tr=mask(r,[geom],crop=True,filled=False)
v=a[0].compressed()
print('window',a.shape,tr,'valid',len(v),'unique',dict(zip(*np.unique(v,return_counts=True))))
print('coverage sqkm',len(v)*900/1e6)
print('county geom area sqkm',ct.to_crs(5070).area.iloc[0]/1e6)