import json, os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json')
state={
  'objective':'Prepare a two-page map brief describing Brooklyn NTA patterns in population age 65+ and mapped park-property coverage, while clearly limiting any interpretation as access to public recreation.',
  'definitions':{
    'geographic_unit':'NYC 2020 Neighborhood Tabulation Areas (NTAs) in Brooklyn; 69 polygons.',
    'older_adults':'ACS 2020–2024 5-year tract-based estimated persons age 65+, assigned to 2020 NTAs by the supplied official tract-to-NTA equivalency; these are exploratory NTA aggregates, not official ACS NTA estimates.',
    'park_measure':'Supplied park_property_fraction by NTA, expressed as percentage; source field semantics: property area, not independently confirmed accessible park space.',
    'intended_reading':'Compare neighborhood-level count totals with mapped property-area shares as two descriptive patterns, not a measurement of access or recreation adequacy.'
  },
  'selected_method':'Paired NTA choropleths in NAD83 / New York Long Island (EPSG:2263): population count (extensive total; mapped intentionally as burden) and reported park-property fraction. Separate zero from missing. Five equal-count classes among positive values for each measure; disclose class break values and classification population.',
  'inputs':[
    {'path':'data/nta_population_brooklyn.gpkg','provenance':'Supplied source file; metadata cites Census API 2024 ACS 5-year, NYC DCP 2020 NTA boundaries, 2024 TIGER/Line tracts.','time':'ACS 2020–2024 5-year; NYC 2020 NTA geography.','units':'Estimated persons and percent.'},
    {'path':'data/park_property_area_nta.gpkg','provenance':'Supplied prepared aggregate; metadata in attributes cites NYC Open Data dataset IDs 9nt8-h7nd and hm78-6dwm; no separate raw park polygon input present.','time':'Supplied prepared layer; property dates not independently established.','units':'park_property_m2 and park_property_fraction.'},
    {'path':'data/nta_population_brooklyn.gpkg.metadata.json','provenance':'Supplied metadata; records source URLs, spatial/time support, accuracy and missing-value caveats.'}
  ],
  'verified_evidence':[
    'Population and park layers each contain 69 Brooklyn NTAs keyed by nta2020; key sets match 1:1.',
    'All 69 Brooklyn boundary geometries are non-null, non-empty, valid, and projectable to EPSG:2263.',
    'Population count estimate has 55 non-null values (including one zero) and 14 nulls; nulls are not zeros. Metadata says missing when fewer than 100 estimated residents or incomplete age-bin coverage; ACS MOEs not propagated.',
    'Park fraction has no null values and contains four zero-fraction NTAs.',
    'Highest older-adult counts: Bay Ridge 16,669; Bensonhurst 15,843; Canarsie 15,681; Sheepshead Bay-Manhattan Beach-Gerritsen Beach 15,522; Coney Island-Sea Gate 15,214.',
    'Highest supplied park fractions: Calvert Vaux Park 95.4%; Prospect Park 93.7%; Dyker Beach Park 91.0%. These are park-dominated/special-purpose NTAs.',
    'The supplied park fraction approximates area ratio, but is retained as supplied; no raw source property polygons were available for independent intersection/recalculation.'
  ],
  'completed_operations':['Inspected local input layers and metadata.','Filtered park layer to Brooklyn and validated one-to-one NTA key coverage.','Calculated quantile class thresholds and identified selected high/low values.','Checked geometry validity and projected geometry to EPSG:2263.'],
  'unresolved_assumptions':['The park-property summary is mapped as the supplied fraction; source property geometries and calculation details are not present to independently audit its numerator, currentness, or accessibility.','ACS NTA estimates remain exploratory; sampling MOEs not propagated, and NTA differences may be affected by tract-to-NTA assignment.','No entrances, usable/recreational facilities, opening status, pedestrian routes, travel times, population-weighted service area, individual mobility needs, or visitation data available.'],
  'validation_gates':['Keep count (persons), fraction (% of NTA property area), and missingness semantically distinct.','Legend reports units, no-data and zeros; classify positives in equal-count quantiles and disclose breaks.','Report source, time, geographic support, ACS aggregation and access limitations.','Export exactly two pages and inspect rendered pages at final size.'],
  'next_action':'Produce the two-page PDF brief and inspect page renders for visual hierarchy, legibility, map/legend consistency, and two-page completeness.'
}
with open(p,'w') as f: json.dump(state,f,indent=2)
print(p)