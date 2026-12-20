import pandas as pd, json, os, geopandas as gpd
root=os.environ['AGENT_DATA_DIR']
pd.set_option('display.max_columns',30)
df=pd.read_csv(os.path.join(root,'hospitals.csv'))
print(df.shape, df.dtypes.to_dict()); print(df.head(6).to_string())
with open(os.path.join(root,'counties.geojson')) as f: x=json.load(f)
print(x.keys(),len(x['features'])); print(x['features'][0].keys()); print(x['features'][0]['properties'])
print('geopandas',gpd.__version__)