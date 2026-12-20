import os
s=open(os.environ['AGENT_WORKSPACE']+'/analysis.py').read(); print('\n'.join(s.splitlines()[45:80]))