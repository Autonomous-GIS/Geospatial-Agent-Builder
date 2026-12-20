from pathlib import Path
import pandas as pd, os
p=Path(os.environ['AGENT_WORKSPACE'])/'wa_pm25_year_comparison.csv'
t=pd.read_csv(p)
for c in ['n_days_2023','n_days_2024']:
 t[c]=t[c].astype('Int64')
t.to_csv(p,index=False,na_rep='')
print('sizes',[(x.name,x.stat().st_size) for x in [p,p.with_name('recommendation.md')]])
z=pd.read_csv(p)
print(z.shape, z.columns.tolist())
print('states',z.state_fips.unique(),'locations',z.shape[0],'eligible',z.paired_75pct_eligible.sum(),'missing annual means',z[['annual_mean_2023','annual_mean_2024']].isna().sum().to_dict())
print('integrity eligible delta',((z.loc[z.paired_75pct_eligible,'annual_mean_2024']-z.loc[z.paired_75pct_eligible,'annual_mean_2023'])-z.loc[z.paired_75pct_eligible,'change_2024_minus_2023_ug_m3']).abs().max())
print('head lines\n',p.read_text().splitlines()[:3])