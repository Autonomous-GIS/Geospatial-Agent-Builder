import os, fiona
p=os.path.join(os.environ['AGENT_DATA_DIR'],'H02_regional.gpkg')
with fiona.open(p) as src:
 for ft in src:
  q=dict(ft['properties'])
  print(q['huc12'],repr(q['name']),q['areasqkm'],q['areaacres'],q['noncontributingareasqkm'],q['states'],q['tohuc'])