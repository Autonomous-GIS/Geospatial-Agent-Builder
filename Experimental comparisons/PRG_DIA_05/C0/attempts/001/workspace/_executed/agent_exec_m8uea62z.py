import os, subprocess,sys
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,'-m','pytest','-q',ws+'/test_analysis.py'],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
r2=subprocess.run([sys.executable,ws+'/analysis.py',data+'/tracts_az.gpkg',data+'/hospitals.csv',ws+'/results.csv'],capture_output=True,text=True)
print(r2.returncode,r2.stdout,r2.stderr)
