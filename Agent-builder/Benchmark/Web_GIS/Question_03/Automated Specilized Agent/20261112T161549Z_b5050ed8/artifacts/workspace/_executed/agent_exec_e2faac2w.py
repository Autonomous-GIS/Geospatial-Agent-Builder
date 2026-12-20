import os,pathlib,subprocess,sys,time,urllib.request
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);APP=W/'brooklyn-webgis';port=8766
srv=subprocess.Popen([sys.executable,str(APP/'serve.py')],cwd=APP,env={**os.environ,'PORT':str(port)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 time.sleep(.6)
 cmd=['firefox','--headless','--window-size','1280,960','--screenshot',str(W/'map-preview.png'),f'http://127.0.0.1:{port}/']
 try:
  r=subprocess.run(cmd,capture_output=True,text=True,timeout=25)
  print('firefox rc',r.returncode,'screenshot exists',(W/'map-preview.png').exists(),'stderr',r.stderr[-500:])
 except Exception as e: print('firefox test failed',repr(e))
finally:srv.terminate();srv.wait(timeout=5)
