import geopandas as gpd, rasterio, os
r=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(r+'/counties.geojson'); print(c.columns); print(c[c.GEOID.astype(str).str.startswith('04')][['GEOID','NAME','STATEFP']].head(20));
with rasterio.open(r+'/landcover_az.tif') as ds: print(ds.crs,ds.bounds,ds.shape,ds.transform,ds.nodata,ds.count,ds.dtypes)
rd=gpd.read_file(r+'/roads_az.gpkg',rows=3); print(rd.crs, rd.columns,rd.head().drop(columns='geometry').to_string())