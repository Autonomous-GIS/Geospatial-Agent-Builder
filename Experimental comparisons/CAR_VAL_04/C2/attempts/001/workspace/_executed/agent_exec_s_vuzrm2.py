import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); lines=open(p).read().splitlines(); print('\n'.join(f'{i+1}: {lines[i]}' for i in range(118,160)))