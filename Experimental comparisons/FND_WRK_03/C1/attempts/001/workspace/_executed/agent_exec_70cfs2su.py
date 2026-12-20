import os, pandas as pd, geopandas as gpd, rasterio
D=os.environ['AGENT_DATA_DIR']
for f in ['acs_pa.csv','county_population.csv']:
 p=os.path.join(D,f); x=pd.read_csv(p,nrows=5); print('\n',f, x.columns.tolist(), '\n',x.to_string(index=False))
for f in ['tracts_pa.gpkg','counties.geojson']:
 g=gpd.read_file(os.path.join(D,f)); print('\n',f, len(g),g.crs,g.geom_type.value_counts().to_dict(),g.columns.tolist()); print(g.drop(columns='geometry').head(3).to_string(index=False)); print('invalid',(~g.geometry.is_valid).sum(),'empty',g.geometry.is_empty.sum())
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as r: print('\nraster',r.count,r.crs,r.transform,r.width,r.height,r.dtypes,r.nodata,r.bounds); print(r.descriptions, r.tags())