import os, geopandas as gpd, fiona, rasterio, glob
from shapely.geometry import Point
base=os.environ['AGENT_DATA_DIR']
for name in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 x=gpd.read_file(os.path.join(base,name))
 print('\n',name,'rows',len(x),'cols',list(x.columns))
 print('loaddates',x['loaddate'].unique(),'layers',x.source_layer.value_counts().to_dict(),'huc8',len(x.huc8.unique()),'null huc12',x.huc12.isna().sum())
 print('sample relevant')
 print(x[['objectid','huc8','name','areaacres','areasqkm','shape_Area','source_layer']].sort_values('huc8').to_string(index=False))
 print('total reported areas km2',x.areasqkm.sum(),'geom area EPSG5070',x.to_crs(5070).geometry.area.sum()/1e6)
pt=gpd.read_file(os.path.join(base,'conestoga_outlet.gpkg'))
print('\nOUTLET',len(pt),pt.crs,pt.geom_type.tolist(),pt.total_bounds.tolist(),pt.drop(columns='geometry').to_string(index=False))
for f in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 x=gpd.read_file(os.path.join(base,f)).to_crs(pt.crs)
 print(f,'containing',x.loc[x.geometry.covers(pt.geometry.iloc[0]),['objectid','huc8','name','areasqkm','source_layer']].to_dict('records'))
with rasterio.open(os.path.join(base,'H01_lancaster_dem.tif')) as d: print('\nDEM',d.crs,d.width,d.height,d.res,d.bounds,d.nodata,d.dtypes,d.tags())