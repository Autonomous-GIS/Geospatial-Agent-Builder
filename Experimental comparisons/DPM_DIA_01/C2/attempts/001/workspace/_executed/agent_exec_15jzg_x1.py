import pyogrio, os, pathlib, geopandas as gpd
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
p=root/'roads_wa.gpkg'
info=pyogrio.read_info(p,layer='roads')
for k in ['layer_name','crs','encoding','fields','dtypes','geometry_type','features','total_bounds','fid_column','geometry_name']:
 print(k,info.get(k))
c=gpd.read_file(root/'counties.geojson')
k=c[c.GEOID.astype(str)=='53033']
print('King rows',len(k),'bounds',k.total_bounds,'area',k.to_crs(3857).area.sum()/1e6)
