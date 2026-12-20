import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
obj=json.load(open(p)); print(obj.keys(),len(obj.get('features',[]))); print(obj['features'][0]['properties'])