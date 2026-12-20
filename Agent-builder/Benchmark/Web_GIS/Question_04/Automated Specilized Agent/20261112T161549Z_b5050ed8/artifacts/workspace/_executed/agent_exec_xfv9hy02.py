import os
for n in ['brooklyn_school_explorer_bundle.zip','brooklyn_school_explorer.html','reconciled_school_records.geojson','school_snapshot_crosswalk.csv','reconciliation_report.json','README_reconciliation.txt']:
 print(os.path.join(os.environ['AGENT_WORKSPACE'],n))