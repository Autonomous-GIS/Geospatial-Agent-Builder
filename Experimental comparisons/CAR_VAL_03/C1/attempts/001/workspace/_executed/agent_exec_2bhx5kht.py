import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p)
k=d[(d.state_fips==53)&(d.county_fips==33)]
k24=k[k.date_local.str.startswith('2024')]
print('King 2024 rows',len(k24),'duration counts',k24.sample_duration.value_counts().to_dict())
print(k24.groupby(['site_num','poc']).agg(rows=('date_local','size'),days=('date_local','nunique'),durations=('sample_duration',lambda s:','.join(sorted(s.unique()))),start=('date_local','min'),end=('date_local','max')).to_string())
print('\nexamples multi day records')
print(k24[k24.site_num==57].sort_values(['date_local','poc']).head(20).to_string(index=False))
