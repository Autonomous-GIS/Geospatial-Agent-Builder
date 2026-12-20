import pandas as pd, os
r=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'))
print(r[['sample_duration','indicator','county','mean_ug_m3','n_sites','n_site_days','n_calendar_dates','paired_dates']].to_string(index=False))
