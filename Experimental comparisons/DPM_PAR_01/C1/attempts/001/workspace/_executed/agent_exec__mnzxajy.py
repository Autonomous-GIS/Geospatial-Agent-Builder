import os,pandas as pd
r=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'pa_pm25_analysis.csv'))
s=r[r.record_type=='state_year_summary']
print(s[['policy','year','site_count','paired_common_site_count','paired_common_site_change_2024_minus_2023_ug_m3']].to_string(index=False))