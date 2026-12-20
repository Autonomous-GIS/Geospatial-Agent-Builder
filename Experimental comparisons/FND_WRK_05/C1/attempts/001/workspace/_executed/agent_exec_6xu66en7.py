import os,runpy
os.environ['AGENT_DATA_DIR']=os.environ.get('AGENT_DATA_DIR','/tmp/gis_run_yd3mjqgr/input')
runpy.run_path(os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'),run_name='__main__')