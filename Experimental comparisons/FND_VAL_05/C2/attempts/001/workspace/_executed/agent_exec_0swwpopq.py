import runpy, os
from pathlib import Path
runpy.run_path(str(Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'),run_name='__main__')