import geopandas as gpd, os, numpy as np, pandas as pd, json
from shapely.ops import unary_union
from scipy.stats import spearmanr, kendalltau
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
nta=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
parks=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
# Reproject to NAD83 / NY Long Island (US survey feet); use geometry distance consistently
n=nta.to_crs(2263).copy(); p=parks.to_crs(2263)
# use all NYC records, plus borough B sensitivity
p_all=unary_union(list(p.geometry))
p_b=unary_union(list(p.loc[p.borough=='B'].geometry))
n['centroid']=n.geometry.centroid
n['inside_point']=n.geometry.representative_point()
for name,geom in [('centroid',n.centroid),('inside_point',n.inside_point)]:
 for scope,parkgeom in [('all_city',p_all),('brooklyn_only',p_b)]:
  n[f'd_{name}_{scope}_m']=geom.distance(parkgeom)*0.3048006096
# rank, farthest rank 1 and nearest rank 1, using ascending distance for rank nearest
for scope in ['all_city','brooklyn_only']:
 for rep in ['centroid','inside_point']:
  n[f'rank_{rep}_{scope}']=n[f'd_{rep}_{scope}_m'].rank(method='average',ascending=True)
# summary correlations and rank changes
out={}
for scope in ['all_city','brooklyn_only']:
 a=n[f'd_centroid_{scope}_m']; b=n[f'd_inside_point_{scope}_m']
 r1=n[f'rank_centroid_{scope}']; r2=n[f'rank_inside_point_{scope}']
 out[scope]={'spearman':float(spearmanr(a,b).statistic),'kendall':float(kendalltau(a,b).statistic),'median_abs_rank_change':float((r1-r2).abs().median()),'max_abs_rank_change':float((r1-r2).abs().max()),'within_5_places':int(((r1-r2).abs()<=5).sum()),'zero_centroid':int((a<0.01).sum()),'zero_inside':int((b<0.01).sum()),'max_distance_change_m':float((a-b).abs().max()),'median_distance_change_m':float((a-b).abs().median())}
print('SUMMARY',json.dumps(out,indent=2))
cols=['nta2020','ntaname','total_population_estimate']
for scope in ['all_city','brooklyn_only']:
 print('\n',scope,'centroid nearest / farthest')
 print(n.sort_values(f'd_centroid_{scope}_m')[cols+[f'd_centroid_{scope}_m',f'rank_centroid_{scope}']].head(8).round(1).to_string(index=False))
 print(n.sort_values(f'd_centroid_{scope}_m',ascending=False)[cols+[f'd_centroid_{scope}_m',f'rank_centroid_{scope}']].head(8).round(1).to_string(index=False))
 print('largest changes')
 tmp=n.assign(delta=(n[f'rank_centroid_{scope}']-n[f'rank_inside_point_{scope}']).abs())
 print(tmp.sort_values('delta',ascending=False)[cols+[f'd_centroid_{scope}_m',f'd_inside_point_{scope}_m',f'rank_centroid_{scope}',f'rank_inside_point_{scope}','delta']].head(8).round(1).to_string(index=False))
# Save data results and task record
res=n.drop(columns=['geometry','centroid','inside_point']).copy()
res.to_csv(os.path.join(W,'brooklyn_park_proximity_rankings.csv'),index=False)
record={'objective':'Assess stability of Brooklyn NTA relative proximity to mapped park property under alternative representative locations, and delimit what rankings imply for resident access.','definitions':{'neighborhood':'69 NYC 2020 NTAs coded Brooklyn (BK), from provided nta_population_brooklyn.gpkg','outcome':'Euclidean distance from representative point to nearest point on dissolved mapped NYC park-property footprint; lower distance = nearer; rank ascending with average ties','representations':['polygon geometric centroid','interior point (Shapely representative_point)'],'park_scopes':['all NYC properties (primary; allows cross-borough proximity)','Brooklyn-borough properties only (scope sensitivity)'],'units':'meters after EPSG:2263 NAD83 / NY Long Island US survey foot distances converted to meters'},'inputs':[{'path':'../data/nta_population_brooklyn.gpkg','observations':69,'CRS':'EPSG:4326 source; reprojected EPSG:2263','provenance':'metadata says 2020 DCP NTA boundaries; ACS 2020-2024 5-year NTA-assigned population estimates, not official NTA estimates, MOEs not propagated'},{'path':'../data/park_property_footprints_nyc.gpkg','observations':2061,'CRS':'EPSG:4326 source; reprojected EPSG:2263','provenance':'park property/acquisition footprints; metadata semantics say public accessibility not certified'}],'verified_evidence':{'park_B_records':int((parks.borough=='B').sum()),'nta_invalid':int((~nta.is_valid).sum()),'nta_empty':int(nta.geometry.is_empty.sum()),'park_invalid':int((~parks.is_valid).sum()),'park_empty':int(parks.geometry.is_empty.sum()),'duplicate_nta_code':int(nta.nta2020.duplicated().sum())},'completed_operations':['Reprojected both input layers from EPSG:4326 to EPSG:2263.','Computed centroid and representative interior point per NTA.','Dissolved mapped property footprints and measured planar nearest-boundary distances for all-NYC and Brooklyn-only property sets.','Ranked neighborhoods for each measure and compared rank stability.'],'artifacts':['brooklyn_park_proximity_rankings.csv'],'unresolved_assumptions':['These location surrogates are geometric, not population-weighted; source provides NTA-level populations but not within-NTA residential distribution.','Straight-line distance to mapped property is not walking/network access, public entry, open hours, quality, usable acreage, capacity, or safety.','ACS totals include 14 NTAs with missing population values and should not be used for population-weighted interpretation.','Data vintages are 2020 NTA boundaries, ACS 2020-2024 population, and park records snapshot not explicitly dated in supplied metadata.'],'validation_gates':['Check geometries and unique NTA codes.','Check rank correlations, rank shifts, zero-distance ties, and citywide-vs-Brooklyn-only scope sensitivity.','Avoid interpreting rankings as resident access or causal/equity findings.'],'next_action':'Summarize estimates and caveats; optional CSV contains all 69 NTA rank-distance results.'}
with open(os.path.join(W,'skill_task_state.json'),'w') as f: json.dump(record,f,indent=2)
print('saved',os.path.join(W,'brooklyn_park_proximity_rankings.csv'))