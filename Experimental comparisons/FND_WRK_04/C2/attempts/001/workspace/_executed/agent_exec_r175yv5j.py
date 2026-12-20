import pandas as pd,pathlib,os
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=pd.read_csv(w/'regional_change.csv'); s=pd.read_csv(w/'comparison_support.csv')
print(r[['region','annual_mean_2023_ug_m3','annual_mean_2024_ug_m3','change_2024_minus_2023_ug_m3','change_ci_low','change_ci_high','percent_change_vs_2023']].to_string(index=False))
print(s[['specification','PA_locations','WA_locations','PA_change','WA_change','PA_minus_WA_change','difference_ci_low','difference_ci_high']].to_string(index=False))
