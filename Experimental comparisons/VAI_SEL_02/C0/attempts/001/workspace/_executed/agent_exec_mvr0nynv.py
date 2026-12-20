import os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
print(os.path.getsize(p))
with open(p) as f:
 for _ in range(8): print(f.readline().rstrip()[:1000])