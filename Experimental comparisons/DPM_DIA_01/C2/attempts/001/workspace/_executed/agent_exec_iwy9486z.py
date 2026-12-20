from pathlib import Path
p=Path('_executed/agent_exec_s5ta2ct_.py')
s=p.read_text().replace("kept=kept.join(flags,on='source_fid')","kept=kept.join(flags)")
exec(compile(s,str(p),'exec'))