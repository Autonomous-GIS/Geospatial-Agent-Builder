import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('pop["county_fips"] = pd.to_numeric(pop["county_fips"], errors="raise").astype(int)', 'pop["county_fips"] = pd.to_numeric(pop["GEOID"], errors="raise").astype(int)  # GEOID is full 5-digit state+county FIPS')
open(p,'w').write(s)
print('updated')