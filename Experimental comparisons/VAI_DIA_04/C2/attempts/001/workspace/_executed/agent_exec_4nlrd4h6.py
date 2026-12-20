from pyproj import CRS
for epsg in [26918,2271,2272]:
 c=CRS.from_epsg(epsg)
 print(epsg,c.name,'unit',c.axis_info[0].unit_name,c.axis_info[0].unit_conversion_factor,'area',c.area_of_use.name if c.area_of_use else None, c.area_of_use.bounds if c.area_of_use else None)
