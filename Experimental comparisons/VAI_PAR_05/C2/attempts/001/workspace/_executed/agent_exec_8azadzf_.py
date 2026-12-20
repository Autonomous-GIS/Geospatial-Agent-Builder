from pathlib import Path
import os,json,re
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: Florida recorded beds per resident

**Decision:** Use the OPEN-only, known-capacity rate as the more relevant descriptive comparison, while retaining the all-status result as a status sensitivity. Do not interpret either as actual access or as a complete census of beds.

The supplied roster has 349 Florida facility records: 342 marked OPEN and 7 CLOSED. Among all records, 342 have positive recorded beds, none record zero, and 7 have unknown beds; all seven unknowns are marked OPEN and occur in Escambia (1), Hillsborough (3), Okaloosa (1), and Orange (2). The 2024 population denominator totals 23,372,215. Summed recorded-known beds are 72,088 with all statuses versus 71,334 OPEN-only, equivalent to 3.084 versus 3.052 per 1,000 residents. Thus including CLOSED records raises the statewide rate slightly, but county rank correlation remains high (Spearman 0.988; all top five unchanged). Still, 29/67 county ranks change and the largest displacement is 23 positions (Taylor), showing that some local comparisons are status-sensitive.

Unknown beds are kept missing in the primary results; reported-known beds per resident omit them. Treating unknown as zero produces the same arithmetic but is not a supported estimate of total capacity. As a clearly hypothetical stress test only, filling each unknown with the eligible Florida-record median (131 beds, all-status; 133, OPEN-only) changes 12 and 14 county ranks respectively, by up to 9 places; the top five remain unchanged. No registry/model supports these fills, and missing capacities have no defensible upper bound here.

Rates divide beds listed in the supplied roster by county residents. They include the roster's mixed facility types (e.g., general acute, psychiatric, long-term care, military); they are not type-specific. Eight counties have no facility rows, which is not proof that they have no hospital care. “OPEN” is not independently verified as a current license or staffing measure. These rates do not measure open staffed beds, service eligibility, utilization, travel access, or a resident's probability of receiving care; cross-county use further weakens county attribution. Facility-source vintage/completeness is not supplied.

`results.csv` has one row per Florida county; `analysis.py` reproduces the checks and outputs. Rates are per 1,000 residents; ranks are descending (1 = highest).'''
(w/'decision_note.md').write_text(note)
words=re.findall(r"\b[\w’'-]+\b",note)
print('word_count',len(words))
state_path=w/'skill_task_state.json'; state=json.loads(state_path.read_text())
state['verified_evidence']=[
 {'observation':'Florida roster: 349 records; 342 OPEN, 7 CLOSED; 7 bed values missing (all OPEN), 342 positive and zero recorded-zero values; known-bed sum 72,088, OPEN sum 71,334.', 'artifact':'input/hospitals.csv; reproduced in analysis.py'},
 {'observation':'2024 county population denominator contains 67 Florida counties, 23,372,215 residents; county GEOIDs exactly match the 67 Florida polygons.', 'artifact':'input/county_population.csv; input/counties.geojson; analysis.py assertions'},
 {'observation':'County scenario comparisons: status-rank Spearman 0.988, 29 rank changes/max 23; median stress test rank changes 12 (all) and 14 (OPEN), max 9; top five retained.', 'artifact':'results.csv; analysis.py output'}]
state['completed_operations']=['Validated unique Florida facility IDs, bed values, county joins and geometry/population GEOID alignment.','Aggregated known/unknown/zero/positive capacities and OPEN/CLOSED counts for all 67 Florida counties.','Computed per-1,000 rates, explicit unknown-as-zero and scenario-median stress measures, county ranks and scenario rank comparisons.','Reconciled facility totals, known-bed sums, and population denominator; reran analysis.py successfully.','Produced results.csv, decision_note.md (under 400 words), and analysis.py.']
state['unresolved_assumptions']=['Roster completeness/source vintage is unspecified.','OPEN is not independently verified as a time-specific operating license.','No validated source supports imputing unknown bed counts; median values are stress-test arithmetic only.','County-level population denominators do not model cross-county care flows; listed facility types have heterogeneous service populations.','Rates are not staffed-bed/access measures.']
state['next_action']='Deliver the three requested files; rerun analysis.py from the project environment to regenerate results.csv.'
state['verified_artifacts']=['Workspace/results.csv','Workspace/decision_note.md','Workspace/analysis.py']
state_path.write_text(json.dumps(state,indent=2))
print('artifacts',[(x,(w/x).stat().st_size) for x in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']])