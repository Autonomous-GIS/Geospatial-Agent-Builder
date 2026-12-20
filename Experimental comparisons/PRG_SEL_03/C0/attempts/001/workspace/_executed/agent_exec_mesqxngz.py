import os
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'analysis.py')
s=open(p).read().replace('from shapely.ops import transform\n','import shapely\n').replace('county_m = transform(project, county_ll)','county_m = shapely.transform(county_ll, project, interleaved=False)').replace('road_m = transform(project, road)','road_m = shapely.transform(road, project, interleaved=False)')
open(p,'w').write(s)
