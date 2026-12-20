import os,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'areas.geojson')
with open(os.path.join(os.environ['AGENT_DATA_DIR'],'README.txt')) as f: print('README:\n',f.read())
with open(p) as f: d=json.load(f)
print('top keys',d.keys(),'features',len(d['features']))
for i,feat in enumerate(d['features']):
    print(i,feat.get('id'),feat['properties'],feat['geometry']['type'])
