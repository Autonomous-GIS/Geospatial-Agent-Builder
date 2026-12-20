import geopandas as gpd, os, importlib.util, time
base=os.environ['AGENT_DATA_DIR']; county=gpd.read_file(base+'/counties.geojson',where="GEOID='42027'").to_crs(4326)
print('pyogrio',importlib.util.find_spec('pyogrio'))
t=time.time()
roads=gpd.read_file(base+'/roads_pa.gpkg',mask=county.geometry.iloc[0])
print(roads.shape, roads.columns.tolist(), roads.crs,'sec',time.time()-t)
print(roads.head(3).drop(columns='geometry').to_string(index=False))