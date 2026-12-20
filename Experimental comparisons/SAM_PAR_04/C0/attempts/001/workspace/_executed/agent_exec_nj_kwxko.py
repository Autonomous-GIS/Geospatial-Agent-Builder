import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p).read()
s=s.replace('hospitals["county_fips"].astype(str).str.replace(r"\\\\.0$", "", regex=True).str.zfill(5)', 'pd.to_numeric(hospitals["county_fips"], errors="coerce").astype("Int64").astype(str).str.zfill(5)')
s=s.replace('roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty].copy()', 'keep = roads.geometry.notna().to_numpy() & (~roads.geometry.is_empty).to_numpy()\nroads = roads.loc[keep].copy()')
open(p,'w').write(s)
print([x for x in s.splitlines() if 'county_fips_norm' in x or 'keep =' in x or 'roads = roads.loc' in x])