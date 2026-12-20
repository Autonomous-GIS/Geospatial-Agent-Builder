import os, runpy
from pathlib import Path
os.environ['AGENT_DATA_DIR']=os.environ.get('AGENT_DATA_DIR','/tmp/gis_run_yzg7t9o_/input')
runpy.run_path(str(Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'),run_name='__main__')
print((Path(os.environ['AGENT_WORKSPACE'])/'results.csv').read_text()[:7000])