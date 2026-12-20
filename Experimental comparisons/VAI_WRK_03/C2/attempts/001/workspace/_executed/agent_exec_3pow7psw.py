import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p).read()
s=s.replace('h = pd.read_csv(DATA / "hospitals.csv")\npop =', 'h = pd.read_csv(DATA / "hospitals.csv")\nif h.hospital_id.duplicated().any():\n    raise ValueError("Duplicate national hospital IDs")\npop =')
s=s.replace('The input names are not facility-specific (Centre rows all say “Pennsylvania”), so hospital_id is the audit key.', 'All Pennsylvania name fields are the same generic value (“Pennsylvania”), so hospital_id is the audit key.')
open(p,'w').write(s)
