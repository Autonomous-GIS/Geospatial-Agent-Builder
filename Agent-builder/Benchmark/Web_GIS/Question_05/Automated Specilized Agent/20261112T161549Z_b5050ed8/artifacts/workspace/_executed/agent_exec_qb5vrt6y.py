import urllib.request, pathlib, os, json
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for fn in ['index.html','parks.geojson','schools.geojson','neighborhoods.geojson','park_nta_membership.json','school_nta_membership.json','nta_label_points.json']:
 r=urllib.request.urlopen('http://127.0.0.1:8765/'+fn); data=r.read();print(fn,r.status,len(data),r.headers.get_content_type())
