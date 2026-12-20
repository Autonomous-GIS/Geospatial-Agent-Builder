import glob,os
p=glob.glob(os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_n58pc0x5.py'))[0]; l=open(p).read().splitlines()
for i in range(72,117): print(i+1,len(l[i])-len(l[i].lstrip()),l[i].lstrip()[:70])