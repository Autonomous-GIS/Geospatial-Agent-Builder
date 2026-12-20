import geopandas as gpd, os, pathlib, pandas as pd
r=gpd.read_file(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'roads_az.gpkg',engine='pyogrio').to_crs('EPSG:5070')
r['miles']=r.geometry.length/1609.344
print(r.groupby('MTFCC').agg(features=('MTFCC','size'),miles=('miles','sum')).sort_values('miles',ascending=False).round(2).to_string())
