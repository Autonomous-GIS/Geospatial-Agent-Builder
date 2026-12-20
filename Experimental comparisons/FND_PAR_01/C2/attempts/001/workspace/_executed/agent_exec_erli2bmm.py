import os,subprocess,sys
p=subprocess.run([sys.executable,os.path.join(os.environ['AGENT_WORKSPACE'],'calculate_road_context.py')],capture_output=True,text=True,timeout=240)
print('exit',p.returncode); print(p.stdout); print(p.stderr[-4000:])