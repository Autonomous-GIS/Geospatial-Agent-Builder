import geopandas as gpd, pandas as pd, os, numpy as np, json
b=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
t=gpd.read_file(os.path.join(b,'lancaster_2020_population_tracts.gpkg')); f=gpd.read_file(os.path.join(b,'ida_2021_lancaster_footprint.gpkg'))
t['population']=pd.to_numeric(t['P1_001N'],errors='coerce')
T=t.to_crs(26918).copy(); F=f.to_crs(26918).copy()
union=F.geometry.union_all(); raw_area=F.geometry.area.sum()
T['tract_area_m2']=T.geometry.area; T['intersect_area_m2']=T.geometry.intersection(union).area
T['fraction']=T.intersect_area_m2/T.tract_area_m2
T['area_weighted_exposed']=T.population*T.fraction
T['land_area_weighted_exposed']=T.population*T.intersect_area_m2/T.ALAND
x=T[T.intersect_area_m2>0].copy()
print('population',int(T.population.sum()),'union footprint km2',union.area/1e6,'sum feature areas km2',raw_area/1e6,'overlap inflation',raw_area-union.area)
print('geom estimate',x.area_weighted_exposed.sum(),'land denominator est',x.land_area_weighted_exposed.sum())
print('intersection',x.intersect_area_m2.sum()/1e6,'affected tracts',len(x))
print('planar bounds projected footprint',F.total_bounds)
print('detail')
print(x[['GEOID','NAMELSAD','population','tract_area_m2','intersect_area_m2','fraction','area_weighted_exposed','land_area_weighted_exposed']].to_string(index=False))
print('checks', {'all_valid':bool(t.geometry.is_valid.all() and f.geometry.is_valid.all()),'all_pop_numeric':bool(T.population.notna().all()),'overlap_nonnegative':bool((T.intersect_area_m2>=0).all()),'tract fraction max':float(T.fraction.max()),'area sum finite':bool(np.isfinite(T.tract_area_m2).all())})
