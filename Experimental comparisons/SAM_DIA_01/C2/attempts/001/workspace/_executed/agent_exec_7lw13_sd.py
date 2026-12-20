import geopandas as gpd, pathlib, os, json
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['roads_pa.gpkg','tracts_pa.gpkg']:
    print('\n',fn)
    import pyogrio
    print(pyogrio.list_layers(root/fn))
    for lyr in pyogrio.list_layers(root/fn)[:,0]:
        info=pyogrio.read_info(root/fn,layer=lyr)
        print({k:info.get(k) for k in ['layer_name','crs','total_bounds','features','geometry_type','fields','dtypes']})
print('\ncounty')
c=gpd.read_file(root/'counties.geojson')
print(c.shape,c.crs,c.columns.tolist(),c.head(2).to_string(),c.total_bounds)
