import pandas as pd,pathlib,os,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
s=pd.read_csv(w/'comparison_support.csv'); print(s[['specification','duration_class','estimand','location_coverage_rule','PA_locations','WA_locations','PA_change','WA_change','PA_minus_WA_change','difference_ci_low','difference_ci_high']].to_string(index=False))
d=pd.read_csv(w/'site_year_support.csv');print('\nsite output',d.shape,d.columns.tolist(),d.head(2).to_string(index=False));print('site year counts',d.state_name.value_counts().to_dict(), d.year.value_counts().to_dict())
t=(w/'workflow.md').read_text(); print('\nworkflow mentions', len(t), t[-1100:])
