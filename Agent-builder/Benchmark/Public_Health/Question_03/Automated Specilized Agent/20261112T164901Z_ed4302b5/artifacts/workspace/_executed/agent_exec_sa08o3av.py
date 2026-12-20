import os,json,pandas as pd
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'))
fields=['isolation_crudeprev','foodstamp_crudeprev','foodinsecu_crudeprev','housinsecu_crudeprev','shututility_crudeprev','lacktrpt_crudeprev','emotionspt_crudeprev']
print({c:int(p[c].notna().sum()) for c in fields})
sp=os.path.join(W,'skill_task_state.json'); st=json.load(open(sp)); st['verified_evidence'].append('All seven PLACES fields that look like additional social-needs/vulnerability indicators (isolation, foodstamp, foodinsecu, housinsecu, shututility, lacktrpt, emotionspt) are entirely null in the supplied CSV; no tract analysis possible for them.')
st['unresolved'].append('PLACES social-needs indicator columns are all null, so obtain populated source estimates and definitions if these are intended indicators.')
json.dump(st,open(sp,'w'),indent=2)
