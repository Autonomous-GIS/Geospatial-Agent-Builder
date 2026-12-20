import os
ws=os.environ['AGENT_WORKSPACE']
print(open(os.path.join(ws,'results.csv')).read())