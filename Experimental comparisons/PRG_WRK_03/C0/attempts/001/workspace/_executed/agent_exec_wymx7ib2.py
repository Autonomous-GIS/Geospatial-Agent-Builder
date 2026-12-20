import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr)
if r.returncode==0:
 import pandas as pd
 d=pd.read_csv(os.path.join(w,'results.csv')); print(d.tail(1).to_string(index=False)); print(d[['county','recorded_open_hospital_count','open_hospitals_with_unknown_beds','known_bed_capacity','known_beds_per_1000_residents']].to_string(index=False))