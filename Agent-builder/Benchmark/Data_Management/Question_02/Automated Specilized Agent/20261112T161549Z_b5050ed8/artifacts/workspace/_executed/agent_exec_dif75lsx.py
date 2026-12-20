import os,pandas as pd, numpy as np, json, collections
base=os.environ['AGENT_DATA_DIR']; A=pd.read_csv(os.path.join(base,'facility_snapshot_a.csv'),dtype=str,keep_default_na=False).set_index('uid'); B=pd.read_csv(os.path.join(base,'facility_snapshot_b.csv'),dtype=str,keep_default_na=False).set_index('uid')
mapA={c:c for c in A.columns}; mapA['facname']='facility_name'
fields=list(B.columns)
# ensure align names
changes=collections.Counter(); examples={}; cell_diffs=[]; row_fields=collections.Counter()
for uid in B.index:
 diffs=[]
 for cb in fields:
  ca='facname' if cb=='facility_name' else cb
  va=A.at[uid,ca]; vb=B.at[uid,cb]
  if va!=vb:
   changes[cb]+=1; diffs.append(cb)
   if cb not in examples: examples[cb]=[]
   if len(examples[cb])<3: examples[cb].append((uid,va,vb))
   cell_diffs.append((uid,cb,va,vb))
 if diffs: row_fields[len(diffs)]+=1
print('fields changed record count:')
print(json.dumps(dict(changes),indent=2))
print('rows by number changed fields',dict(sorted(row_fields.items())))
print('total cell diffs',len(cell_diffs),'fully equal records after name alias',1433-sum(row_fields.values()))
print('examples',json.dumps(examples,indent=2))