from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'audit.md'
s=p.read_text()
s=s.replace('Thirteen sites do not pass the rule. Twelve lack a single POC with at least 75% calendar-day coverage in both years. `42-069-2006` is an important special case:', 'Thirteen sites do not pass the rule because none has a single POC with at least 75% calendar-day coverage in both years. At 12 of these sites, overall site-level 24-hour coverage is also below the annual threshold in at least one year. `42-069-2006` is an important special case:')
s=s.replace('There are no QA/validation flags or method metadata in the supplied table', 'There are no QA/validation flags or instrument-specific method metadata in the supplied table')
p.write_text(s)
# Validate deliverables and consistency
import pandas as pd
W=Path(os.environ['AGENT_WORKSPACE'])
c=pd.read_csv(W/'pa_monitor_comparison.csv',dtype={'site_id':str,'county_fips':str,'site_num':str})
v=pd.read_csv(W/'site_coverage.csv',dtype={'site_id':str,'county_fips':str,'site_num':str})
assert len(c)==37 and len(v)==50
assert c.site_id.is_unique and v.site_id.is_unique
assert set(c.site_id)==set(v.loc[v.comparable,'site_id'])
assert (c.coverage_pct_2023>=75).all() and (c.coverage_pct_2024>=75).all()
assert (c.paired_mmdd_days>=274).all()
assert set(c.sample_duration_codes)=={'24-HR BLK AVG'}
assert set(c.annual_mean_difference_2024_minus_2023_ug_m3<0)=={True}
for f in ['pa_monitor_comparison.csv','site_coverage.csv','audit.md']:
 print(f, (W/f).stat().st_size)
print('validation passed')