import pandas as pd, os
from pathlib import Path
f=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'); f=f[f.state_fips.eq(12)].copy()
keys=['state_fips','county_fips','site_num','poc','date_local']
print(pd.crosstab(f.sample_duration, f.groupby(keys).sample_duration.transform(lambda s: '|'.join(sorted(set(s))))).iloc[:,:8])
# monitor duration combinations unique
m=f.groupby(keys[:4]).sample_duration.apply(lambda x: ','.join(sorted(set(x))))
print('\ncombinations',m.value_counts().to_dict())
# dates cross duration pair
wide=f.pivot_table(index=keys,columns='sample_duration',values='pm25_daily_mean',aggfunc='mean')
print('records coverage',wide.notna().sum().to_dict())
pair=wide.dropna(subset=['1 HOUR','24-HR BLK AVG'])
print('paired',len(pair),'difference describe', (pair['1 HOUR']-pair['24-HR BLK AVG']).describe().to_dict())
