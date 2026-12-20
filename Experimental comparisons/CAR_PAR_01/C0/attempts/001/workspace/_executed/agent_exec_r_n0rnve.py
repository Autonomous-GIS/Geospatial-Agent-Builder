import os, rasterio, json, geopandas as gpd
root=os.environ['AGENT_DATA_DIR']
r=rasterio.open(root+'/elevation_az.tif')
print(r.profile)
print('bounds',r.bounds,'crs',r.crs,'nodata',r.nodata)
print('county bytes',os.path.getsize(root+'/counties.geojson'))
with open(root+'/counties.geojson') as f: j=json.load(f)
print(j.keys(),len(j.get('features',[])))
print(j['features'][0]['properties'])
