from pyproj import Proj
p=Proj('EPSG:32610')
for lon,lat in [(-122.4765,47.186),(-121.4313,47.186),(-122.4765,47.772),(-121.4313,47.772),(-122,47.5)]:
 f=p.get_factors(lon,lat)
 print(lon,lat,round(f.meridional_scale,8),round(f.parallel_scale,8),round(f.areal_scale,8))