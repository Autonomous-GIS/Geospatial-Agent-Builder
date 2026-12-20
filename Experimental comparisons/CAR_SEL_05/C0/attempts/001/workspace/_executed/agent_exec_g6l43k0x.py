import os
print(open(os.environ['AGENT_WORKSPACE']+'/map_data.csv').read().splitlines()[:3])