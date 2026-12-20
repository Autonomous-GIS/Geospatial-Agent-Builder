import os
W=os.environ['AGENT_WORKSPACE']; p=os.path.join(W,'analysis.py'); s=open(p).read()
s=s.replace("'valid_area_pct_county_approx'", "'valid_area_to_county_area_ratio_pct_approx'")
s=s.replace("'valid_area_pct_county_approx':stats['valid_area_to_county_area_ratio_pct_approx']", "'valid_area_to_county_area_ratio_pct_approx':stats['valid_area_to_county_area_ratio_pct_approx']")
# If rename touched dict key references, confirm both consistent.
open(p,'w').write(s)
print([x for x in s.splitlines() if 'area_pct' in x or 'area_to_county' in x])