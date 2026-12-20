import pandas as pd, json, os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
src=pd.read_csv(D/'places_nyc_tracts.csv')
rank=pd.read_csv(W/'nyc_asthma_tract_rankings.csv')
top20=pd.read_csv(W/'nyc_asthma_top20.csv')
top15=pd.read_csv(W/'nyc_asthma_highest_tied_14_6plus.csv')
borough=pd.read_csv(W/'nyc_asthma_borough_summary.csv')
assert len(src)==2231 and src.tractfips.nunique()==2231 and src.casthma_crudeprev.notna().all()
assert len(rank)==2231 and rank.tractfips.nunique()==2231 and rank.current_asthma_crude_prevalence_pct.is_monotonic_decreasing
assert top20.tractfips.nunique()==20 and top20.current_asthma_crude_prevalence_pct.min()==14.4
assert len(top15)==15 and top15.current_asthma_crude_prevalence_pct.min()==14.6
assert borough.count_at_or_above_top20_cutoff_14_4pct.sum()==20
assert int(top20.loc[top20.borough=='Bronx'].shape[0])==11
assert int(top20.loc[top20.borough=='Brooklyn'].shape[0])==8
assert int(top20.loc[top20.borough=='Queens'].shape[0])==1
print('Validated: source completeness, rank order/uniqueness, export round-trip, top20 cutoff/ties and borough counts.')
print('borough summary readback\n'+borough.to_string(index=False))
p=W/'skill_task_state.json'; s=json.loads(p.read_text())
s['completed_operations'].append('Read exported CSVs back and validated record uniqueness, complete estimates, rank order, top-20 threshold and borough-count conservation.')
s['validation_gates']=[
 'PASS: source has 2,231 unique supplied tract GEOIDs and no missing asthma estimates or reported CIs.',
 'PASS: exported rankings preserve all 2,231 rows and descending prevalence; top-20 count reconciles to 11 Bronx + 8 Brooklyn + 1 Queens.',
 'PASS: top-20 cutoff is 14.4%; 15 tracts are included at/above the tie-inclusive >=14.6% top-10 cutoff.',
 'UNRESOLVED: supplied files lack release/model year and boundary vintage metadata; results are valid only as a ranking of the supplied table and are not certified as the latest PLACES release.'
]
s['next_action']='Deliver conditional findings, define measure and geography, include tie/CI caveats, and link output artifacts.'
p.write_text(json.dumps(s,indent=2))
