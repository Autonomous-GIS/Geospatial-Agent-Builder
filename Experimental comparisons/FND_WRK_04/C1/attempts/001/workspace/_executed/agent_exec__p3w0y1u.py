import pandas as pd, os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR'])
for f in ['pm25_daily.csv','county_population.csv']:
 d=pd.read_csv(b/f,nrows=5); print('\n',f,d.columns.tolist()); print(d.to_string(index=False))
df=pd.read_csv(b/'pm25_daily.csv')
print('\nshape',df.shape); print(df.dtypes); print(df.head(3).to_string(index=False)); print(df.describe(include='all').to_string())