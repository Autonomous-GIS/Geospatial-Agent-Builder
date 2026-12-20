import os,rasterio,geopandas as gpd, fiona
base=os.environ['AGENT_DATA_DIR'];p=os.path.join(base,'landcover_pa.tif')
with rasterio.open(p) as ds:
 print(ds.crs,ds.bounds,ds.res,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.tags(), ds.profile)
 print('band tags',ds.tags(1))
# County target
c=gpd.read_file(os.path.join(base,'counties.geojson'))
print(c[c.GEOID=='42027'][['GEOID','NAME','geometry']].to_string(index=False))
r=gpd.read_file(os.path.join(base,'roads_pa.gpkg'))
print('road count',len(r),'MTFCC counts',r.MTFCC.value_counts().head(15).to_dict())
print('targets',r[r.MTFCC.isin(['S1100','S1200'])].MTFCC.value_counts().to_dict())
