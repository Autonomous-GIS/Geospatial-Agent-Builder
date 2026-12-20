import os,re,json,collections
from pathlib import Path
from shapely.geometry import shape
w=Path(os.environ['AGENT_WORKSPACE']);p=w/'brooklyn_park_school_explorer.html';s=p.read_text()
m=re.search(r'const DATA=(\{.*?\});\n\(function',s,re.S);assert m
D=json.loads(m.group(1))
assert (len(D['ntas']['features']),len(D['parks']['features']),len(D['schools']['features']))==(69,628,600)
assert sum(f['properties']['parks'] for f in D['ntas']['features'])==628
assert sum(f['properties']['schools'] for f in D['ntas']['features'])==600
for layer in D.values():
 for feat in layer['features']: assert shape(feat['geometry']).is_valid and not shape(feat['geometry']).is_empty
assert "baseTiles.on('tileerror'" in s and "toggle.checked=true;const code" in s
assert 'public accessibility is not certified' in s
assert 'role="status" id="basemapStatus"' not in s  # IDs intentionally not in that order, check separate
assert 'id="basemapStatus" role="status"' in s
print('PASS: embedded payload parses; counts reconcile; all generated geometries valid; basemap and focus patches present; bytes',p.stat().st_size)
