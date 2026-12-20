from pathlib import Path
import os,json
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Harris County tract coverage decision

**Decision: conditionally usable for tract comparisons; not a stand-alone basis for unqualified countywide claims.** The 1,115 Harris County tract GEOIDs in the supplied geometry layer all matched one ACS row one-to-one; there were no unmatched tract geometries or Harris ACS rows without geometry. All tract geometries passed validity checks.

I treated a tract as usable for the requested joint comparison only when the supplied median household income estimate was nonmissing and the poverty count was valid with a positive poverty universe. This yielded **1,102 tracts (98.83%)**, representing **4,816,961 of 4,838,303 estimated residents (99.56%)** and **4,300,334,434 of 4,421,854,725 m² of tract land (97.25%)**. The denominator is the summed tract population estimate and `ALAND`, respectively.

Thirteen matched tracts have missing income estimates. Eight have usable poverty estimates (17,057 residents; 13.85 km²). Five also have zero poverty-universe estimates, so a poverty rate cannot be calculated (4,285 residents; 107.67 km²). Four of those five have zero total-population estimates and account for most of the excluded land. Missing estimates are not treated as zero. Poverty rates in the output are `below_poverty_est / poverty_universe_est`; rates were within 0–78.08% for valid records.

Population coverage is high for descriptive comparisons among covered tracts, but exclusions are geographically uneven and remove 2.75% of land; this does not establish full spatial representativeness. Do not label results complete countywide without sensitivity checks and a clear aggregation method. In particular, do not average tract poverty rates or median incomes to create county estimates. The supplied files do not identify the ACS period/vintage, variable documentation, or margins of error; temporal comparability and statistical significance therefore remain unvalidated.

`validated_tracts.gpkg` retains all county tracts, estimates, availability flags, exclusion reasons, and valid poverty rates. `coverage_audit.csv` reports mutually exclusive joint-coverage categories plus separate estimate availability and unmatched-key checks. Run `analysis.py` to reproduce.
'''
(w/'decision_note.md').write_text(note)
print('words',len(note.split()))
# update task record after decision and output creation
p=w/'skill_task_state.json'; s=json.loads(p.read_text());s['completed_operations'].append('Decision note written and word-count verified (<400 words)')
s['validation_gates'].update({'coverage_audit_written':(w/'coverage_audit.csv').exists(),'decision_note_under_400_words':len(note.split())<400,'analysis_script_written':(w/'analysis.py').exists(),'validated_geopackage_written':(w/'validated_tracts.gpkg').exists()})
s['next_action']='No further computation pending; interpret outputs subject to missing ACS vintage and margin-of-error metadata.'
p.write_text(json.dumps(s,indent=2))
print('files',[(x.name,x.stat().st_size) for x in w.iterdir() if x.is_file() and x.name in ['validated_tracts.gpkg','coverage_audit.csv','decision_note.md','analysis.py','skill_task_state.json']])