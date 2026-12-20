from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'_executed/agent_exec_n93nn8pq.py'
print(p.read_text()[:400])