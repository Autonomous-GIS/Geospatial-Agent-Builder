import os
f=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py');s=open(f).read()
s=s.replace('roads_metric["road_km"] = roads_metric.geometry.length / 1000.0\nroad_totals = roads_metric.groupby("county_geoid", dropna=False)["road_km"].sum()\nroad_totals.index = road_totals.index.astype(str).str.zfill(5)\nwa = wa.merge(road_totals.rename("mapped_road_km"), left_on="GEOID", right_index=True, how="left", validate="one_to_one")', '''roads_metric["road_km"] = roads_metric.geometry.length / 1000.0
roads_metric["geometry_wkb"] = roads_metric.geometry.to_wkb()
road_totals = roads_metric.groupby("county_geoid", dropna=False)["road_km"].sum()
road_totals.index = road_totals.index.astype(str).str.zfill(5)
# Sensitivity only: remove byte-identical geometries within county, retaining
# identical linework assigned to separate counties as each county's stock.
unique_totals = (roads_metric.drop_duplicates(["county_geoid", "geometry_wkb"])
                 .groupby("county_geoid")["road_km"].sum())
unique_totals.index = unique_totals.index.astype(str).str.zfill(5)
wa = wa.merge(road_totals.rename("mapped_road_km"), left_on="GEOID", right_index=True, how="left", validate="one_to_one")
wa = wa.merge(unique_totals.rename("exact_geometry_dedup_km_sensitivity"), left_on="GEOID", right_index=True, how="left", validate="one_to_one")''')
s=s.replace('wa["road_km_per_km2_land"] = wa["mapped_road_km"] / wa["land_area_km2"]','''wa["road_km_per_km2_land"] = wa["mapped_road_km"] / wa["land_area_km2"]
wa["exact_duplicate_excess_km"] = wa["mapped_road_km"] - wa["exact_geometry_dedup_km_sensitivity"]
wa["exact_geometry_dedup_km_per_1000_sensitivity"] = wa["exact_geometry_dedup_km_sensitivity"] / wa["population_2024"] * 1000''')
s=s.replace('"road_km_per_1000_residents", "road_km_per_km2_land", "raw_total_rank_high_to_low",','"road_km_per_1000_residents", "road_km_per_km2_land", "exact_duplicate_excess_km",\n        "exact_geometry_dedup_km_sensitivity", "exact_geometry_dedup_km_per_1000_sensitivity", "raw_total_rank_high_to_low",')
s=s.replace('Line IDs can identify a road made up of multiple geometry segments, and no rule/data\n# definition is supplied for deciding whether repeated IDs are duplicate geometry.', 'Line IDs can identify a road made up of multiple geometry segments. Exact-geometry\n# deduplication is provided only as an explicit sensitivity check.')
open(f,'w').write(s)
