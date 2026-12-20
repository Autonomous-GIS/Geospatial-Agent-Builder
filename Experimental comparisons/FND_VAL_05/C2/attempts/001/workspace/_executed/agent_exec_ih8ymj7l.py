from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'_executed/agent_exec_n93nn8pq.py'
s=p.read_text()
print(s.count("note=f'''"), s.count("'''"), s[s.find('**Decision**')-40:s.find('**Decision**')+250])