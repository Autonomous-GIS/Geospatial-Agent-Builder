import os, runpy
os.environ['AGENT_DATA_DIR']=os.environ['AGENT_DATA_DIR']; runpy.run_path(os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'),run_name='__main__')