import os, pandas as pd
w=os.environ['AGENT_WORKSPACE']
print(open(w+'/analysis.md').read()[:1800])
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['tract_roads_population.csv','analysis.md']])