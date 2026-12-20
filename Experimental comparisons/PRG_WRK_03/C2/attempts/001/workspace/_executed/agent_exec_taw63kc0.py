import os,subprocess,pathlib,hashlib,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR']); out=w/'results.csv'
for i in range(2):
 r=subprocess.run(['python',str(w/'analysis.py'),'--data-dir',str(d),'--output',str(out)],capture_output=True,text=True)
 print('run',i,r.returncode,r.stdout.strip(),r.stderr.strip())
 if r.returncode: raise SystemExit(1)
 if i==0: h=hashlib.sha256(out.read_bytes()).hexdigest()
 else: print('reproducible',h==hashlib.sha256(out.read_bytes()).hexdigest())
df=pd.read_csv(out,dtype={'county_fips':'string'}); print(df.dtypes.to_dict()); print(df.tail(1).to_dict('records')[0]); print('county count',len(df[df.geography_type=='COUNTY']),'greenlee',df[df.county_fips=='04011'].to_dict('records'))
