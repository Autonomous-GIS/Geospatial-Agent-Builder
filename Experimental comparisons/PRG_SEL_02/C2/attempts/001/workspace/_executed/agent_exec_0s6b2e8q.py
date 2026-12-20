import os,fiona,collections,numpy as np
p=os.path.join(os.environ['AGENT_WORKSPACE'],'maricopa_developed.gpkg')
with fiona.open(p,layer='tracts') as s:
 rows=[dict(f['properties']) for f in s]
print('share first',[(x['GEOID'],x['developed_pixels'],x['valid_pixels'],x['developed_share']) for x in rows[:10]])
print('distribution',collections.Counter(round(x['developed_share'],2) for x in rows).most_common(15))
print('zero/nonzero',sum(x['developed_pixels']==0 for x in rows),sum(x['developed_share']==1 for x in rows))
print('weighted',sum(x['developed_pixels'] for x in rows)/sum(x['valid_pixels'] for x in rows),'avg',np.mean([x['developed_share'] for x in rows]))