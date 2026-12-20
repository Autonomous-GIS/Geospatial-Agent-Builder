import os, geopandas as gpd, pandas as pd, rasterio, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
print('versions',gpd.__version__,pd.__version__,rasterio.__version__)
for f in ['acs_pa.csv','county_population.csv']:
 df=pd.read_csv(D/f); print('\n',f,df.shape,df.dtypes.astype(str).to_dict()); print(df.head(4).to_string(index=False)); print('nulls',df.isna().sum().to_dict())
for f in ['tracts_pa.gpkg','counties.geojson']:
 x=gpd.read_file(D/f); print('\n',f,x.shape,'CRS',x.crs,'geom',x.geom_type.value_counts().to_dict(),'valid',x.geometry.is_valid.sum(), 'cols',x.columns.tolist()); print(x.drop(columns='geometry').head(3).to_string(index=False)); print('bounds',x.total_bounds)
with rasterio.open(D/'landcover_pa.tif') as r: print('\nraster',r.count,r.crs,r.bounds,r.res,r.width,r.height,r.nodata,r.dtypes, r.descriptions, r.tags())
