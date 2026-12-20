from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'_executed/agent_exec_n93nn8pq.py'
s=p.read_text().replace("note=f'''",'note=f"""',1)
s=s.replace("spatial assessment.\n'''\n(OUT/'decision_note.md')",'spatial assessment.\n"""\n(OUT/\'decision_note.md\')',1)
compile(s,'repaired_wrapper','exec')
exec(s)
