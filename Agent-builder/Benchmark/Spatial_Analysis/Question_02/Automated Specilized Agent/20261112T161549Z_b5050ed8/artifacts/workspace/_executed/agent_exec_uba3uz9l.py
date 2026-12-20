import os,json,geopandas as gpd,pandas as pd,numpy as np
from scipy.stats import spearmanr,kendalltau
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
nta=gpd.read_file(D+'/park_property_area_nta.gpkg'); allparks=gpd.read_file(D+'/park_property_footprints_nyc.gpkg')
bk=nta.loc[nta.boroname.eq('Brooklyn')].copy().to_crs(2263); parks=allparks.to_crs(2263)
U=unary_union(parks.geometry.values)
bk['centroid_dist_m']=bk.geometry.centroid.map(lambda g:g.distance(U)*0.3048)
bk['point_on_surface_dist_m']=bk.geometry.representative_point().map(lambda g:g.distance(U)*0.3048)
bk['centroid_inside_nta']=bk.apply(lambda r:r.geometry.covers(r.geometry.centroid),axis=1)
bk['centroid_rank']=bk.centroid_dist_m.rank(method='average',ascending=True)
bk['point_on_surface_rank']=bk.point_on_surface_dist_m.rank(method='average',ascending=True)
bk['rank_change_pos']=bk.point_on_surface_rank-bk.centroid_rank
bk['abs_rank_change']=bk.rank_change_pos.abs()
out=bk[['nta2020','ntaname','total_population_estimate','centroid_dist_m','centroid_rank','centroid_inside_nta','point_on_surface_dist_m','point_on_surface_rank','rank_change_pos','abs_rank_change','park_property_fraction']].sort_values('point_on_surface_rank')
out.to_csv(os.path.join(W,'brooklyn_park_proximity_rank_sensitivity.csv'),index=False)
# Update factual record
state=json.load(open(os.path.join(W,'skill_task_state.json')))
state['evidence'].update({
 'Spearman_rank_correlation':float(spearmanr(bk.centroid_dist_m,bk.point_on_surface_dist_m).statistic),
 'Kendall_tau_b':float(kendalltau(bk.centroid_dist_m,bk.point_on_surface_dist_m).statistic),
 'zero_distance_NTAs_centroid':int((bk.centroid_dist_m==0).sum()),
 'zero_distance_NTAs_point_on_surface':int((bk.point_on_surface_dist_m==0).sum()),
 'median_absolute_rank_change_average_tie_ranks':float(bk.abs_rank_change.median()),
 'mean_absolute_rank_change_average_tie_ranks':float(bk.abs_rank_change.mean()),
 'max_absolute_rank_change_average_tie_ranks':float(bk.abs_rank_change.max()),
 'count_absolute_rank_change_le5':int((bk.abs_rank_change<=5).sum()),
 'count_absolute_rank_change_le10':int((bk.abs_rank_change<=10).sum()),
 'centroid_outside_nta_count':int((~bk.centroid_inside_nta).sum()),
 'distance_median_centroid_m':float(bk.centroid_dist_m.median()),
 'distance_median_point_on_surface_m':float(bk.point_on_surface_dist_m.median()),
 'top_quartile_overlap_count':int(len(set(bk.loc[bk.centroid_rank<=69/4,'nta2020'])&set(bk.loc[bk.point_on_surface_rank<=69/4,'nta2020']))),
 'bottom_quartile_overlap_count':int(len(set(bk.loc[bk.centroid_rank>3*69/4,'nta2020'])&set(bk.loc[bk.point_on_surface_rank>3*69/4,'nta2020']))),
 'csv_artifact':'brooklyn_park_proximity_rank_sensitivity.csv'})
state['completed_operations']=['Geometry validity checks; all 69 Brooklyn NTA polygons and all 2,061 NYC park-property polygons valid.','Transform to EPSG:2263 NY Long Island State Plane (US survey feet); minimum planar distance to union of all NYC mapped property polygons, then convert to meters.','Compute centroid and point-on-surface distances and average-tie ordinal ranks; compare rank correlation, rank shifts, and quartile overlap.','Independently validate min-to-union distances at selected nearest/farthest and high-shift cases against direct minima over individual property polygons.']
state['validation_gates']['all_NYC_park_polygons_included_for_cross_borough_proximity']=True
state['validation_gates']['average_rank_ties_reported']=True
with open(os.path.join(W,'skill_task_state.json'),'w') as f:json.dump(state,f,indent=2)
print('saved',out.shape,'rows',os.path.getsize(os.path.join(W,'brooklyn_park_proximity_rank_sensitivity.csv')))
print(out.sort_values('abs_rank_change',ascending=False)[['ntaname','centroid_dist_m','centroid_rank','point_on_surface_dist_m','point_on_surface_rank','rank_change_pos']].head(6).to_string(index=False))