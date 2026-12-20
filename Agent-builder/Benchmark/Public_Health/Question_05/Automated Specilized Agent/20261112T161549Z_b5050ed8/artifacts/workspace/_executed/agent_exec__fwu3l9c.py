import os,pandas as pd,numpy as np,json
from pathlib import Path
from scipy.stats import pearsonr, spearmanr
b=Path(os.environ['AGENT_DATA_DIR']); p=pd.read_csv(b/'places_nyc_tracts.csv',dtype={'tractfips':str}); s=pd.read_csv(b/'svi_nyc_tracts.csv',dtype={'FIPS':str})
s['RPL_THEMES']=s.RPL_THEMES.replace(-999,np.nan)
d=p.merge(s[['FIPS','RPL_THEMES']],left_on='tractfips',right_on='FIPS',validate='one_to_one').dropna(subset=['RPL_THEMES'])
w=d.totalpop18plus.to_numpy(dtype=float); x=d.RPL_THEMES.to_numpy(); y=d.casthma_crudeprev.to_numpy(); w=w/w.sum()
mx=np.sum(w*x); my=np.sum(w*y); cov=np.sum(w*(x-mx)*(y-my)); rx=cov/np.sqrt(np.sum(w*(x-mx)**2)*np.sum(w*(y-my)**2)); slope=cov/np.sum(w*(x-mx)**2)
print({'weighted_N_tracts':len(d),'sum_adult_pop':int(d.totalpop18plus.sum()),'adult_pop_weighted_pearson':rx,'adult_pop_weighted_slope_per_0.1_rank':slope*.1,'weighted_mean_asthma':my,'unweighted_pearson':float(np.corrcoef(x,y)[0,1]),'weighted_mean_overall_svi':mx})
print('missing rank records with asthma means',d.RPL_THEMES.isna().sum())
print('NA unmatched selected?')
