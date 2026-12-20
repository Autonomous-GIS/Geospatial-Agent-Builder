import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
print(os.path.getsize(p)); df=pd.read_csv(p,nrows=8); print(df.to_string()); print(df.columns.tolist())
print(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')).read()[:500])