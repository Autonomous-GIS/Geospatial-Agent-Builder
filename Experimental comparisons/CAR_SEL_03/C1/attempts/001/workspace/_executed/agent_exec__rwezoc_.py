import os, subprocess,sys
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p).read().replace('fields = ["GEOID", "NAME", "total_population_est", "poverty_universe_est", "below_poverty_est", "count_class"]','fields = ["GEOID", "NAMELSAD", "total_population_est", "poverty_universe_est", "below_poverty_est", "count_class"]')
open(p,'w').write(s)
r=subprocess.run([sys.executable,p],capture_output=True,text=True); print('rc',r.returncode,'stdout',r.stdout,'stderr',r.stderr[-2000:])