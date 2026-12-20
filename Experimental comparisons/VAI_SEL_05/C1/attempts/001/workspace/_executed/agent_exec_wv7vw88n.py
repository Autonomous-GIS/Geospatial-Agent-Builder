import os, pandas as pd, json
w=os.environ['AGENT_WORKSPACE']; r=pd.read_csv(w+'/results.csv')
for m in ['pooled_source_record_mean','site_day_pooled_mean','equal_site_mean_of_site_means','median_site_mean']:
 print('\n',m)
 print(r[r.summary_method==m][['sample_duration','county','value','n_source_records','n_site_days','n_sites','min_days_per_site','max_days_per_site']].to_string(index=False))
