from pathlib import Path
import os,json,pandas as pd,numpy as np
ws=Path(os.environ['AGENT_WORKSPACE'])
files=['king_spatial_pattern.json','tract_spatial_context.csv','methods.md']
print('exists/sizes',[(f,(ws/f).exists(),(ws/f).stat().st_size if (ws/f).exists() else None) for f in files])
j=json.loads((ws/'king_spatial_pattern.json').read_text())
df=pd.read_csv(ws/'tract_spatial_context.csv',dtype={'GEOID':str})
# Recalculate rate and row-standardized global Moran from the saved row/lag fields.
rate_check=100*df.below_poverty_est/df.poverty_universe_est
I_check=float((df.rate_z_score*df.queen_mean_neighbor_z).sum()/(df.rate_z_score**2).sum())
print('n/unique ids',len(df),df.GEOID.nunique(),'rate discrepancy',float(np.max(np.abs(rate_check-df.poverty_rate_pct))),'reconstructed queen I',I_check,'reported',j['global_test']['observed_I'])
print('local count',int(df.local_fdr_05.sum()),df.loc[df.local_fdr_05,'local_quadrant'].value_counts().to_dict())
print('zero/nonfinite',int((df.poverty_universe_est<=0).sum()),int((~np.isfinite(df.poverty_rate_pct)).sum()))
print('metadata',j['geography']['source_vintage'],j['global_test']['permutations'],j['global_test']['random_seed'])
print('methods ending', (ws/'methods.md').read_text()[-600:])