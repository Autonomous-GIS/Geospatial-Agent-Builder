import pyproj
print(pyproj.__version__,pyproj.datadir.get_data_dir())
for epsg in [5070,32618,3857]:
 try:
  t=pyproj.Transformer.from_crs(4326,epsg,always_xy=True)
  print(epsg,t.transform(-77,42))
 except Exception as e: print('err',epsg,repr(e))