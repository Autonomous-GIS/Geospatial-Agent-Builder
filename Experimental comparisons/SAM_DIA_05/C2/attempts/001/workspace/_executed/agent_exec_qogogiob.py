import os,json,pandas as pd
w=os.environ['AGENT_WORKSPACE']; s=json.load(open(w+'/diagnostic_summary.json')); d=pd.read_csv(w+'/results.csv')
for k in ['tract_count','relevant_road_features','duplicate_extra_features','area_ALAND_pct_abs_median','area_ALAND_pct_abs_max','boundary_overlap_road_km_total','clipped_road_km_total_by_tract','exact_duplicate_excess_km_total','largest_exact_duplicate_density_impact','county_attribution_difference_max_density_delta']:print(k,s[k])
print('quantiles',s['clipped_density'])
print('top')
for r in d.head(10).to_dict('records'):
 print(r['GEOID'],r['NAMELSAD'],round(r['tract_area_km2'],3),round(r['clipped_road_km'],2),round(r['clipped_density_km_per_km2'],2),round(r['whole_feature_density_km_per_km2'],1),round(r['half_boundary_allocated_density_sensitivity'],2),round(r['density_after_exact_geometry_dedup_sensitivity'],2),round(r['exact_duplicate_excess_road_km'],2),r['small_area_bottom_decile'])
print('top10 sens')
for x in s['top10_dedup_sensitivity']:print(x)
print('attribution max row',d.assign(delta=d.clipped_density_km_per_km2-d.clipped_density_county_geoid_04013).nlargest(5,'delta')[['GEOID','clipped_density_km_per_km2','clipped_density_county_geoid_04013','delta']].to_string(index=False))
print('boundary share max', d.assign(bshare=d.boundary_overlap_road_km/(d.clipped_road_km+1e-12)).nlargest(8,'bshare')[['GEOID','boundary_overlap_road_km','clipped_road_km','bshare']].to_string(index=False))