import json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p)); print(d.keys(),len(d['features'])); print([(f['properties'],f['geometry']['type']) for f in d['features'][:3]])
import rasterio
r=rasterio.open(os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_fl.tif'))
print(r.profile); print('bounds',r.bounds,'nodata',r.nodata,'dtype',r.dtypes,'count',r.count)
print('tags',r.tags()); print('band tags',r.tags(1))