import pyogrio, os
b=os.environ['AGENT_DATA_DIR']
for f,l in [('roads_az.gpkg','roads'),('tracts_az.gpkg','tracts')]:
 print(f,pyogrio.read_info(os.path.join(b,f),layer=l))
