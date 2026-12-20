import os,pandas as pd,numpy as np,json
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']
x=pd.read_csv(os.path.join(w,'asthma_tract_comparison.csv'),dtype={'tractfips':str})
print('rows',len(x),'null counts',x[['tractfips','prevalence_pct','totalpopulation','totalpop18plus','adult_est_cases','summary_b_value']].isna().sum().to_dict())
print('pop invalid',int((x.totalpopulation<0).sum()),int((x.totalpop18plus<0).sum()),'adults exceed total',int((x.totalpop18plus>x.totalpopulation).sum()))
print('pop zero',int((x.totalpopulation==0).sum()),int((x.totalpop18plus==0).sum()),'prevalence range',x.prevalence_pct.min(),x.prevalence_pct.max())
print('derived estimates source count formula allclose', bool(np.allclose(x.adult_est_cases,x.totalpop18plus*x.prevalence_pct/100)), 'B formula',bool(np.allclose(x.summary_b_value,x.totalpopulation*x.prevalence_pct/100)))
state_path=os.path.join(w,'skill_task_state.json'); state=json.load(open(state_path)); state['unresolved_assumptions']=['Source files do not provide observation year, population vintage, or a codebook identifying the exact reference period and modeled outcome.','Adult-population denominator alignment relies on the field name totalpop18plus and interpretation of casthma_crudeprev as adult asthma prevalence; authoritative metadata could not be obtained in this run.','Summary-derived estimates are not observed case counts; uncertainty intervals are available only for prevalence in supplied file.']
state['validation_gates']=['All 2231 tract IDs joined one-to-one; no missing values in comparison fields and no invalid population totals.','Summary A exactly matches casthma_crudeprev; Summary B equals totalpopulation × prevalence / 100.','Adult denominator estimate formula independently verified; conditional on prevalence being adult-specific and population vintages aligned.','Keep rate comparisons separate from count estimates; treat estimates as uncertain and not individual/causal evidence.']
state['next_action']='For operational use, obtain documentation for source year, outcome age scope, and totalpop18plus vintage; until then, use the adult-count comparison conditionally.'
state['external_check']='Attempted web discovery for source codebook; web search unavailable in this runtime, so date and metadata claims are not independently verified.'
json.dump(state,open(state_path,'w'),indent=2)
