import os,pandas as pd,re
w=os.environ['AGENT_WORKSPACE'];print([(f,os.path.getsize(os.path.join(w,f))) for f in ['results.csv','decision_note.md','analysis.py']])
d=pd.read_csv(os.path.join(w,'results.csv')); n=d[d.typical_rank.notna()]
print('rows',len(d),'monitored',len(n),'rank integrity',n.typical_rank.min(),n.typical_rank.max(),n.max_rank.min(),n.max_rank.max(),'unranked blanks',d.loc[d.n_monitoring_sites==0,['typical_rank','max_rank']].isna().all().all())
print('support',n.n_monitoring_sites.sum(),n.n_site_days.sum(),n.n_monitored_dates.min(),n.n_monitored_dates.max())
note=open(os.path.join(w,'decision_note.md')).read(); print('note words',len(re.findall(r"\b[\w’'-]+\b",note)))