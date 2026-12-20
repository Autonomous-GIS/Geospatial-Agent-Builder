import runpy,os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
print([l for l in open(p) if 'replace' in l or 'hosp["county_fips"]' in l])
runpy.run_path(p,run_name='__main__')