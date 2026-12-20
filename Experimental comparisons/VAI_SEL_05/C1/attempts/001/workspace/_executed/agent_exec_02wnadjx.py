from pathlib import Path
import os,pandas as pd,json
w=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(w/'results.csv'); d=pd.read_csv(inp/'pm25_daily.csv')
d['date_local']=pd.to_datetime(d.date_local)
x=d[(d.state_fips==48)&d.county_fips.isin([201,453])&(d.date_local.dt.year==2024)]
print('deliverables',[(f,(w/f).exists(),(w/f).stat().st_size if (w/f).exists() else None) for f in ['results.csv','decision_note.md','analysis.py']])
print('rows/source and basic',len(x),x.groupby('county_fips').site_num.nunique().to_dict(),x.groupby('county_fips').date_local.nunique().to_dict(),x.units.unique().tolist())
print('site coordinates consistency',x.groupby(['county_fips','site_num'])[['latitude','longitude']].nunique().max().max())
print('1h summary rows',r[(r.sample_duration=='1 HOUR')&(r.summary_method.isin(['equal_site_mean_min300_days_10months','equal_site_mean_of_site_means','median_site_mean']))][['county','summary_method','value','n_sites','min_days_per_site','max_days_per_site','harris_minus_travis']].to_dict('records'))
print('note words',len((w/'decision_note.md').read_text().split()))