import geopandas as gpd,pyproj,os,pathlib
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c=c[c.STATEFP=='53']; r=gpd.read_file(D/'roads_wa.gpkg',where="state_code = 'WA'",engine='fiona'); g=pyproj.Geod(ellps='GRS80')
print(g.geometry_length(r.geometry.iloc[0]), r.to_crs(5070).geometry.iloc[0].length)
# test intersection one county
inter=r.geometry.iloc[0].intersection(c.geometry.iloc[0]); print(inter.geom_type,g.geometry_length(inter))