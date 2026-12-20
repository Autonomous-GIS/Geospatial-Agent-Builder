import pandas as pd, pathlib, os, json
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['pm25_daily.csv','county_population.csv']:
 df=pd.read_csv(p/f,nrows=6); print('\n',f,df.dtypes.to_dict()); print(df.to_string(index=False))
