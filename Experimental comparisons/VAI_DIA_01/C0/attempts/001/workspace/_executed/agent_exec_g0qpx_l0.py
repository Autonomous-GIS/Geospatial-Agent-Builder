import rasterio, numpy as np, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']+'/landcover_wa.tif'
with rasterio.open(p) as r:
 a=r.read(1)
 vals,c=np.unique(a,return_counts=True);print(list(zip(vals.tolist(),c.tolist())))
g=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/counties.geojson'); row=g[g.NAME.str.lower()=='king'];print(row[['NAME','GEOID','CENSUSAREA']].to_dict('records'));print(row.geometry.iloc[0].geom_type,row.geometry.iloc[0].bounds)
