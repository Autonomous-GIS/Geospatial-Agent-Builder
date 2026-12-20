from pathlib import Path
import os,json
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'skill_task_state.json'; s=json.loads(p.read_text())
s['validation_gates'].update({'unique_dates_and_duplicate_check':'passed (122 unique dates; no duplicates; daily continuity from 2021-08-01 to 2021-11-30)','csv_measure_column_consistency':'passed (discharge_cfs equals supplied 00060_00003 column on all rows; all 122 qualifiers A)','statistics_recomputed':'passed (min 118, median 382.5, mean 631.7131, linear-interpolated q90 910.2, q95 1643, max 13800 cfs on 2021-09-02; 11 days >1000 cfs)','artifact_presence':'passed (hydrograph PNG and state JSON exist)'})
s['verified_evidence']['huc8_to_huc12_area_ratio']=45.13697
s['verified_evidence']['huc12_area_sqmi']=55.0813
s['verified_evidence']['huc8_area_sqmi']=2486.2026
s['completed_operations'].append('Re-audited date continuity, duplicate dates, duplicated discharge fields, qualifiers, event values, HUC spatial intersection, and saved artifact existence')
p.write_text(json.dumps(s,indent=2)); print('updated state')