import fiona, collections, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_pa.gpkg')
with fiona.open(p) as src:
 c=collections.Counter(f['properties']['county_geoid'] for f in src)
print(c.most_common(5), 'centre count',c['42027'])