import os,json,pandas as pd
w=os.environ['AGENT_WORKSPACE']; s=json.load(open(os.path.join(w,'diagnostic_summary.json')))
for k in ['tract_count','relevant_road_features','relevant_exact_duplicate_geometry_groups','features_in_duplicate_groups','duplicate_extra_features','area_ALAND_pct_abs_median','area_ALAND_pct_abs_max','boundary_overlap_road_km_total','clipped_road_km_total_by_tract','county_attribution_difference_max_density_delta']: print(k,s[k])
print('quantiles',s['clipped_density'],'area',s['tract_area'],'whole',s['whole_feature_density'])
print('\nTOP CLIPPED')
for x in s['top10'][:10]:print(x['GEOID'],x['NAMELSAD'],round(x['tract_area_km2'],3),round(x['clipped_road_km'],2),round(x['clipped_density_km_per_km2'],5),round(x['whole_feature_density_km_per_km2'],4),round(x['boundary_overlap_road_km'],2),x['small_area_bottom_decile'])
print('\nTOP WHOLE')
for x in s['whole_feature_top10']: print(x['GEOID'],x['NAMELSAD'],round(x['whole_feature_density_km_per_km2'],3),round(x['clipped_density_km_per_km2'],5),round(x['tract_area_km2'],3))
# diagnostics from results
D=pd.read_csv(os.path.join(w,'results.csv'))
print('top by area small',D.nsmallest(10,'tract_area_km2')[['GEOID','tract_area_km2','clipped_road_km','clipped_density_km_per_km2']].to_string(index=False))
print('pct total clipped boundary overlap ratio',D.boundary_overlap_road_km.sum()/D.clipped_road_km.sum())
print('max ALAND rows',D.nlargest(5,'area_vs_ALAND_pct')[['GEOID','area_vs_ALAND_pct','tract_area_km2','census_ALAND_km2']].to_string(index=False))