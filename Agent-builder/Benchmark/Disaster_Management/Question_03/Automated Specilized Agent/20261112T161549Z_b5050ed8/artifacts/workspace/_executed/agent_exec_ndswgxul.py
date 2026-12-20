import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec__904oqm6.py')
s=open(p).read().replace('tract.pop*tract.geometry.intersection(fu).area/tract.area',"tract['pop']*tract.geometry.intersection(fu).area/tract.area")
exec(s)