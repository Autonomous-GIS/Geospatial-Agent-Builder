import pandas as pd,json,os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); s=pd.read_csv(ws/'tract_spatial_context.csv',dtype={'GEOID':str}); j=json.loads((ws/'king_spatial_pattern.json').read_text())
print(len(s),s.GEOID.is_unique,s.GEOID.head().tolist(),j['local_moran_exploration']['significant_tracts_fdr_05'],s.local_fdr_05.sum())
print((ws/'methods.md').read_text()[:1400])