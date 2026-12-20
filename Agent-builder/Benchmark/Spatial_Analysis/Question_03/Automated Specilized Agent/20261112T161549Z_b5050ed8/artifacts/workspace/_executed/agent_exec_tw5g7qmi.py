import os,json,glob
D=os.environ['AGENT_DATA_DIR']
for f in glob.glob(D+'/*'):
 print('\n',os.path.basename(f))
 if f.endswith('json'):
  print(open(f).read()[:5000])
