import os,re,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR']); h=(W/'corrected_local_explorer.html').read_text()
svc=json.load(open(D/'web_service_features.geojson'))['features']; mp=json.load(open(D/'web_map_features.geojson'))['features']; fc=json.load(open(W/'corrected_schools.geojson'))['features']
assert len(svc)==120 and len(mp)==106 and len(fc)==120
assert len({f['properties']['ATS'] for f in svc})==120 and len({f['properties']['ATS'] for f in mp})==106
by={f['properties']['ATS']:f for f in fc}
for f in fc:
 assert f['geometry']['type']=='Point'; x,y=f['geometry']['coordinates']; pr=f['properties']; assert abs(x-pr['Longitude'])<1e-8 and abs(y-pr['Latitude'])<1e-8 and -180<=x<=180 and -90<=y<=90
assert all(by[f['properties']['ATS']]==f for f in svc)
assert all(by[f['properties']['ATS']]==f for f in mp)
script=re.search(r'<script>(.*?)</script>',h,re.S).group(1)
match=re.search(r'const features=(\[.*?\]);',script,re.S); assert match
embedded=json.loads(match.group(1)); assert embedded==fc
assert not re.search(r'https?://',h)
print({'service':len(svc),'map':len(mp),'corrected':len(fc),'service_only':len(set(by)-{f['properties']['ATS'] for f in mp}),'embedded_equals_geojson':embedded==fc,'coordinates_match_attributes':True,'remote_urls':0,'html_bytes':(W/'corrected_local_explorer.html').stat().st_size})
