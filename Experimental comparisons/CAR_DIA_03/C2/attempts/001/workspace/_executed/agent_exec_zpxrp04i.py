import os,pandas as pd,json
b=os.environ['AGENT_DATA_DIR']; p=os.path.join(b,'hospitals.csv'); df=pd.read_csv(p)
print(df.shape, df.columns.tolist()); print(df.head(8).to_string(index=False)); print(df.dtypes.to_string());
g=json.load(open(os.path.join(b,'counties.geojson'))); print(g.keys(),len(g['features'])); print(g.get('crs')); print(g['features'][0]['properties'])