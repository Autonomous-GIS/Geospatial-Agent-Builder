import os,pathlib,pandas as pd,subprocess
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for n in ['analysis.py','results.csv','decision_note.md']:
 p=ws/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
r=pd.read_csv(ws/'results.csv'); note=(ws/'decision_note.md').read_text()
print('rows/cols',r.shape,'unique counties',r.county_fips.nunique(),'rank sequences complete',sorted(r.extreme_rank.tolist())==list(range(1,len(r)+1)),sorted(r.typical_rank.tolist())==list(range(1,len(r)+1)))
print('spearman',r.extreme_rank.corr(r.typical_rank,method='spearman'),'kendall',r.extreme_rank.corr(r.typical_rank,method='kendall'),'note words',len(note.split()))
print('extreme leaders',r.nsmallest(3,'extreme_rank')[['county_name','extreme_max_daily_ug_m3_lc','extreme_rank']].to_dict('records'))
print('typical leaders',r.nsmallest(3,'typical_rank')[['county_name','typical_mean_site_year_ug_m3_lc','typical_rank']].to_dict('records'))
print('support total',r.n_physical_sites.sum(),r.site_days_total.sum(),'min',r.min_site_days.min(),'max',r.max_site_days.max())
