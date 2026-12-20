import geopandas as gpd, pathlib, os
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); crs='EPSG:26918'
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads',columns=['county_geoid']); r=r[r.county_geoid=='42027'].to_crs(crs)
c=gpd.read_file(root/'counties.geojson'); c=c[c.GEOID.astype(str)=='42027'].to_crs(crs)
inter=r.geometry.intersection(c.geometry.iloc[0]); print('county overlay length km',inter.length.sum()/1000,'source',r.length.sum()/1000,'outside km',r.length.sum()/1000-inter.length.sum()/1000,'features outside positive',int(((r.length-inter.length)>0.01).sum()),'max outside m',(r.length-inter.length).max())