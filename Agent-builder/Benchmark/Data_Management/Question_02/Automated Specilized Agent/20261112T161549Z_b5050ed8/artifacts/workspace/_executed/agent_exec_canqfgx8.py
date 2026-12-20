import os,pandas as pd,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
status=pd.read_csv(w/'brooklyn_facility_record_status.csv',dtype=str,keep_default_na=False)
only=pd.read_csv(w/'brooklyn_facilities_only_in_snapshot_a.csv',dtype=str,keep_default_na=False)
fields=pd.read_csv(w/'brooklyn_facility_field_comparison.csv',dtype=str,keep_default_na=False)
s=json.loads((w/'brooklyn_facility_comparison_summary.json').read_text())
print({'status_rows':len(status),'status_counts':status.comparison_status.value_counts().to_dict(),'A_only_export_rows':len(only),'A_only_uid_unique':only.uid.is_unique,'field_rows':len(fields),'field_mismatches_total':int(fields.mismatching_common_records.astype(int).sum()),'summary_counts':s['results']})