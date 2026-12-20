import os,json,pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']);j=json.loads((ws/'king_spatial_pattern.json').read_text());d=pd.read_csv(ws/'tract_spatial_context.csv',dtype={'GEOID':str});m=(ws/'methods.md').read_text()
print([line for line in m.splitlines() if 'symmetric' in line or 'sensitivity' in line or 'one-sided' in line])
print('validation',len(d),d.GEOID.is_unique,int(d.local_fdr_05.sum()),j['global_test']['observed_I'],j['global_test']['permutation_pseudo_p'],j['global_test']['spatial_weights'])