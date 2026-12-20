from pathlib import Path
import os
s=(Path(os.environ['AGENT_WORKSPACE'])/'_executed/agent_exec_n93nn8pq.py').read_text()
print(s[-1200:])