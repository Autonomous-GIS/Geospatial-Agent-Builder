import os,pandas as pd
c=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'epa_pm25_2024_panjny_candidate_rows.csv'))
cols=['site_key','State Name','Sample Duration','Pollutant Standard','Metric Used','Observation Percent','Completeness Indicator','Arithmetic Mean','Year']
for dur in c['Sample Duration'].unique():
 x=c[c['Sample Duration']==dur]
 print('\nDUR',dur,'n',len(x),'sitekeys',x.site_key.nunique())
 print(x[cols].drop_duplicates().head(4).to_string(index=False))
# Inspect unique 2024 annual standards
x=c[c['Pollutant Standard'].eq('PM25 Annual 2024')]
print('\nannual24',len(x),x.site_key.nunique(),x['Sample Duration'].value_counts().to_dict(),x['Metric Used'].value_counts().to_dict())
print(x[cols].drop_duplicates().head(10).to_string(index=False))