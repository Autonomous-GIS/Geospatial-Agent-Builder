import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE']; f=w+'/analysis.py'; s=open(f).read().replace('pd.to_numeric(az.beds, errors="coerce")','pd.to_numeric(az.beds, errors="raise")'); open(f,'w').write(s)
r=subprocess.run([sys.executable,f,'--input-dir',os.environ['AGENT_DATA_DIR'],'--output',w+'/results.csv'],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
