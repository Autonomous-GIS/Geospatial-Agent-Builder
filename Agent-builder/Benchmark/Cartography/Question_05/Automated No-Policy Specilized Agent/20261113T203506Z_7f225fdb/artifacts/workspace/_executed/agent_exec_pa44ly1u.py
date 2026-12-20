import os
from pathlib import Path
import geopandas as gpd, numpy as np
from shapely.ops import transform
from pyproj import Transformer
s=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'park_property_area_nta.gpkg')
tr=Transformer.from_crs(4326,2263,always_xy=True)
geom_area=np.array([transform(tr.transform,g).area for g in s.geometry])
# use nonzero fractions
valid=s.park_property_fraction>0
ratio_den=s.loc[valid,'park_property_m2']/s.loc[valid,'park_property_fraction']
print('shape_area / projected sqft median',np.median(s.shape_area.astype(float)/geom_area))
print('source fraction denominator / park m2 median',np.median(ratio_den/s.loc[valid,'park_property_m2']))
print('source frac denom vs projected area sqft median',np.median(ratio_den/geom_area[valid]))
print('m2/sqft factor',0.092903)
print('examples')
for i in list(s.index[:8]):
 print(s.loc[i,'ntaname'], 'shape_area',s.loc[i,'shape_area'],'geom_sqft',geom_area[i], 'park m2',s.loc[i,'park_property_m2'],'frac',s.loc[i,'park_property_fraction'],'implied denominator',s.loc[i,'park_property_m2']/s.loc[i,'park_property_fraction'] if s.loc[i,'park_property_fraction'] else None)
