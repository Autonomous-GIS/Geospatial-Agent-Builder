import geopandas as gpd, rasterio, os
p=os.environ['AGENT_DATA_DIR']
print('versions',gpd.__version__,rasterio.__version__)
roads=gpd.read_file(p+'/roads_az.gpkg'); counties=gpd.read_file(p+'/counties.geojson')
print('roads',len(roads), roads.crs, roads.geom_type.value_counts().to_dict(), roads.columns.tolist())
print(roads.head(3).to_string())
print('county',len(counties),counties.crs,counties.columns.tolist());print(counties[counties.astype(str).apply(lambda col:col.str.contains('Maricopa|Coconino',case=False,na=False)).any(axis=1)].to_string(index=False))
with rasterio.open(p+'/landcover_az.tif') as s:
 print('raster',s.crs,s.width,s.height,s.count,s.dtypes,s.nodata,s.transform,s.bounds)
 print('tags',s.tags()); print('band tags',s.tags(1))
 print('overview',s.overviews(1))