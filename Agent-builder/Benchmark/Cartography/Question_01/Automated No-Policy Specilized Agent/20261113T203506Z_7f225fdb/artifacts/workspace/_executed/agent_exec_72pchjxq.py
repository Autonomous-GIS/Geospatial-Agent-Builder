import pyproj
from pyproj import Transformer
tr=Transformer.from_crs(4326,2263,always_xy=True)
print(tr.transform(-73.9,40.65))