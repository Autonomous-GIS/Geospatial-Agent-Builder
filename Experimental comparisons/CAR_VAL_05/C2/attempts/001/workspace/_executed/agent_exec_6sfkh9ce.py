import pandas as pd, pathlib, os, json
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,nrows=8)
print(df.to_string(index=False)); print('\ncolumns:',list(df.columns))
print('county header', (pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson').read_text()[:500])
