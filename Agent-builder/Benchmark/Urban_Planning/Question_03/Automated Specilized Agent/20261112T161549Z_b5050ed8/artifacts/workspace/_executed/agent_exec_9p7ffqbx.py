import os
ws=os.environ['AGENT_WORKSPACE']
print('files',os.listdir(ws))
p=os.path.join(ws,'_executed')
for f in sorted(os.listdir(p))[-2:]:
 if f.endswith('.stderr.txt'):
  print(f,open(os.path.join(p,f)).read()[:2000])