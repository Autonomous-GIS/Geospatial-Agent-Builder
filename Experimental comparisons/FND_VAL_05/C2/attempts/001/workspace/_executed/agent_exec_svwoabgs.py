from pathlib import Path
import os
s=(Path(os.environ['AGENT_WORKSPACE'])/'_executed/agent_exec_n93nn8pq.py').read_text()
for i in [i for i in range(len(s)) if s.startswith("'''",i)]: print(i,repr(s[i-50:i+70]))
