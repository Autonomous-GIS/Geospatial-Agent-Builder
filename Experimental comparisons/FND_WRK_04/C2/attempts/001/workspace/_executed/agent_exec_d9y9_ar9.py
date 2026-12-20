import pandas as pd,pathlib,os,json,numpy as np
w=pathlib.Path(os.environ['AGENT_WORKSPACE']);reg=pd.read_csv(w/'regional_change.csv');sup=pd.read_csv(w/'comparison_support.csv');
print('rows',len(sup),'all gaps negative?',bool((sup.PA_minus_WA_change.dropna()<0).all()))
print(sup[['specification','PA_minus_WA_change','difference_ci_low','difference_ci_high']].to_string(index=False))
print('regional main',reg[['region','change_2024_minus_2023_ug_m3','change_ci_low','change_ci_high']].to_string(index=False))
text=(w/'workflow.md').read_text();
for frag in ['setting negative records to zero','The negative-value sensitivity','2023–2024 descriptive contrast','eligible network grows']: print(frag,frag in text)
state=json.loads((w/'skill_task_state.json').read_text());print('state latest',state['validation'])
# final basic artifact gates
assert (sup.PA_minus_WA_change.dropna()<0).all()
assert reg.loc[reg.region.eq('Pennsylvania'),'n_locations'].iloc[0]==38
assert reg.loc[reg.region.eq('Washington'),'n_locations'].iloc[0]==19
assert len(pd.read_csv(w/'site_year_support.csv'))>0
print('files',[(f.name,f.stat().st_size) for f in w.iterdir() if f.name in ['regional_change.csv','comparison_support.csv','workflow.md','site_year_support.csv','skill_task_state.json']])