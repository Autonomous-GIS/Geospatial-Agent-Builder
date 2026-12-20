from pyproj import CRS
for e in (3086,5070):
 c=CRS.from_epsg(e);print(e,c.name,c.axis_info[0].unit_name,c.coordinate_operation.method_name if c.coordinate_operation else None)
