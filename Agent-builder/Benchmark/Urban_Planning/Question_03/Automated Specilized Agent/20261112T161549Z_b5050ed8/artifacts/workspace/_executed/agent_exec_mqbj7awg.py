import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'_executed')
for f in os.listdir(p):
 if f.endswith('.stderr.txt'):
  s=open(os.path.join(p,f)).read()
  if s: print(f,s[:2500])