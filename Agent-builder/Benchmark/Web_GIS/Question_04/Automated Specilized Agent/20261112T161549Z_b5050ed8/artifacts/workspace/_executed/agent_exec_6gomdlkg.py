import json,os,collections,math
D=os.environ['AGENT_DATA_DIR']; A=json.load(open(os.path.join(D,'web_service_features.geojson')))['features']; B=json.load(open(os.path.join(D,'web_map_features.geojson')))['features']
a={f['properties']['web_id']:f for f in A}; b={f['properties']['web_id']:f for f in B}
shared=sorted(a.keys()&b.keys())
print('shared',len(shared))
fields=sorted(set().union(*(set(a[k]['properties'])|set(b[k]['properties']) for k in shared)))
for field in fields:
 diffs=[]
 for k in shared:
  av=a[k]['properties'].get(field); bv=b[k]['properties'].get(field)
  if av!=bv: diffs.append((k,av,bv))
 print(field,'diffs',len(diffs),diffs[:10])
geomdiff=[]
for k in shared:
 if a[k]['geometry']!=b[k]['geometry']: geomdiff.append(k)
print('geom json differs',len(geomdiff),geomdiff[:30])
# coordinate delta details
for k in geomdiff[:30]:
 pa=a[k]['geometry']['coordinates']; pb=b[k]['geometry']['coordinates']
 print(k, pa,pb,'delta',pb[0]-pa[0],pb[1]-pa[1], 'props',a[k]['properties']['ATS'])
# verify property Lat Lon compare geometry, bbox
for nm,fs in [('service',A),('map',B)]:
 errs=[]
 for f in fs:
  p=f['properties']; xy=f['geometry']['coordinates']
  if abs(p['Longitude']-xy[0])>1e-8 or abs(p['Latitude']-xy[1])>1e-8: errs.append((p['ATS'],p['Longitude'],p['Latitude'],xy))
 print(nm,'property geometry mismatches tol1e-8',len(errs),errs[:10])
