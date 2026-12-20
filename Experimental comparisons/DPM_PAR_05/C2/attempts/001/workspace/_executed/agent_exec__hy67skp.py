import os, pathlib, runpy
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
runpy.run_path(str(p),run_name='__main__')