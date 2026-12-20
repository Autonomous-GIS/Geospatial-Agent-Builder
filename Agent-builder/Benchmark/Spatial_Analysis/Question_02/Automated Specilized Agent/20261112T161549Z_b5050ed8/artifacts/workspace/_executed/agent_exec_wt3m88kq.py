import os,json,geopandas as gpd,pandas as pd,numpy as np
from scipy.stats import spearmanr, kendalltau
from shapely.ops import unary_union
from pathlib import Path
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
nta=gpd.read_file(D+'/park_property_area_nta.gpkg')
parks=gpd.read_file(D+'/park_property_footprints_nyc.gpkg')
bk=nta.loc[nta.boroname.eq('Brooklyn')].copy().to_crs(2263)
parks=parks.to_crs(2263)
# Keep all NYC borough park records: cross-borough nearest properties can be relevant.
park_union=unary_union(parks.geometry.values)
bk['centroid_geom']=bk.geometry.centroid
bk['inside_point_geom']=bk.geometry.representative_point()
for nm,gcol in [('centroid','centroid_geom'),('representative_point','inside_point_geom')]:
 d=[g.distance(park_union) for g in bk[gcol]]
 bk[nm+'_ft']=d
 bk[nm+'_m']=np.array(d)*0.3048
 # ascending distance (rank 1 = nearest)
 bk[nm+'_rank']=bk[nm+'_ft'].rank(method='min',ascending=True).astype(int)
# point method metrics
x=bk[['nta2020','ntaname','total_population_estimate','park_property_fraction','centroid_m','representative_point_m','centroid_rank','representative_point_rank']].copy()
x['rank_shift']=x.representative_point_rank-x.centroid_rank
x['absolute_rank_shift']=x.rank_shift.abs()
x=x.sort_values('centroid_rank')
sp=spearmanr(bk.centroid_rank,bk.representative_point_rank)
kt=kendalltau(bk.centroid_rank,bk.representative_point_rank)
print('N',len(bk),'Spearman ranks',sp,'Kendall',kt)
print('Rank abs shift median/max/mean',x.absolute_rank_shift.median(),x.absolute_rank_shift.max(),x.absolute_rank_shift.mean())
print('dist difference med/max km',((bk.representative_point_m-bk.centroid_m).abs().median()/1000),((bk.representative_point_m-bk.centroid_m).abs().max()/1000))
print('nearest rep',x.nsmallest(10,'representative_point_rank')[['ntaname','centroid_m','representative_point_m','centroid_rank','representative_point_rank','rank_shift']].to_string(index=False))
print('most rank shifts',x.nlargest(12,'absolute_rank_shift')[['ntaname','centroid_m','representative_point_m','centroid_rank','representative_point_rank','rank_shift']].to_string(index=False))
print('farthest rep',x.nlargest(10,'representative_point_rank')[['ntaname','centroid_m','representative_point_m','centroid_rank','representative_point_rank','rank_shift']].to_string(index=False))
print('rank within 5',sum(x.absolute_rank_shift<=5),'within 10',sum(x.absolute_rank_shift<=10),'quartile same',sum(((x.centroid_rank-1)//17)==((x.representative_point_rank-1)//17)))
print('centroid outside polygon',sum(~bk.geometry.covers(bk.centroid_geom)), 'point inside',sum(bk.geometry.covers(bk.inside_point_geom)))
print('dist stats centroid km', (bk.centroid_m/1000).describe().to_dict())
print('dist stats rep km',(bk.representative_point_m/1000).describe().to_dict())
# Check local nearest against independent min over every park footprint for select NTA points
for idx in [bk.centroid_rank.idxmin(),bk.representative_point_rank.idxmin(),bk.centroid_rank.idxmax(),bk.representative_point_rank.idxmax()]:
 for kind in ['centroid','inside_point']:
  p=bk.loc[idx,kind+'_geom']; u=p.distance(park_union); direct=np.array([p.distance(q) for q in parks.geometry]).min()
  print('independent check',bk.loc[idx,'ntaname'],kind,round(u,3),round(direct,3),'delta',round(abs(u-direct),9))
# Missingness and population context
print('pop missing',bk.total_population_estimate.isna().sum(),'population total',bk.total_population_estimate.sum(),'range',bk.total_population_estimate.min(),bk.total_population_estimate.max())
# Save ranked table
out=os.path.join(W,'brooklyn_park_proximity_rank_sensitivity.csv'); x.to_csv(out,index=False)
# State artifact
state={
'objective':'Assess stability of Brooklyn 2020 NTA rankings by straight-line distance to nearest mapped NYC Parks property under alternate neighborhood point representations.',
'definitions':{'population':'69 Brooklyn 2020 Neighborhood Tabulation Areas (NTAs); ranking unit is NTA, not residents or individual addresses.','outcome':'Minimum planar straight-line distance from a neighborhood representative point to any mapped NYC park-property polygon; ascending rank 1 is nearest.','park_measure':'Mapped property footprints, not independently verified public access, usable open space, hours, capacity, or park entrance.','representations':['polygon centroid (may lie outside neighborhood)','interior representative point (Shapely point on surface)'],'time_support':'NTA geography in supplied source; park dataset vintage is not documented in an accompanying metadata file.'},
'method':'Transform NTA polygons and mapped park polygons from EPSG:4326 to EPSG:2263 (NY Long Island State Plane feet), calculate each point-to-union-of-all-NYC-park-polygons distance; rank Brooklyn NTAs ascending. Include all NYC boroughs so nearby cross-borough park properties can count.',
'inputs':[{'path':'../data/park_property_area_nta.gpkg','units':'geometries EPSG:4326; Brooklyn NTAs and aggregate fields','provenance':'Provided source data; 2020 NTA indicators visible in attributes.'},{'path':'../data/park_property_footprints_nyc.gpkg','units':'geometries EPSG:4326','provenance':'Provided source data; park_data_semantics says NYC Parks property/acquisition, public accessibility not certified.'}],
'evidence':{'nta_count':int(len(bk)),'park_feature_count_nyc':int(len(parks)),'park_feature_count_brooklyn':int((parks.borough=='B').sum()),'nta_geometry_invalid':int((~bk.geometry.is_valid).sum()),'park_geometry_invalid':int((~parks.geometry.is_valid).sum()),'all_NTA_centroids_inside':bool(all(bk.geometry.covers(bk.centroid_geom))),'all_interior_points_inside':bool(all(bk.geometry.covers(bk.inside_point_geom))), 'spearman':float(sp.statistic),'kendall_tau':float(kt.statistic),'median_abs_rank_change':float(x.absolute_rank_shift.median()),'max_abs_rank_change':int(x.absolute_rank_shift.max()),'count_rank_change_le5':int((x.absolute_rank_shift<=5).sum()),'count_rank_change_le10':int((x.absolute_rank_shift<=10).sum()),'output_table':'brooklyn_park_proximity_rank_sensitivity.csv'},
'completed_operations':['Geometry validity checks','Projected distance calculations and nearest mapped park property distance','Ascending rank calculations for both point representations','Rank agreement and rank movement summaries','Independent direct-minimum distance validation at four extreme rank cases'],
'unresolved_assumptions':['Population-weighted locations not derivable from supplied NTA aggregate population attributes; no sub-NTA population geography/centroids included.','Euclidean distance to parcel polygon ignores streets, entrances, barriers, travel mode, eligibility, hours, capacity and park usability.','Source park property dataset vintage and completeness are not identified in local sidecar metadata; absent parks or cross-border properties outside NYC are not represented.','NTA-wide representations can conceal within-neighborhood inequality; no individual resident locations are analyzed.'],
'validation_gates':{'CRS and units recorded':True,'geometry validity checked':True,'all NYC properties included for cross-borough nearest comparisons':True,'selected distances independently checked':True,'population-weighted representation available':False},
'next_action':'Report rank stability metrics and characterize results as property-proximity screening, not residents’ access; identify population-weighted origin data and route/entrance-access analysis as further work.'}
with open(os.path.join(W,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
print('saved',out,'state')