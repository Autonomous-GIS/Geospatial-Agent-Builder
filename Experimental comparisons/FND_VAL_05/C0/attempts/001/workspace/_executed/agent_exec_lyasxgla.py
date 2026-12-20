import os
line=[x for x in open(os.environ['AGENT_WORKSPACE']+'/analysis.py') if 'str.replace' in x][0]; print(line); print(repr(line))