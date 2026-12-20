import os, json
from pathlib import Path
import geopandas as gpd, fiona
from shapely.ops import unary_union
from pyproj import Transformer, CRS
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
files=['ida_2021_lancaster_footprint.gpkg','ida_boundary_sensitivity.gpkg','lancaster_2020_population_tracts.gpkg','schools_lancaster_2021.gpkg']
for name in files:
 g=gpd.read_file(base/name)
 print(name,'crs',g.crs,'bounds',g.total_bounds,'n',len(g),'invalid',int((~g.is_valid).sum()))
 h=g.to_crs('EPSG:26918')
 print('  projected bounds',h.total_bounds,'first xy',h.geometry.iloc[0].representative_point().coords[0])
# Inspect comparison GPKG + outputs
f=ws/'flood_zone_comparison.gpkg'
print('out layers',fiona.listlayers(f))
out=gpd.read_file(f)
print('out crs',out.crs,'zone names',out.zone.tolist(),'bounds',out.total_bounds,'valid',out.is_valid.tolist())
print('summary',json.loads((ws/'exposure_comparison_summary.json').read_text()))
print('CSV head')
import pandas as pd
D=pd.read_csv(ws/'tract_exposure_comparison.csv')
print(D.sort_values('sensitivity_estimated_population',ascending=False).head(6).to_string(index=False))
