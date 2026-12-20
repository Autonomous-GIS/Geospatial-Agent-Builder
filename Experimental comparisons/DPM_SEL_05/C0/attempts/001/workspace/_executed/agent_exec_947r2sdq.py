import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; t=open(p).read(); old='it uses only `1 HOUR` rows, averages POCs within physical site-day, requires at least 275 of 366 days per site, then weights eligible sites equally within county.'; new='it uses only the {len(x):,} `1 HOUR` rows from {x.site_id.nunique()} sites, averages POCs within physical site-day, requires at least 275 of 366 days per site, then weights eligible sites equally within county. {usable.site_id.nunique()} site-years pass that criterion, yielding {len(comp)} county estimates.'
assert old in t
t=t.replace(old,new)
open(p,'w').write(t)
