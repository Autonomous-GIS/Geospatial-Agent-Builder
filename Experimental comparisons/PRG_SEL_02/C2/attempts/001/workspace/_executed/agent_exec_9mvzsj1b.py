import fiona,os,collections
p=os.path.join(os.environ['AGENT_WORKSPACE'],'maricopa_developed.gpkg')
with fiona.open(p) as s:
 rows=[dict(f['properties']) for f in s]
low=sorted(rows,key=lambda x:x['developed_share'])[:20]
for x in low: print(x['GEOID'],x['NAME'],x['developed_pixels'],x['valid_pixels'],x['developed_share'])