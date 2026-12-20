import os,runpy
ws=os.environ['AGENT_WORKSPACE']; os.environ['AGENT_DATA_DIR']='/tmp/gis_run_c8g9k96v/input'; os.environ['AGENT_WORKSPACE']=ws
runpy.run_path(os.path.join(ws,'analysis.py'),run_name='__main__')
n=open(os.path.join(ws,'decision_note.md')).read(); print('words',len(n.split())); print([x for x in n.splitlines() if 'Representative-point nearest' in x][0])