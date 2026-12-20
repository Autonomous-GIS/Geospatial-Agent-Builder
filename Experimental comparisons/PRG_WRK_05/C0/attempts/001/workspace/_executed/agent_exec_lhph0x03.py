import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read()
s=s.replace("lines.append(f'- {r.GEOID} ({r.tract_name}): poverty {r.poverty_rate:.1%}; nearest OPEN hospital {r.nearest_open_hospital_km:.2f} km ({r.nearest_hospital_name}).')", "lines.append(f'- {r.GEOID}: poverty {r.poverty_rate:.1%}; nearest OPEN hospital {r.nearest_open_hospital_km:.2f} km (record {int(r.nearest_hospital_id)}).')")
open(p,'w').write(s)
