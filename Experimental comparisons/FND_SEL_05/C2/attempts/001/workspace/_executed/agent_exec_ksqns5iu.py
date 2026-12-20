import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read()
needle="""    # Audit-friendly geometry and population fields; no joins on spatial overlaps.
    res['population_estimate']=res.pop('total_population_est')
"""
rep="""    # Relative ranking among King tracts with a computable 10-km indicator.
    # Percentile 0 is low; missing values are not ranked as zero.
    metric='known_beds_per_1000_pop_10km'
    res['known_beds_per_1000_pop_10km_pctile_king']=res[metric].rank(method='average',pct=True)*100
    # Audit-friendly geometry and population fields; no joins on spatial overlaps.
    res['population_estimate']=res.pop('total_population_est')
"""
assert needle in s
open(p,'w').write(s.replace(needle,rep))
import subprocess
r=subprocess.run(['python',p],capture_output=True,text=True); print(r.stdout,r.stderr[:500])