import os,pandas as pd
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
pa=D[D.state_fips.eq(42)].copy()
key=['county_fips','site_num','poc','date_local']
p=pa.pivot_table(index=key,columns='sample_duration',values='pm25_daily_mean',aggfunc='count',fill_value=0)
print('key number',len(p),'duration overlap patterns')
cols=list(p.columns)
print(p.groupby(cols).size().sort_values(ascending=False).head(20).to_string())
# rows for overlapping 1h & block values
q=pa.pivot_table(index=key,columns='sample_duration',values='pm25_daily_mean',aggfunc='mean')
for a,b in [('1 HOUR','24-HR BLK AVG'),('24 HOUR','24-HR BLK AVG'),('1 HOUR','24 HOUR')]:
 s=q[[a,b]].dropna()
 print(a,b,'n',len(s),'same',sum((s[a]-s[b]).abs()<1e-8),'corr',s.corr().iloc[0,1], 'diff median', (s[a]-s[b]).median(), 'max abs', (s[a]-s[b]).abs().max())
print('POCs per site',pa.groupby(['county_fips','site_num']).poc.nunique().describe().to_dict())
print('unique coords sites',pa.groupby(['county_fips','site_num'])[['latitude','longitude']].first().head(30).to_string())
