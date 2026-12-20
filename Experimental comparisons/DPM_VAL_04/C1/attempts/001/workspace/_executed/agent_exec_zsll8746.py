import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'); print(open(p).read().splitlines()[:3])