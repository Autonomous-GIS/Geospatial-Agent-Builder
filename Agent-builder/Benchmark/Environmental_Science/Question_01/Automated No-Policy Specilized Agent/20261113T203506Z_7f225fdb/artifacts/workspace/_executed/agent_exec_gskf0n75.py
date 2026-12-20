import os,pandas as pd
D=os.environ['AGENT_DATA_DIR']; c=pd.read_csv(os.path.join(D,'epa_pm25_2024_panjny_candidate_rows.csv'))
# key distinctions
print('standard annual 2024 rows',len(c[c['Pollutant Standard'].eq('PM25 Annual 2024')]),'unique sites',c[c['Pollutant Standard'].eq('PM25 Annual 2024')].site_key.nunique())
a=c[c['Pollutant Standard'].eq('PM25 Annual 2024')]
print('duration',a['Sample Duration'].value_counts().to_dict(),'complete',a['Completeness Indicator'].value_counts(dropna=False).to_dict(),'missing mean',a['Arithmetic Mean'].isna().sum())
print('annual 2024 sample cols')
print(a[['site_key','State Name','Sample Duration','Observation Count','Observation Percent','Completeness Indicator','Arithmetic Mean','Units of Measure']].head(12).to_string(index=False))
print('annual 2024 rows Y',len(a[a['Completeness Indicator'].eq('Y')]), 'sites',a[a['Completeness Indicator'].eq('Y')].site_key.nunique())
# eligible site IDs match candidate eligible rows? keys
print('candidate years',c.Year.unique(),'candidate parameter',c['Parameter Code'].value_counts().to_dict())