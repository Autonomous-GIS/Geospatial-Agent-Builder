import subprocess,sys,os,time,pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
server=subprocess.Popen([sys.executable,'-m','http.server','8765','--bind','127.0.0.1','--directory',str(W)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
time.sleep(1)
print('server pid',server.pid,'url test')
import urllib.request
print(urllib.request.urlopen('http://127.0.0.1:8765/').status)
