import os,subprocess,sys,csv,json
W=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(W,'analysis.py')],capture_output=True,text=True,timeout=300)
print('exit',p.returncode,'out',p.stdout,'err',p.stderr[-1000:])
if p.returncode==0:
 row=next(csv.DictReader(open(os.path.join(W,'map_data.csv'))))
 print('sha',row['source_sha256'],'versions',row['software_versions'])
 print('fields',len(row),'count',row['valid_cell_count'],'coverage',row['valid_pct_rasterized_inside'])
