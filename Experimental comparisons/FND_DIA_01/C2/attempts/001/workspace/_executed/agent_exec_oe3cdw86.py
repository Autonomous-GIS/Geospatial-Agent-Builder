from pathlib import Path
p=Path('_executed/agent_exec_ou75uti2.py')
s=p.read_text().replace('r.rank.notna()',"r['rank'].notna()").replace('r.rank.isna()',"r['rank'].isna()")
exec(compile(s,str(p),'exec'))