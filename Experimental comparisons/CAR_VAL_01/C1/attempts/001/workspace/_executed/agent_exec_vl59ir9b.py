import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'map_check.md')
s=open(p,encoding='utf-8').read().replace('support a internally consistent pixel-area tabulation','support an internally consistent pixel-area tabulation')
open(p,'w',encoding='utf-8').write(s)
print('fixed; bytes',os.path.getsize(p))