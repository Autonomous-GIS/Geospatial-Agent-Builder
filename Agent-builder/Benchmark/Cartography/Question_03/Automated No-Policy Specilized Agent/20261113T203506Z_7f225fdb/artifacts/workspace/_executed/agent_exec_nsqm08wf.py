import glob,os
p=glob.glob(os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_n58pc0x5.py'))[0]; ls=open(p).read().splitlines()
for i,l in enumerate(ls):
 if '.697' in l: print(i+1,l)