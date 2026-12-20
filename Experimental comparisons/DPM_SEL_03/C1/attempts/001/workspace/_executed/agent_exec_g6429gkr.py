import geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']; rpath=os.path.join(p,'roads_pa.gpkg'); r=gpd.read_file(rpath, rows=5)
print(r.crs, r.columns.tolist(),r.dtypes.astype(str).to_dict()); print(r.to_string(index=False))
c=gpd.read_file(os.path.join(p,'counties.geojson'),where="STATEFP='42' AND NAME='Centre'")
print('target',len(c),c[['GEOID','STATEFP','COUNTYFP','NAME']].to_dict('records'))