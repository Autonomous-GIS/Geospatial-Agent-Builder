import os,json
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 print('\n###',f,'bytes',os.path.getsize(p))
 if f.endswith('.json'):
  x=json.load(open(p)); print(json.dumps(x,indent=2)[:5000])
 else:
  x=json.load(open(p)); print('type',x.get('type'),'crs',x.get('crs'),'features',len(x.get('features',[])))
  for feat in x.get('features',[])[:3]: print(json.dumps(feat,ensure_ascii=False)[:1500])
