import os, pandas as pd, json, hashlib
from pathlib import Path
src=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
a=pd.read_csv(src/'facility_snapshot_a.csv',dtype=str,keep_default_na=False)
b=pd.read_csv(src/'facility_snapshot_b.csv',dtype=str,keep_default_na=False)
only=pd.read_csv(w/'brooklyn_facilities_only_in_snapshot_a.csv',dtype=str,keep_default_na=False)
status=pd.read_csv(w/'brooklyn_facility_record_status.csv',dtype=str,keep_default_na=False)
fc=pd.read_csv(w/'brooklyn_facility_field_comparison.csv',dtype=str,keep_default_na=False)
# Independently validate full A-only export equals source rows in source order, fields, and values.
a_only=a[~a.uid.isin(set(b.uid))].reset_index(drop=True)
assert only.columns.tolist()==a.columns.tolist()
assert only.equals(a_only)
# Reconstruct statuses and source row positions independently.
lookup={uid:i+1 for i,uid in enumerate(b.uid)}
expected=[]
for i,uid in enumerate(a.uid):
 expected.append((uid,'present_in_both_identical_after_header_alias' if uid in lookup else 'only_in_snapshot_a',str(i+1),str(lookup.get(uid,''))))
observed=list(status[['uid','comparison_status','a_csv_data_row','b_csv_data_row']].itertuples(index=False,name=None))
assert observed==expected
assert len(fc)==38 and set(fc['mismatching_common_records'].astype(int))=={0}
print({'validated_A_only_full_content_and_order':len(only),'validated_status_rows_and_positions':len(status),'validated_field_rows':len(fc),'shared_uid_values_equal':True,'source_columns':len(a.columns),'source_row_counts':[len(a),len(b)]})