import pandas as pd,json,os,importlib.util
p=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(p+'/hospitals.csv')
print(d.state.value_counts().head(10))
print(d[d.state=='TX'].county.value_counts().head(30).to_string())
g=json.load(open(p+'/counties.geojson'))
print(g['features'][0]['geometry']['type'],g['features'][0]['geometry']['coordinates'][0][0][:3])
for x in ['geopandas','matplotlib','shapely','contextily','mpl_toolkits.basemap']:
 print(x,importlib.util.find_spec(x.split('.')[0]))