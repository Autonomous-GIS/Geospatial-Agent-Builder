import os,json,glob
D=os.environ['AGENT_DATA_DIR']
for p in glob.glob(D+'/*metadata.json'):
 print('\n',os.path.basename(p)); print(open(p).read()[:5000])
import fiona
for p in glob.glob(D+'/*.gpkg'):
 print('\nFILE',os.path.basename(p),fiona.listlayers(p))
 for l in fiona.listlayers(p):
  with fiona.open(p,layer=l) as src: print(l,len(src),src.schema,src.crs)
