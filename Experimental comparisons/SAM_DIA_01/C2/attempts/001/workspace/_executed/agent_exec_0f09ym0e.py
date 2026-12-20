from pyproj import CRS
for code in [2271,32128,2272,32129,26918,5070]:
 try:
  c=CRS.from_epsg(code)
  print(code,c.name,[(a.name,a.unit_name) for a in c.axis_info],c.area_of_use.name,c.area_of_use.bounds)
 except Exception as e: print(e)
