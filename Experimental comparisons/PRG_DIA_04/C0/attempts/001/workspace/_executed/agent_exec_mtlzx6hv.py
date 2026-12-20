# Reuse failed generated source text and repair nested note delimiter without retyping.
import os,glob
W=os.environ['AGENT_WORKSPACE']
p=glob.glob(os.path.join(W,'_executed','agent_exec_t1d1m3c0.py'))[0]
s=open(p).read()
# The generated source contains broken syntax; instead recover intended source from code cell impossible.
print('failed wrapper',p)