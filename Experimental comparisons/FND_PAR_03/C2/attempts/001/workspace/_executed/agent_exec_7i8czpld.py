import math, geopandas as gpd, pandas as pd, numpy as np, shapely, os
from shapely.geometry import box, Polygon, MultiPolygon
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
# Analytic checks for formulas, including hole boundary semantics.
sq=box(0,0,10,10); rect=box(0,0,10,2)
assert sq.area==100 and sq.length==40 and abs(sq.length/(4*math.sqrt(sq.area))-1)<1e-12
assert abs(4*math.pi*sq.area/sq.length**2-math.pi/4)<1e-12
assert abs(rect.length/(4*math.sqrt(rect.area))-12/(4*math.sqrt(20)))<1e-12
assert abs(rect.minimum_rotated_rectangle.length)>0
hole=Polygon([(0,0),(10,0),(10,10),(0,10)],holes=[[(2,2),(4,2),(4,4),(2,4)]])
outer=box(0,0,10,10)
assert hole.area<outer.area and hole.length>outer.length
# Sensitivity artifacts and feature output checks
csv=pd.read_csv(ws/'county_shape_sensitivity.csv',dtype={'GEOID':str})
g=gpd.read_file(ws/'screening.gpkg',layer='fl_county_shape_screen')
assert len(csv)==len(g)==67 and csv.GEOID.nunique()==g.GEOID.nunique()==67
assert set(csv.GEOID)==set(g.GEOID)
assert g.crs.to_epsg()==3086 and g.geometry.is_valid.all()
scenario=['si_3086','si_5070','si_geodesic','si_simplify500m','si_simplify2000m']
for s in scenario:
 score=s+'_score'; rank=s+'_rank'
 assert csv[score].notna().all() and np.isfinite(csv[score]).all()
 expected=csv[score].rank(ascending=False,method='min').astype(int)
 assert np.array_equal(expected.to_numpy(),csv[rank].astype(int).to_numpy()),s
 assert np.allclose(csv[score],g.set_index('GEOID').loc[csv.GEOID,score].to_numpy(),rtol=1e-9)
assert (csv['area_km2_3086']>0).all() and (csv['perimeter_km_3086']>0).all()
assert csv['component_count'].sum()>=67 and (csv['hole_count']==0).all()
print('analytic geometry tests: square/rectangle/hole PASS')
print('artifact checks: rows, IDs, CRS, validity, ranks, CSV/GPKG values PASS')
print('SI range',csv.si_3086_score.min(),csv.si_3086_score.max(),'rank ranges',csv.rank_range_5_scenarios.min(),csv.rank_range_5_scenarios.max())
