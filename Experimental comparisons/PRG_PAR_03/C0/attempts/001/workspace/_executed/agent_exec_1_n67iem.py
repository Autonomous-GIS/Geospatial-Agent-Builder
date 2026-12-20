import pandas as pd,json,os
p=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(p+'/hospitals.csv')
print(h.shape, h.columns.tolist());print(h.head().to_string())
g=json.load(open(p+'/counties.geojson'))
print(g.keys(),len(g.get('features',[])))
for x in g.get('features',[])[:2]:print(x.get('properties'))