import os,json, geopandas as gpd, numpy as np
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
# state record
state={
'objective':'Create a public-briefing thematic map of the share of residents aged 65+ across Brooklyn neighborhoods.',
'definitions':{'neighborhood_unit':'NYC 2020 Neighborhood Tabulation Areas (NTAs), Brooklyn borough; NTA boundaries are statistical reporting areas, not necessarily colloquial neighborhood boundaries.','measure':'age65_count_estimate / total_population_estimate * 100, a share of residents; numerator and denominator estimated from 2020-2024 ACS 5-year tract estimates aggregated to NTA.','time':'ACS 2020-2024 5-year estimates; NYC 2020 NTA geography.'},
'selected_method':'Sequential choropleth using fixed, interpretable percentage classes [0,10), [10,15), [15,20), [20,25), [25,+); null estimates shown with gray hatching, never as zero. Local projected mapping in NAD83 / NY Long Island (EPSG:2263).',
'required_inputs':[{'path':str(D/'nta_population_brooklyn.gpkg'),'units':'age65_share_pct percent; estimated persons for numerator/denominator','provenance':'Bundled input; metadata cites US Census Bureau 2024 ACS 5-year API and NYC DCP 2020 NTA boundaries and tract-to-NTA equivalency; exact source links and caveats in accompanying .metadata.json.','date':'ACS 2020-2024; NYC NTA 2020'}, {'path':str(D/'nta_population_brooklyn.gpkg.metadata.json'),'provenance':'Bundled source metadata; identifies result as exploratory/non-official NTA ACS estimate and says ACS MOEs were not propagated.'}],
'verified_evidence':{'features':69,'unique_NTAs':69,'borough':'All features Brooklyn','non_null_share_features':54,'null_share_features':15,'valid_population_estimate_total':2631566,'known_population_estimate_total':2631580,'population_weighted_share_valid_pct':15.450724017562168,'geometry_valid_features':69,'ratio_check':'All non-null share fields agree with age65_count_estimate / total_population_estimate * 100 to floating-point precision.'},
'artifact_paths':[],
'completed_operations':['Inspected GeoPackage layers, fields, geometry, CRS, and accompanying provenance metadata.','Validated borough and NTA uniqueness, geometry validity, missingness, share ratios, population coverage, and class counts.'],
'unresolved_assumptions':['Neighborhood interpreted as NYC 2020 NTA rather than a community-district or informal neighborhood scheme.','The supplied input was accepted as the analytical source; underlying ACS tract records and tract-to-NTA crosswalk were not independently re-downloaded/recomputed.','ACS sampling margins of error are not propagated into these derived NTA estimates; do not interpret small differences as statistically significant.'],
'validation_gates':['Keep numerator and denominator population-based and units explicit.','Do not shade raw counts as a prevalence map.','Show unavailable areas distinctly from zero.','Communicate source period, NTA geography, classification, derivation, and uncertainty limitation.','Check print-size legibility, color sequence, legend, and projection note.'],
'next_action':'Build and visually inspect the map and companion neighborhood table.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('state written',W/'skill_task_state.json')
g=gpd.read_file(D/'nta_population_brooklyn.gpkg')
try:
 gp=g.to_crs('EPSG:2263'); print('projected',gp.total_bounds)
except Exception as e: print(type(e).__name__,str(e)[:300])