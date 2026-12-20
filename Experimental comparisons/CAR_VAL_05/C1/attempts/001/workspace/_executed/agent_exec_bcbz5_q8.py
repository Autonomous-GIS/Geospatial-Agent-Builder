import pandas as pd, pathlib, os, json
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,nrows=8); print(df.to_string(index=False)); print(pd.read_csv(p,nrows=0).columns.tolist())
print((pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson').read_text()[:500])