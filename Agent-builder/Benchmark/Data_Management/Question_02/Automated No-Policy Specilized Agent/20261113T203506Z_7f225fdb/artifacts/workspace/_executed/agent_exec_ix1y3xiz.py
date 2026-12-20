import pandas as pd, os, json
p=os.environ['AGENT_DATA_DIR']
for fn in ['facility_snapshot_a.csv','facility_snapshot_b.csv']:
 d=pd.read_csv(os.path.join(p,fn),dtype=str,keep_default_na=False)
 print('\n',fn,'shape',d.shape,'columns',list(d.columns))
 print(d.head(4).to_string(index=False))
 print('empty per col',d.eq('').sum().to_dict())