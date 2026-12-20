from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
src=w/'_executed/agent_exec_cec9pj55.py'
code=src.read_text()
code=code.replace('row.name_right','row.index_right')
exec(compile(code,str(src),'exec'))