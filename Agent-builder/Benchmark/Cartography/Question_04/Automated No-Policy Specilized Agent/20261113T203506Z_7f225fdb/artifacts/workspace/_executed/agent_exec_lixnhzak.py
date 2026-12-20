import os, shutil, json
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']
for f in ['brooklyn_older_draft_a.png','brooklyn_older_draft_b.png']:
 shutil.copy(os.path.join(d,f),os.path.join(w,f))
print(open(os.path.join(d,'nta_population_brooklyn.gpkg.metadata.json')).read())