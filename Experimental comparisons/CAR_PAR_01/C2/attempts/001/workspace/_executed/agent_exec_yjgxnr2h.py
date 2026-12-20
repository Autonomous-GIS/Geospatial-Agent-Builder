import pathlib,os
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=ws/'_executed/agent_exec_8fm6rn9e.py'; s=p.read_text()
assert 'zcalc=np.where(valid,z,0.)' in s
s=s.replace('zcalc=np.where(valid,z,0.)','zcalc=np.where(valid,z,np.nan)')
p.write_text(s); exec(compile(s,str(p),'exec'))
