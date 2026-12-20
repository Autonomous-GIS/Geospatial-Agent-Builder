import pandas as pd, os
r=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'))
print(r.to_string(index=False))
print('total',len(r),'mon',r.typical_rank.notna().sum(),'poc records',r.n_24hr_block_records.sum(),'sitedays',r.n_site_days.sum(),'sites',r.n_monitoring_sites.sum())