from pathlib import Path
import os,json
work=Path(os.getenv('AGENT_WORKSPACE'))
script=work/'_executed/agent_exec_iay1pccx.py'
s=script.read_text()
s=s.replace('ACS 2020–2024 5-year (Table B01001)','ACS 2020–2024 5-year estimates (supplied derived dataset)')
exec(compile(s,str(script),'exec'))
state={
  'objective':'Create a public-briefing map of the estimated share of residents age 65+ across Brooklyn neighborhoods.',
  'definitions':{
    'geography':'69 NYC 2020 Neighborhood Tabulation Areas (NTAs) in Brooklyn; neighborhood is operationalized as NTA.',
    'measure':'Percent of estimated residents age 65+ = age65_count_estimate / total_population_estimate × 100; source package already provides the percentage.',
    'time':'ACS 2020–2024 5-year estimates attached to NYC 2020 NTA geography.'
  },
  'selected_method':'Choropleth of a percentage (not raw counts), five fixed sequential classes: <10, 10–<15, 15–<20, 20–<25, and ≥25%; gray denotes unavailable estimates. Local projected CRS EPSG:2263. Numeric labels keyed to an alphabetical NTA index reduce map-label congestion.',
  'inputs':[
    {'path':'Data/nta_population_brooklyn.gpkg','custodian':'U.S. Census Bureau ACS tract estimates and NYC Department of City Planning geography/assignment as documented in accompanying metadata','units':'age65_share_pct in percent; estimate count fields in persons','provenance':'Supplied source file; metadata cites ACS API 2024 ACS5 and NYC Open Data datasets 9nt8-h7nd and hm78-6dwm; valid time 2020–2024 ACS, 2020 NTAs, 2024 TIGER/Line tracts.'},
    {'path':'Data/nta_population_brooklyn.gpkg.metadata.json','provenance':'Source documentation supplied with layer; labels estimates exploratory, not official NTA ACS values; says ACS MOEs not propagated.'}
  ],
  'verified_evidence':[
    '69 NTA polygons; 54 have age65_share_pct and 15 are missing. All polygon geometries are non-empty and valid.',
    'For all 54 populated NTAs, recomputed age65_count_estimate / total_population_estimate × 100 matches the supplied percentage exactly (max difference 0.0 percentage points).',
    'Missing estimates are coded as no estimate, not zero; the 15 missing NTAs are named largely parks, cemeteries, industrial/waterfront areas per source dataset.',
    'Map visually reviewed after changing from overlapping full text labels to two-digit map IDs linked to a two-column index.'
  ],
  'artifacts':['Workspace/brooklyn_age65_share_briefing.png','Workspace/brooklyn_age65_share_briefing.pdf','Workspace/brooklyn_age65_share_data.csv'],
  'completed_operations':['Read supplied GeoPackage and metadata.','Reprojected boundaries to NAD83 / New York Long Island (EPSG:2263).','Checked percentage arithmetic and geometry validity.','Rendered fixed-band choropleth and full neighborhood index; exported PNG, PDF, CSV.'],
  'unresolved_assumptions':['The source package does not include tract-level ACS input rows, ACS margins of error, or a tract coverage audit; independent verification of tract assignment/coverage and estimate construction was not possible.','The ACS table identifier is not documented in the supplied metadata; map attribution therefore names the ACS vintage without naming a table.','Treat as an exploratory briefing draft, not an official statistical release; do not use for policy decisions until the underlying tract joins, coverage, and uncertainty are validated.'],
  'validation_gates':{'normalized_measure':'pass','classification_and_legend':'pass','missing_values_disclosed':'pass','projection_named':'pass','source_vintage_and_caveat':'pass','tract_assignment_and_MOE_independent_review':'not met; underlying source inputs absent'},
  'next_action':'If this is for a formal public statistical release, acquire and inspect tract-level ACS estimates and MOEs plus the exact NYC DCP tract-to-NTA crosswalk; recalculate, audit coverage, and propagate uncertainty.'
}
(work/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('map refreshed; state written; bytes', (work/'brooklyn_age65_share_briefing.png').stat().st_size)
