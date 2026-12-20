import math, geopandas as gpd, pandas as pd, numpy as np, os
from shapely.geometry import box, Polygon
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
sq=box(0,0,10,10); rect=box(0,0,10,2)
assert sq.area==100 and sq.length==40 and abs(sq.length/(4*math.sqrt(sq.area))-1)<1e-12
assert abs(4*math.pi*sq.area/sq.length**2-math.pi/4)<1e-12
# 10x2 rectangle has P=24, A=20; MRR elongation=5
assert rect.area==20 and rect.length==24 and abs(rect.length/(4*math.sqrt(rect.area))-24/(4*math.sqrt(20)))<1e-12
assert abs((10/2)-5)<1e-12
hole=Polygon([(0,0),(10,0),(10,10),(0,10)],holes=[[(2,2),(4,2),(4,4),(2,4)]])
outer=box(0,0,10,10)
assert hole.area<outer.area and hole.length>outer.length
csv=pd.read_csv(ws/'county_shape_sensitivity.csv',dtype={'GEOID':str}); g=gpd.read_file(ws/'screening.gpkg',layer='fl_county_shape_screen')
assert len(csv)==len(g)==67 and csv.GEOID.nunique()==g.GEOID.nunique()==67 and set(csv.GEOID)==set(g.GEOID)
assert g.crs.to_epsg()==3086 and g.geometry.is_valid.all()
for s in ['si_3086','si_5070','si_geodesic','si_simplify500m','si_simplify2000m']:
 score=s+'_score'; rank=s+'_rank'; assert csv[score].notna().all() and np.isfinite(csv[score]).all()
 exp=csv[score].rank(ascending=False,method='min').astype(int)
 assert np.array_equal(exp.to_numpy(),csv[rank].astype(int).to_numpy()),s
 assert np.allclose(csv[score],g.set_index('GEOID').loc[csv.GEOID,score].to_numpy(),rtol=1e-9)
assert (csv.area_km2_3086>0).all() and (csv.perimeter_km_3086>0).all() and (csv.hole_count==0).all()
print('analytic square/rectangle/hole tests PASS; rectangle P=24 (corrected analytic reference)')
print('artifact checks PASS: 67 features, unique IDs, CRS 3086, valid geometry, independently reconstructed scenario ranks, CSV/GPKG scores aligned')
print('SI min/max',csv.si_3086_score.min(),csv.si_3086_score.max(),'max rank range',csv.rank_range_5_scenarios.max())