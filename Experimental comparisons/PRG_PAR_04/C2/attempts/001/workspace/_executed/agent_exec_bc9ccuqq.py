from pathlib import Path
p=Path('_executed/agent_exec_whlsrlqt.py'); s=p.read_text()
s=s.replace("note += f'''\\nStatistics", 'note += f"""\\nStatistics')
p.write_text(s)
compile(s,str(p),'exec')
exec(compile(s,str(p),'exec'))