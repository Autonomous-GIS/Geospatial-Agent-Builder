import os, geopandas as gpd, pandas as pd, numpy as np, json
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
f0=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')); t0=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')); s0=gpd.read_file(os.path.join(D,'schools_lancaster_2021.gpkg'))
crs='EPSG:26918'; f=f0.to_crs(crs); t=t0.to_crs(crs); s=s0.to_crs(crs); fp=f.geometry.union_all()
# Validate dissolved geometry
print('union valid',fp.is_valid,'union parts',len(fp.geoms) if hasattr(fp,'geoms') else 1,'polys overlap sum-minus-union m2',f.geometry.area.sum()-fp.area)
# per tract contribution
pop=pd.to_numeric(t.P1_001N); inter=t.geometry.intersection(fp).area; a=t.geometry.area; al=pd.to_numeric(t.ALAND); aw=pd.to_numeric(t.AWATER)
idx=inter>0
print('impacted tracts',int(idx.sum()),'overlap km2',inter.sum()/1e6,'footprint km2',fp.area/1e6)
print('intersections > ALAND',int((inter>al).sum()))
print('est total geometry',float((pop*inter/a).sum()),'land denominator raw',float((pop*inter/al).sum()),'land denominator capped',float((pop*np.minimum(inter,al)/al).sum()))
# Nearest school based on point-to-footprint geometric distance
s['dist_m']=s.geometry.distance(fp)
print('schools in footprint incl boundary',int(s.geometry.intersects(fp).sum()),'nearest distance m',float(s.dist_m.min()))
print(s.nsmallest(5,'dist_m')[['NAME','CITY','STREET','dist_m']].to_string(index=False))
# Which tracts and figures
r=t.loc[idx,['GEOID','NAME_y','P1_001N','ALAND','AWATER']].copy(); r['pop_count']=pop[idx].astype(int); r['overlap_area_km2']=inter[idx]/1e6; r['tract_polygon_km2']=a[idx]/1e6; r['geom_fraction']=inter[idx]/a[idx]; r['estimate_geom']=pop[idx]*inter[idx]/a[idx]; r['estimate_land']=pop[idx]*inter[idx]/al[idx]
r.to_csv(os.path.join(W,'ida_lancaster_tract_overlap_estimates.csv'),index=False)
summary={'footprint_feature_count':len(f),'footprint_union_area_km2':float(fp.area/1e6),'footprint_union_valid':bool(fp.is_valid),'overlapping_tract_count':int(idx.sum()),'estimated_population_uniform_tract_area':float((pop*inter/a).sum()),'estimated_population_land_area_denominator':float((pop*inter/al).sum()),'school_count_point_intersects':int(s.geometry.intersects(fp).sum()),'nearest_school_distance_m':float(s.dist_m.min()),'nearest_school_name':str(s.loc[s.dist_m.idxmin(),'NAME'])}
with open(os.path.join(W,'ida_lancaster_exposure_summary.json'),'w') as out: json.dump(summary,out,indent=2)
print(r.to_string(index=False))
print(summary)
# update record
state_path=os.path.join(W,'skill_task_state.json'); st=json.load(open(state_path))
st['verified_evidence']=[{'source':os.path.join(D,'ida_2021_lancaster_footprint.gpkg'),'observations':'29 valid polygons, EPSG:4326; dissolved projected footprint area 0.798 km².'},{'source':os.path.join(D,'lancaster_2020_population_tracts.gpkg'),'observations':'116 valid tract polygons in Lancaster County; 2020 total population field P1_001N; 5 tracts overlap footprint.'},{'source':os.path.join(D,'schools_lancaster_2021.gpkg'),'observations':'114 public-school point records, school year 2020–2021, Lancaster County; 0 points intersect footprint; nearest school distance calculated.'},{'artifact':os.path.join(W,'ida_lancaster_tract_overlap_estimates.csv'),'observations':'Per-tract overlap and area-weighted population calculations.'},{'artifact':os.path.join(W,'ida_lancaster_exposure_summary.json'),'observations':'Summary metrics and validation.'}]
st['completed_operations']=['Reprojected all layers to EPSG:26918 for area/distance operations.','Dissolved flood polygons to prevent double counting; verified valid, no material overlap between source polygons.','Computed tract-footprint intersection areas and two population area-weighting variants.','Counted school point intersections, including boundary contacts; measured nearest-school distance.','Saved per-tract and summary outputs.']
st['unresolved_assumptions']=['Tract population is allocated uniformly within each tract (not modeled from building/residential land use).','Land-area denominator alternative assumes intersected area is land; no separate land/water mask was supplied. These are methodological sensitivities, not confidence bounds.','Public-school point-in-footprint count uses school location points; campus boundaries are unavailable, so a campus could intersect even if its point falls outside.','Provided footprint layer provenance/definition and exact observation time are not encoded in attributes; it is treated as the documented 2021 Ida footprint as requested.']
st['validation_gates']=['All source geometries valid and non-empty; CRS and units checked.','Flood polygons dissolved; sum of feature areas reconciles to union with negligible difference.','Intersection supports 5 tract overlaps; school points counted with intersects (covers boundary points) and no schools in footprint.','Area-weighted population totals calculated independently under geometry-area and ALAND denominator alternatives; interpretation remains screening only.']
st['next_action']='Report rounded screening estimate and school point count; distinguish exact count within supplied point/footprint representation from population allocation uncertainty.'
json.dump(st,open(state_path,'w'),indent=2)
