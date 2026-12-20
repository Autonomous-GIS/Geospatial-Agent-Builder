import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: Pinal County tract poverty vs. 20%

**Result.** Of 95 Pinal County tracts, 94 have a calculable estimate: 81 are below the 20% reference and 13 are above; none equals it exactly. Rates range from 0.0% to 42.1%. The largest is Census Tract 9413 (1,528 / 3,632 = 42.1%, or 22.1 percentage points above the reference). The lowest is Tract 8.07 (0 / 163 = 0.0%); its relatively small denominator makes that extreme less stable. One tract (9.03) has a zero poverty-universe denominator and is shown as no data, not as zero poverty.

**Method.** Tract rate = below-poverty estimate ÷ poverty-universe estimate × 100. The mapped value is rate minus 20, in percentage points. A one-to-one GEOID join linked 95 Pinal County geometries to the supplied table. Fixed, symmetric classes around the user-specified reference show direction and distance; blue is below and red above. The geometry was projected from EPSG:4326 to local UTM zone 12N (EPSG:26912) for display and scale.

**Limits.** Inputs identify an Arizona tract geometry file and an ACS-named estimate table, but provide no estimate period/vintage or uncertainty metadata; neither is inferred here. These are descriptive tract-level estimates, not individual poverty measures or evidence of statistical significance. Tract sizes and denominator sizes vary, and within-tract variation is hidden. The 20% benchmark is treated as the requested comparison value, not asserted to be a policy threshold. The class boundaries simplify differences; do not read them as natural breaks.
'''
(ws/'decision_note.md').write_text(note)
# factual work record, including verification gates and any unavailable metadata
state={
  'objective':'Map Pinal County census-tract poverty rates relative to a 20% reference and deliver map.png, map_data.csv, decision_note.md, analysis.py.',
  'definitions':{
    'tract_rate':'100 * below_poverty_est / poverty_universe_est',
    'comparison':'tract_rate - 20.0, in percentage points',
    'support':'Census tracts in Arizona county FIPS 021 (Pinal County), state FIPS 04',
    'reference_period':'Not provided in input metadata; not inferred'
  },
  'method':'Defensive one-to-one GEOID join; calculate tract rates where poverty-universe denominator > 0; fixed symmetric signed difference classes; sequential halves of diverging blue-neutral-red palette; local UTM 12N projection.',
  'inputs':[
    {'path':'tracts_az.gpkg','role':'Arizona tract polygons','observed_crs':'EPSG:4326','vintage':'Not provided'},
    {'path':'acs_az.csv','role':'Tract estimates; includes below_poverty_est and poverty_universe_est','period':'Not provided','units':'Estimated persons/counts'}
  ],
  'verified_evidence':{
    'join':'1,765 unique GEOIDs in both tables; all matched one-to-one; Pinal subset has 95 tracts.',
    'geometry':'Pinal tract geometries nonempty and valid; source CRS declared EPSG:4326.',
    'indicator':'94 valid tract rates; one zero denominator retained as null/no data; numerator not outside denominator.',
    'outputs':['map.png','map_data.csv','decision_note.md','analysis.py'],
    'visual_inspection':'Final PNG inspected; tract coverage, diverging legend, no-data indication, scale bar, title and source note present; legend does not obscure mapped features.'
  },
  'completed_operations':['Inspected input schemas and nulls','Validated identifiers, uniqueness, join coverage and Pinal feature count','Computed rates/differences','Rendered and visually inspected choropleth','Exported tract-level CSV and reproducible script','Checked class counts and no-data handling'],
  'unresolved_assumptions':['Estimate time period/vintage unavailable','No standard errors or confidence intervals supplied','20% used solely as user-requested reference'],
  'validation_gates':{'join_cardinality':'pass','geometry_crs_validity':'pass','rate_denominators_and_missingness':'pass','classification_counts_cover_95_features':'pass','rendering_visual_check':'pass','temporal_metadata':'unavailable'},
  'next_action':'Deliver files; obtain estimate vintage/uncertainty metadata for any time-comparable or inferential use.'
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('saved note words',len(note.split()),'state')