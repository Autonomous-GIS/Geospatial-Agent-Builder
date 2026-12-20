import os,fiona,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'H02_regional.gpkg')
with fiona.open(p,layer='H02_regional') as s:
 for f in s:
  p=dict(f['properties'])
  if p['huc12']=='020503061201':
   print({k:p[k] for k in ['tnmid','metasourceid','sourcedatadesc','sourceoriginator','sourcefeatureid','loaddate','source_layer','globalid','areasqkm','areaacres','noncontributingareasqkm']})
