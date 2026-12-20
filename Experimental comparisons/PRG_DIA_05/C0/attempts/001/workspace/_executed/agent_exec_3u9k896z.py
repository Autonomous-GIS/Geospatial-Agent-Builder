import os
print(open(os.environ['AGENT_WORKSPACE']+'/results.csv').readline()); print(open(os.environ['AGENT_WORKSPACE']+'/results.csv').readlines()[1][:100])