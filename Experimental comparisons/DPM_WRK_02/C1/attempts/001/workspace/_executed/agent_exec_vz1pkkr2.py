import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'tract_road_inventory.csv')
with open(p) as f:
 print(f.readline().strip());print(f.readline().strip())