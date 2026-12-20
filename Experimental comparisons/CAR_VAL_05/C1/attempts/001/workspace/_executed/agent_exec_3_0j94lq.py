from pathlib import Path
import os,json
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note — Pennsylvania PM₂.₅ site summaries, 2024

**Result.** The map and CSV contain 50 unique Pennsylvania monitoring locations summarized from 40,693 source rows in 32 counties. For each site, duplicate duration-level records were first averaged within POC and date; POCs were then averaged equally within site-date; the 2024 value is the arithmetic mean of valid site-days. Values use the supplied `pm25_daily_mean` field, in µg/m³ (LC). Summaries range from **4.95 to 10.08 µg/m³**; support ranges from **106 to 366 valid days** per site. `map_data.csv` has one row per plotted site, with coordinates, summary and coverage fields.

**Validation.** All 50 site identifiers have one stable coordinate apiece, yielding 50 distinct plotted locations. The supplied CRS84 county GeoJSON contains all 67 Pennsylvania counties. Every point falls unambiguously within the county matching its supplied county FIPS (50/50; no mismatch). The plotted point count, CSV site count and source-derived site count agree. The color encodes the computed site mean; the county fill only indicates whether a supplied site occurs in that county.

**Interpretation limits.** These are point observations, not county or statewide exposure estimates. Counties without a point have no supplied monitoring support—not zero or low PM₂.₅—and no interpolation is made. Site means have unequal day coverage; mixed sample-duration records were collapsed as described, so results depend on that pooling rule and are not regulatory design-value calculations. Nearby sites remain separate at their recorded coordinates.
'''
(w/'decision_note.md').write_text(note)
state={
 'objective':'Validate and map 2024 Pennsylvania PM2.5 monitoring-site summaries from supplied daily observations.',
 'definitions':{'population':'Rows where state_fips=42 and date_local falls in 2024; physical site key=(state_fips, county_fips, site_num).','summary':'Average duration-level pm25_daily_mean within site/POC/date; average POCs equally within site/date; arithmetic average across valid site-days.','spatial_support':'Exact supplied site coordinates; CRS84 (longitude, latitude); county polygons used only for assignment/context.'},
 'inputs':[{'path':'AGENT_DATA_DIR/pm25_daily.csv','provenance':'User-supplied local, read-only input','units':'Micrograms/cubic meter (LC); sample_duration mixed','date_range_used':'2024-01-01 to 2024-12-31','selected_rows':40693},{'path':'AGENT_DATA_DIR/counties.geojson','provenance':'User-supplied local, read-only input','crs':'CRS84','PA_counties':67}],
 'method':'Reproducible Python analysis in analysis.py; aggregate duration rows per POC-date, average POCs by site-date, then equal-weight valid site dates. Map one marker per unique site; no interpolation.',
 'verified_results':{'unique_sites':50,'counties_with_sites':32,'source_rows':40693,'site_dates':17160,'valid_days_per_site_min_max':[106,366],'site_mean_ug_m3_min_max':[4.95007,10.07806],'unique_coordinates':50,'county_point_assignment_mismatches':0,'county_assignment_ambiguous':0},
 'artifacts':['map.png','map_data.csv','decision_note.md','analysis.py'],
 'validation_gates':{'map_and_csv_site_count_match':True,'one_coordinate_per_site':True,'all_site_points_match_supplied_county_fips':True,'all_PA_county_geometries_present':True,'missing_monitoring_support_disclosed':True,'visual_map_inspected':True},
 'unresolved_assumptions':['Duration-level values sharing site/POC/date are treated as replicate summaries and averaged.','Annual site means are descriptive daily-observation means, not regulatory design values or area-weighted exposure.'],
 'status':'Complete; decision note is under 400 words.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('word_count',len(note.split()))
print(sorted(p.name for p in w.iterdir() if p.name in ['map.png','map_data.csv','decision_note.md','analysis.py','skill_task_state.json']))