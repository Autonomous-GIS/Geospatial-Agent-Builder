import glob,os
w=os.environ['AGENT_WORKSPACE']; p=glob.glob(os.path.join(w,'_executed','agent_exec_2izcdkqq.py'))[0]; s=open(p).read()
for line in s.splitlines():
 if 'lbl' in line or 'takeaways' in line or 'v,xx in zip' in line: print(repr(line))
