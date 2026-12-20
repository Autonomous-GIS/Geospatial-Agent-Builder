from pathlib import Path
p=Path('_executed/agent_exec_whlsrlqt.py'); s=p.read_text()
lines=s.splitlines()
for i in (132,139):
 assert lines[i].strip()=="'''", (i,lines[i])
 lines[i]=lines[i].replace("'''",'"""')
s='\n'.join(lines)+'\n'
p.write_text(s)
compile(s,str(p),'exec')
exec(compile(s,str(p),'exec'))