import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'map_data.csv'); print(open(p).readline().strip()); print(open(p).readlines()[1][:30])