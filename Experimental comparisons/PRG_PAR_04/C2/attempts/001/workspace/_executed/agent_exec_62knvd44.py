import pathlib
p=pathlib.Path('_executed/agent_exec_whlsrlqt.py')
s=p.read_text()
s=s.replace("note = f'''", 'note = f"""')
s=s.replace("\\n'''\\n    if len(note.split())", '\\n\"\"\"\\n    if len(note.split())')
# wrapper raw code has actual newline sequence? inspect anchor
if "note = f\"\"\"" not in s: raise SystemExit('opening replacement failed')
p.write_text(s)
# compile before execute
compile(s,str(p),'exec')
exec(compile(s,str(p),'exec'))