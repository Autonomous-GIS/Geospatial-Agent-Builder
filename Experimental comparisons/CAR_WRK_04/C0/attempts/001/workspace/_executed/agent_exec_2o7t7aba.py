import os,subprocess
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read(); s=s.replace('acs = acs.drop_duplicates("GEOID")\ncentre = centre.merge(acs[["GEOID", "NAME", "total_population_est",', 'acs = acs.drop_duplicates("GEOID").rename(columns={"NAME": "acs_tract_name"})\ncentre = centre.merge(acs[["GEOID", "acs_tract_name", "total_population_est",')
s=s.replace('tract_name=r.NAME,', 'tract_name=r.acs_tract_name,')
open(p,'w').write(s)
q=subprocess.run(['python',p],capture_output=True,text=True); print(q.returncode,q.stdout,q.stderr[-2500:])