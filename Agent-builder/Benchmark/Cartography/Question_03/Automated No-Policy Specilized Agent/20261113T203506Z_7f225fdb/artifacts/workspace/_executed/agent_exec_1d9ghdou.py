import glob,os
p=glob.glob(os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_n58pc0x5.py'))[0]
s=open(p).read()
print(s[:700], '\n---TAIL---\n',s[-500:])