import os
w=os.environ['AGENT_WORKSPACE']
for f in ['tiled_roads.py','tiling_comparison.csv','diagnostics.md']:
 print(f,os.path.getsize(os.path.join(w,f)))