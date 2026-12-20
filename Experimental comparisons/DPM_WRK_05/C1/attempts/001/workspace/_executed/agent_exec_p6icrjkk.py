import os,runpy,pathlib,time
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; t=time.time();runpy.run_path(str(p),run_name='__main__');print('elapsed sec',round(time.time()-t,2))