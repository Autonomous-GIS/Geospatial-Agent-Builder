import pandas as pd, pathlib, os
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'); D=D[D.state_fips.eq(42)].copy(); D['year']=pd.to_datetime(D.date_local).dt.year
# site POC duration stats; output per duration summary common count and thresholds
for dur,g in D.groupby('sample_duration'):
 z=g.groupby(['county_fips','site_num','poc','year']).date_local.agg(['size','nunique']).reset_index()
 pairs=z.pivot(index=['county_fips','site_num','poc'],columns='year',values='nunique').fillna(0)
 common=pairs[(pairs[2023]>0)&(pairs[2024]>0)]
 both_300=common[(common[2023]>=300)&(common[2024]>=300)]
 print('\n',dur,'strata',len(pairs),'common monitors',len(common),'common >=300 each',len(both_300),'unique sites common',common.reset_index()[['county_fips','site_num']].drop_duplicates().shape[0])
 print('counts common range 2023,24',common.min().to_dict(),common.median().to_dict(),common.max().to_dict())
 print('common by site/POC abbreviated:')
 print(common.to_string())
