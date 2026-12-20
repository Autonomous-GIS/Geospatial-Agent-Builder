import os, runpy
os.environ['AGENT_DATA_DIR']='/tmp/gis_run_c8g9k96v/input'
os.environ['AGENT_WORKSPACE']='/tmp/gis_run_c8g9k96v/workspace'
runpy.run_path(os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'),run_name='__main__')