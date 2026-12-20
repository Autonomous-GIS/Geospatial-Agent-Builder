import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'skill_task_state.json'; s=json.loads(p.read_text())
s['definitions']['candidate_denominators']['poverty_universe_est']='field name suggests population for whom poverty status is determined; actual source definition not documented and unverified'
s['inputs'][0]['source_period_vintage_uncertainty']='not supplied; field semantics not independently source-verified'
s['verified_evidence']['county_aggregate']={'below_poverty_est':22319,'poverty_universe_est':136787,'total_population_est':158576,'poverty_universe_rate_pct':16.316609034484273,'total_population_rate_pct':14.074639289678135}
s['unresolved_assumptions']=['The field name poverty_universe_est suggests the conventional poverty-status universe but its semantics are unconfirmed because source metadata are absent','No period, source agency/survey, geography vintage, uncertainty/MOE, or reliability/suppression metadata supplied','Meaning/validity of zero poverty-universe denominator in tract 42027011202 unresolved; verify before publication','Two sub-100 denominators flagged diagnostically, no source reliability rule available']
s['validation_gates']['field-definition/source correspondence']='conditional; denominator meaning inferred from field name and needs source confirmation'
s['validation_gates']['source uncertainty and metadata verification']='unavailable; publication gate open'
s['artifacts']=['workspace/centre_poverty_estimates.csv','workspace/denominator_note.md']
p.write_text(json.dumps(s,indent=2)); print('updated',p.stat().st_size)
