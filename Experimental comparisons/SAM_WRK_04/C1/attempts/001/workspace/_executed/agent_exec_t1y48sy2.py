import rasterio, os, geopandas as gpd, numpy as np
D=os.environ['AGENT_DATA_DIR']; r=rasterio.open(os.path.join(D,'landcover_pa.tif'))
print(r.crs,r.width,r.height,r.count,r.dtypes,r.nodata,r.bounds,r.res)
print('tags',r.tags()); print('band tags',r.tags(1)); print('mask flags',r.mask_flag_enums)
c=gpd.read_file(os.path.join(D,'counties.geojson')); print(c[c.NAME.str.contains('Centre',case=False)][['GEOID','NAME','CENSUSAREA']].to_string(index=False))
roads=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),where="county_geoid='42027'")
print('roads filtered',roads.shape);print(roads.MTFCC.value_counts().head(15).to_string());
print(roads[roads.MTFCC.isin(['S1100','S1200'])].shape)
