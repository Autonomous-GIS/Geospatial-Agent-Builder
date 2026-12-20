import os,json,pandas as pd
w=os.environ['AGENT_WORKSPACE']; p=os.environ['AGENT_DATA_DIR']
a=pd.read_csv(os.path.join(p,'facility_snapshot_a.csv'),dtype=str,keep_default_na=False)
b=pd.read_csv(os.path.join(p,'facility_snapshot_b.csv'),dtype=str,keep_default_na=False)
s=json.load(open(os.path.join(w,'comparison_summary.json')))
ids_a=set(a.uid); ids_b=set(b.uid)
assert len(a)==10030 and len(b)==1433
assert a.uid.is_unique and b.uid.is_unique and a.uid.ne('').all() and b.uid.ne('').all()
assert set(a.boro)=={'BROOKLYN'} and set(b.boro)=={'BROOKLYN'}
assert len(ids_a&ids_b)==1433 and len(ids_a-ids_b)==8597 and len(ids_b-ids_a)==0
assert set(a.columns)-set(b.columns)=={'facname'} and set(b.columns)-set(a.columns)=={'facility_name'}
assert os.path.getsize(os.path.join(w,'matched_record_field_differences.csv'))>0
cd=pd.read_csv(os.path.join(w,'matched_record_field_differences.csv'),dtype=str)
assert len(cd)==0
onlya=pd.read_csv(os.path.join(w,'records_only_in_A.csv'),dtype=str)
onlyb=pd.read_csv(os.path.join(w,'records_only_in_B.csv'),dtype=str)
assert len(onlya)==8597 and len(onlyb)==0
print('Artifact/source audit passed; summary says:',s['interpretation'])
print('CSV has date-like columns?', [c for c in a.columns if 'date' in c.lower() or 'updated' in c.lower()])
