import glob,os
p=glob.glob(os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_n58pc0x5.py'))[0]
for i,l in enumerate(open(p).read().splitlines(),1):
 if 31<=i<=62: print(i,l)