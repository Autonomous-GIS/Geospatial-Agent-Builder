import geopandas as gpd, os, json, numpy as np
from shapely.ops import unary_union
base=os.environ['AGENT_DATA_DIR']; work=os.environ['AGENT_WORKSPACE']
f=gpd.read_file(os.path.join(base,'ida_2021_lancaster_footprint.gpkg'))
t=gpd.read_file(os.path.join(base,'lancaster_2020_population_tracts.gpkg'))
s=gpd.read_file(os.path.join(base,'schools_lancaster_2021.gpkg'))
# EPSG 26918, suitable local projected CRS for area
F=f.to_crs(26918).geometry.union_all()
tm=t.to_crs(26918).copy(); tm['tract_area_m2']=tm.geometry.area
# intersect each tract with dissolved flood footprint; ensure real overlap
ints=tm.geometry.intersection(F).area
tm['int_m2']=ints; tm['population']=tm.P1_001N.astype(float)
tm['pop_est']=tm.population * tm.int_m2/tm.tract_area_m2
hit=tm[tm.int_m2>0]
sm=s.to_crs(26918)
inside=sm.geometry.intersects(F)
print('footprint polygons',len(f),'dissolved footprint area km2',F.area/1e6,'acres',F.area/4046.8564224)
print('tracts intersected',len(hit),'tract total pop',hit.population.sum(),'area-weighted residents',hit.pop_est.sum())
print('schools inside',int(inside.sum()),'names',sm.loc[inside,'NAME'].tolist())
print('schools near/boundary distances',sm.loc[sm.geometry.distance(F)<50,['NAME']].assign(dist_m=sm.loc[sm.geometry.distance(F)<50].geometry.distance(F).values).to_string(index=False))
print('intersect detail')
print(hit[['GEOID','P1_001N','int_m2','tract_area_m2','pop_est']].to_string(index=False))
# write reproducibility state
state={'objective':'Estimate residents and 2021 public schools within documented 2021 Ida flood footprint in Lancaster study area.', 'definitions':{'residents':'2020 census tract population allocated uniformly by tract land/polygon area to footprint; screening estimate, not individually located population','schools':'2020-2021 school location points intersecting footprint polygon; public school inventory dataset'},'method':'Project inputs to EPSG:26918; dissolve footprint; intersect footprint with 2020 census tract polygons and area-weight P1_001N; point-in-polygon test for school locations.', 'inputs':[{'file':'ida_2021_lancaster_footprint.gpkg','date':'2021 event footprint; source details not present in attributes inspected','crs':'EPSG:4326'},{'file':'lancaster_2020_population_tracts.gpkg','date':'2020','population_field':'P1_001N','crs':'EPSG:4269'},{'file':'schools_lancaster_2021.gpkg','date':'school year 2020-2021','geometry':'point','crs':'EPSG:4269'}], 'results':{'footprint_area_km2':F.area/1e6,'intersected_tracts':len(hit),'area_weighted_population_estimate':float(hit.pop_est.sum()),'schools_inside':int(inside.sum()),'school_names':sm.loc[inside,'NAME'].tolist()},'assumptions':['uniform resident distribution within each census tract','tract polygon area used as allocation denominator; small water areas are included','school point location represents school presence; count is not enrollment','boundary-touching school points counted as intersecting'], 'validation':['projected-area computation in local UTM zone 18N','input feature counts and CRS checked','school list manually retained for traceability'], 'unresolved':['source/validation metadata for mapped flood footprint not encoded in file','population distribution within tracts unknown','no school enrollment or building footprint data'], 'next_action':'Report rounded screening estimates with qualifications.'}
with open(os.path.join(work,'skill_task_state.json'),'w') as x: json.dump(state,x,indent=2)
print('state',os.path.join(work,'skill_task_state.json'))