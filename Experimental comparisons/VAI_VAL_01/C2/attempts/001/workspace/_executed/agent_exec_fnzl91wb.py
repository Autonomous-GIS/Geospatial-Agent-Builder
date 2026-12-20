import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'inference_assessment.md'; s=p.read_text().replace('This affects 80 records across the file.','This affects 80 Florida records.')
p.write_text(s)
# Ensure final deliverables are present and parseable after the wording correction.
import pandas as pd
d=pd.read_csv(w/'fl_evidence_coverage.csv')
assert len(d)==67 and d.county_fips.nunique()==67
assert d.monitor_coverage_any.sum()==17 and d.block24_sites_2023.notna().sum()==16 and d.block24_sites_2024.notna().sum()==17
assert '80 Florida records' in p.read_text()
print('final verification passed; outputs:',[(x.name,x.stat().st_size) for x in [w/'fl_evidence_coverage.csv',p]])