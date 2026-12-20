import os,pathlib,subprocess,time,sys
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);APP=W/'brooklyn-webgis'
for x in ['geckodriver','firefox']: print(x,subprocess.run(['which',x],capture_output=True,text=True).stdout.strip())
