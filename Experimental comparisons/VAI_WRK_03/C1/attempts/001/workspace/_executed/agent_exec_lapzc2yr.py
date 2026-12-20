import pandas as pd, json, os
from shapely.geometry import shape, Point
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(D,'hospitals.csv'))
j=json.load(open(os.path.join(D,'counties.geojson')))
f=[x for x in j['features'] if x['properties']['GEOID']=='42027']
print('geo',len(f), f[0]['properties'] if f else None)
g=shape(f[0]['geometry'])
h['point_inside_centre']=[g.covers(Point(x,y)) for x,y in zip(h.longitude,h.latitude)]
print('reported county Centre',h[(h.state=='PA')&(h.county_fips==42027)].to_string(index=False))
print('\ninside county:',h[h.point_inside_centre].to_string(index=False))
print('\nPA discrepancies',h[(h.state=='PA')&((h.county_fips==42027)|h.point_inside_centre)][['hospital_id','name','county','county_fips','latitude','longitude','beds','type','status','point_inside_centre']].to_string(index=False))
