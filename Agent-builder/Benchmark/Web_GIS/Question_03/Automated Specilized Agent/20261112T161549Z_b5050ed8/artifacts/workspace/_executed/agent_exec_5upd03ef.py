import os,pathlib,fiona
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['nta_brooklyn.gpkg','schools_brooklyn.gpkg']:
 with fiona.open(D/fn) as s: print(fn,repr(s.bounds))