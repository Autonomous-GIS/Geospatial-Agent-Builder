import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'tract_road_method_comparison.csv')
with open(p) as f: print(f.readline().strip()); print(f.readline().strip())