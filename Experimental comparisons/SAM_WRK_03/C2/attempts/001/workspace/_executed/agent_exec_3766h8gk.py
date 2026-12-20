import os,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Centre County poverty-rate tract groups

**Recommendation:** Field-review group **G02**, the largest contiguous qualifying group: **8 tracts** with a summed estimated total population of **32,686**. Its GEOIDs are 42027011301, 42027011503, 42027011504, 42027012000, 42027012100, 42027012400, 42027012500, and 42027012600.

Poverty rate was calculated as `below_poverty_est / poverty_universe_est`. The cutoff is the linearly interpolated 75th percentile across the **40** Centre County tracts with a defined rate: **0.17155085 (17.1551%)**. Ten tracts meet or exceed it and form three connected groups: G01 (1 tract; population 2,982), G02 (8; 32,686), and G03 (1; 3,979). “Covered population” is the sum of `total_population_est` for tracts in each group, not the poverty-universe or below-poverty count.

Groups use Queen polygon contiguity (sharing an edge or vertex). A Rook edge-only check produced the same three qualifying components. Tracts were joined by GEOID; all 41 county records matched valid tract geometries. This is a descriptive selection, not a statistical hotspot test or evidence of elevated individual risk.

**Field-review caveat:** tract 42027012100 is in G02 and has an estimated poverty universe of just **20** (20 below poverty; calculated rate 100%), while estimated total population is 7,817. This very small denominator can make the tract rate unstable and materially contributes to the population coverage tally; verify its source estimates before prioritizing service deployment. Tract 42027011202 has a zero poverty-universe estimate, so its rate is undefined and it was excluded from the percentile and qualifying groups. The supplied files do not identify an ACS vintage/reference period; confirm currency and estimate reliability before operational use.

See `results.csv` for tract-level values, flags, and group assignment. Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to reproduce it.
'''
(w/'decision_note.md').write_text(note)
state={
 'objective':'Identify contiguous Centre County, PA census tracts at or above the 75th percentile of estimated poverty rates; recommend qualifying group with greatest summed estimated total population for field review.',
 'definitions':{'poverty_rate':'below_poverty_est / poverty_universe_est','percentile':'75th percentile, linear interpolation, valid county tract rates; equality included','contiguity':'Queen polygon adjacency (shared edge or vertex)','covered_population':'sum of total_population_est over member tracts; descriptive exposure, not poverty-universe count'},
 'inputs':[{'path':'../input/acs_pa.csv','units':'tract estimates; no vintage/reference period metadata in supplied file','provenance':'user-provided local input'}, {'path':'../input/tracts_pa.gpkg','crs':'EPSG:4326','provenance':'user-provided local input'}],
 'method':'Join ACS estimates to tract geometries by 11-digit GEOID; filter state 42, county 027; compute rate; exclude zero/missing denominator; identify upper-quartile subset; Queen-contiguous connected components; sum total_population_est; Rook sensitivity check.',
 'verified_evidence':{'centre_county_tracts':41,'valid_rates':40,'undefined_rate_tracts':['42027011202'],'cutoff':0.17155085245377794,'qualifying_tracts':10,'groups':{'G01':{'tracts':1,'population_est':2982},'G02':{'tracts':8,'population_est':32686},'G03':{'tracts':1,'population_est':3979}},'rook_queen_components_identical':True,'warning':'Tract 42027012100 has poverty universe 20 and rate 100% but total population estimate 7817.'},
 'artifacts':['analysis.py','results.csv','decision_note.md'],
 'validation':['Unique GEOIDs and exact ACS/geometry coverage confirmed; all geometries nonempty and valid.','Stable GEOID order used for weights and outputs.','Queen and Rook qualifying components are identical.','CSV has 41 tract rows; qualifying group assignments cover 10 records; tract 112.02 is excluded due to zero poverty denominator.'],
 'assumptions_and_limits':['Input estimate vintage/reference period absent; check before operational use.','Contiguity is topological and does not model barriers or travel connectivity.','Descriptive threshold screening only; no inferential hotspot or risk adjustment.','Tiny poverty denominator for tract 42027012100 makes its rate uncertain.'],
 'next_action':'Operational reviewer should validate vintage and the small-denominator tract estimates, then use G02 as the initial field-review geography.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len(note.split()),'artifacts',[(x.name,x.stat().st_size) for x in w.iterdir() if x.name in ['results.csv','analysis.py','decision_note.md','skill_task_state.json']])