import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read(); s=s.replace('keep = roads.geometry.notna().to_numpy() & (~roads.geometry.is_empty).to_numpy()\nroads = roads.loc[keep].copy()', 'roads = roads.loc[roads.geometry.length > 0].copy()')
open(p,'w').write(s)
