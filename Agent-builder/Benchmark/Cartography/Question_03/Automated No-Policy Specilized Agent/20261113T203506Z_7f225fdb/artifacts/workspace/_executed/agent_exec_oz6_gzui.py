import glob,os
p=glob.glob(os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_n58pc0x5.py'))[0]; s=open(p).read().splitlines()
for i in range(70,118):print(i+1,repr(s[i]))